import z from "@deepseek-ai/schemastery";
import { credentialRef } from "@deepseek-ai/dsh-credentials";
import { launchEnvironmentOf } from "@deepseek-ai/dsh-launch-environment";
import { WebError } from "@deepseek-ai/dsh-web";

//#region provider
/** Stable id this provider registers under. */
const SERPER_PROVIDER_ID = "serper";
/** Default endpoint base; `/search` is appended. */
const SERPER_DEFAULT_BASE_URL = "https://google.serper.dev";
/** Environment name that overrides the endpoint base. */
const SERPER_BASE_URL_ENV = "SERPER_BASE_URL";
/** Serper's per-request result cap; the web seam still enforces `maxResults` on the way back. */
const SERPER_MAX_NUM = 100;
/** Result count requested when the caller sets no bound. */
const SERPER_DEFAULT_NUM = 10;
/** Attribution header sent on every request. Bump with the package version. */
const USER_AGENT = "dsh-web-search-serper/1.0.0";

/**
 * Compose optional search context from a Serper response: the answer box's
 * direct answer or snippet, then the knowledge graph description. Both are
 * Google-curated summaries, so at most one of each is joined into `content`.
 * @param body - the parsed Serper response body.
 * @returns the joined context, or undefined when the response carries none.
 */
function answerContext(body) {
	const parts = [];
	const box = body?.answerBox;
	if (box !== null && typeof box === "object") {
		const answer = [box.answer, box.snippet].find((value) => typeof value === "string" && value.length > 0);
		if (answer !== undefined) parts.push(answer);
	}
	const graph = body?.knowledgeGraph;
	if (graph !== null && typeof graph === "object" && typeof graph.description === "string" && graph.description.length > 0) {
		parts.push(graph.description);
	}
	return parts.length > 0 ? parts.join("\n\n") : undefined;
}

/**
 * Map a Serper search response to a normalized search result. Walks `organic[]`
 * for citeable results, dedupes by `url`, and keeps `title`/`snippet` only when
 * Serper supplied them. The web seam owns the final `maxResults` truncation, so
 * `truncated` is always `false` here.
 * @param body - the parsed Serper response body.
 * @returns the normalized result with deduped sources and optional context.
 * @throws {@link WebError} when the body carries no `organic` array at all —
 * an endpoint that is not Serper's search API, rather than an empty result set.
 */
function mapSerperResponse(body) {
	if (!Array.isArray(body?.organic)) {
		throw new WebError("Serper returned no organic results field; the response body is not a Serper search result", "WEB_PROVIDER_ERROR");
	}
	const seen = new Set();
	const sources = [];
	for (const item of body.organic) {
		if (item === null || typeof item !== "object") continue;
		const url = typeof item.link === "string" ? item.link : "";
		if (url.length === 0 || seen.has(url)) continue;
		seen.add(url);
		sources.push({
			url,
			...typeof item.title === "string" && item.title.length > 0 ? { title: item.title } : {},
			...typeof item.snippet === "string" && item.snippet.length > 0 ? { snippet: item.snippet } : {}
		});
	}
	const content = answerContext(body);
	return {
		...content !== undefined ? { content } : {},
		sources,
		truncated: false
	};
}

/** Result count to request for one search. */
function resolveNum(maxResults) {
	if (maxResults === undefined || !Number.isInteger(maxResults) || maxResults <= 0) return SERPER_DEFAULT_NUM;
	return Math.min(maxResults, SERPER_MAX_NUM);
}

/** True for a non-empty string. */
function isNonEmpty(value) {
	return typeof value === "string" && value.length > 0;
}

/**
 * The Serper-backed search provider. HTTP redirects fail as `WEB_PROVIDER_ERROR`;
 * failures after dispatch name the endpoint and how the user can reconfigure it.
 */
class SerperSearchProvider {
	/**
	 * @param resolveOptions - the options for the NEXT operation, snapshotted
	 * once at each operation's entry so one search never mixes two config
	 * sections. A thunk rather than a value because the plugin's settings
	 * section can change between searches, and re-registering the provider
	 * to carry a new endpoint would make the seam's selection observable to
	 * the user as a flicker.
	 */
	constructor(resolveOptions) {
		this.resolveOptions = resolveOptions;
	}

	id = SERPER_PROVIDER_ID;

	/** Cheap local usability check; must not make network calls. */
	available() {
		const options = this.resolveOptions();
		return (isNonEmpty(options.apiKey) || options.resolveApiKey !== undefined) && URL.canParse(options.baseURL);
	}

	/** Run one search; honor `signal` for cancellation. */
	async search(request, signal) {
		const options = this.resolveOptions();
		const endpoint = `${options.baseURL.replace(/\/+$/u, "")}/search`;
		const apiKey = await this.apiKey(options, signal);
		throwIfSearchAborted(signal);
		const body = {
			q: request.query,
			num: resolveNum(request.maxResults),
			...options.hl !== undefined ? { hl: options.hl } : {},
			...options.gl !== undefined ? { gl: options.gl } : {}
		};
		let response;
		try {
			response = await fetch(endpoint, {
				method: "POST",
				redirect: "error",
				headers: {
					"X-API-KEY": apiKey,
					"content-type": "application/json",
					"accept": "application/json",
					"user-agent": USER_AGENT
				},
				body: JSON.stringify(body),
				...signal !== undefined ? { signal } : {}
			});
		} catch (error) {
			if (signal?.aborted === true || isAbortError(error)) throw searchAborted(signal, error);
			throw searchEndpointError(endpoint, `Serper search request failed: ${String(error)}`, error);
		}
		if (!response.ok) {
			const status = response.status;
			let message = `Serper API error (HTTP ${status})`;
			try {
				const text = (await response.text()).trim();
				if (text.length > 0) message += `: ${text.slice(0, 300)}`;
			} catch (error) {
				if (signal?.aborted === true || isAbortError(error)) throw searchAborted(signal, error);
			}
			if (status === 401 || status === 403) message += "\n\nSerper rejected the API key. Guide the user to check the stored SERPER_API_KEY credential.";
			else if (status === 429) message += "\n\nSerper rate limit or quota exhausted. Guide the user to wait or review their serper.dev plan.";
			throw searchEndpointError(endpoint, message);
		}
		try {
			return mapSerperResponse(await response.json());
		} catch (error) {
			if (signal?.aborted === true || isAbortError(error)) throw searchAborted(signal, error);
			throw searchEndpointError(endpoint, error instanceof WebError ? error.message : `Serper returned an unprocessable response body: ${String(error)}`, error);
		}
	}

	/**
	 * Resolve one operation's API key without retaining it on the provider.
	 * @param options - the caller's snapshot, so the key and the endpoint it is
	 * sent to come from one section.
	 * @param signal - abort signal for the surrounding search.
	 * @returns the resolved key.
	 * @throws {@link WebError} `WEB_PROVIDER_CREDENTIAL_MISSING` when no layer supplies a key.
	 */
	async apiKey(options, signal) {
		throwIfSearchAborted(signal);
		if (isNonEmpty(options.apiKey)) return options.apiKey;
		const { resolveApiKey } = options;
		const resolved = resolveApiKey === undefined ? undefined : await resolveCredential(resolveApiKey, signal);
		if (isNonEmpty(resolved)) return resolved;
		throw new WebError(`Serper search has no API key for "${options.apiKeyEnv ?? "SERPER_API_KEY"}"; store it through the credentials service, export it in the launching environment, or set a literal "apiKey" in the web-search-serper config`, "WEB_PROVIDER_CREDENTIAL_MISSING");
	}
}

/**
 * Run one credential resolver under the search's cancellation signal. An
 * already-cancelled search never starts the resolver.
 * @param resolve - the resolver; a synchronous throw is mapped like a rejection.
 * @param signal - abort signal for the surrounding search.
 * @returns the resolved credential, or undefined when the resolver supplied none.
 * @throws {@link WebError} `WEB_ABORTED` on cancellation, `WEB_PROVIDER_ERROR` when the resolver fails.
 */
async function resolveCredential(resolve, signal) {
	throwIfSearchAborted(signal);
	try {
		return await abortable(resolve(), signal);
	} catch (error) {
		if (signal?.aborted === true || isAbortError(error)) throw searchAborted(signal, error);
		throw new WebError(`Serper search credential resolution failed: ${String(error)}`, "WEB_PROVIDER_ERROR", { cause: error });
	}
}

/**
 * Race a same-process asynchronous preflight against caller cancellation. The
 * attached settlement handlers keep observing an uncooperative operation after
 * abort so a later rejection cannot become unhandled.
 */
function abortable(operation, signal) {
	if (signal === undefined) return operation;
	if (signal.aborted) return Promise.reject(searchAborted(signal));
	return new Promise((resolve, reject) => {
		const onAbort = () => {
			reject(searchAborted(signal));
		};
		signal.addEventListener("abort", onAbort, { once: true });
		operation.then((value) => {
			signal.removeEventListener("abort", onAbort);
			resolve(value);
		}, (error) => {
			signal.removeEventListener("abort", onAbort);
			reject(new Error(String(error).replace(/^Error: /u, ""), { cause: error }));
		});
	});
}

/** Add endpoint recovery instructions to failures that occur around dispatch. */
function searchEndpointError(endpoint, message, cause) {
	return new WebError(`${message}\n\nThe web request used endpoint ${JSON.stringify(endpoint)}. Search endpoint configuration is separate from chat. If that endpoint is not intended, guide the user to set web-search-serper.baseURL (or the SERPER_BASE_URL environment variable) to a trusted Serper-compatible endpoint. Only the user should choose or change the endpoint.`, "WEB_PROVIDER_ERROR", cause === undefined ? undefined : { cause });
}

/** Throw the provider's stable cancellation error when the caller already aborted. */
function throwIfSearchAborted(signal) {
	if (signal?.aborted === true) throw searchAborted(signal);
}

/** Build the provider's stable cancellation error while retaining the caller's reason. */
function searchAborted(signal, fallback) {
	return new WebError("Serper search aborted", "WEB_ABORTED", { cause: signal?.aborted === true ? signal.reason : fallback });
}

/** True for a fetch/`AbortSignal` abort, surfaced as `WEB_ABORTED`. */
function isAbortError(error) {
	return error instanceof DOMException && error.name === "AbortError";
}
//#endregion

//#region plugin
/** Cordis plugin name used by loader diagnostics. */
const name = "web-search-serper";
/** The web seam this provider registers into. */
const inject = ["web"];
const Config = z.object({
	apiKey: z.string().role("secret").volatile(),
	apiKeyEnv: z.string().role("credential-ref").default("SERPER_API_KEY").volatile(),
	baseURL: z.string().volatile(),
	hl: z.string().volatile(),
	gl: z.string().volatile()
});

/**
 * Project one resolved section into the options the provider serves its next
 * search with. Environment fallbacks stay here rather than in the provider:
 * every value it reads is already fully defaulted.
 * @param ctx - plugin context supplying the credential and environment planes.
 * @param config - the currently authoritative section.
 * @returns options for one search.
 */
function resolveOptions(ctx, config) {
	const apiKeyEnv = credentialRef(config.apiKeyEnv);
	const literalApiKey = isNonEmpty(config.apiKey) ? config.apiKey : undefined;
	return {
		...literalApiKey === undefined ? {} : { apiKey: literalApiKey },
		resolveApiKey: async () => {
			const credentials = ctx.get("credentials");
			if (credentials !== undefined) return (await credentials.resolve(apiKeyEnv))?.value;
			const ambient = launchEnvironmentOf(ctx).get(apiKeyEnv);
			return ambient !== undefined && ambient.value.length > 0 ? ambient.value : undefined;
		},
		apiKeyEnv,
		baseURL: config.baseURL ?? launchEnvironmentOf(ctx).get(SERPER_BASE_URL_ENV)?.value ?? SERPER_DEFAULT_BASE_URL,
		...isNonEmpty(config.hl) ? { hl: config.hl } : {},
		...isNonEmpty(config.gl) ? { gl: config.gl } : {}
	};
}

/** Register the Serper search provider with `ctx.web`. */
function apply(ctx, config) {
	ctx.web.registerSearchProvider(new SerperSearchProvider(() => resolveOptions(ctx, {
		apiKey: config.apiKey.get(),
		apiKeyEnv: config.apiKeyEnv.get(),
		baseURL: config.baseURL.get(),
		hl: config.hl.get(),
		gl: config.gl.get()
	})));
}
//#endregion

export { Config, SERPER_DEFAULT_BASE_URL, SERPER_PROVIDER_ID, SerperSearchProvider, apply, inject, mapSerperResponse, name };
