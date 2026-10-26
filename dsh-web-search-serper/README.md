# web-search-serper

A DeepSeek Harness bundle that adds **web search through Serper** ([google.serper.dev](https://serper.dev), the Google Search API) and selects it as the active `web_search` provider.

## What it does

- Registers the `serper` search provider with the web capability seam (`ctx.web`).
- Overrides the `web` row to set `searchProvider: serper` (the `http` fetch provider is kept for `web_fetch`).
- The agent's `web_search` tool then routes through Serper; results come back as Google `organic` results mapped to citeable sources, with the answer box / knowledge graph text as search context when present.

## Configuration (plugin row `web-search-serper`)

| Field | Default | Meaning |
| --- | --- | --- |
| `apiKey` | — | Literal Serper API key (secret). Usually leave unset and use the credential store. |
| `apiKeyEnv` | `SERPER_API_KEY` | Credential reference / environment name holding the key. |
| `baseURL` | `https://google.serper.dev` | Endpoint base; `/search` is appended. `$SERPER_BASE_URL` overrides the default. |
| `hl` | — | Optional Google UI language (e.g. `zh-cn`) passed to Serper. |
| `gl` | — | Optional geolocation country code (e.g. `cn`) passed to Serper. |

## Storing the API key

The recommended location is the harness credential store (`$DSH_HOME/.credentials.yaml`):

```yaml
refs:
  SERPER_API_KEY: <your-key>
```

Fallbacks: the `SERPER_API_KEY` environment variable at launch, or a literal `apiKey` in the row config.

## Install / remove

```bash
# install (from the profile, with dsh on PATH)
dsh --profile <profile> plugin install /path/to/dsh-web-search-serper

# remove
dsh --profile <profile> plugin remove @local/web-search-serper
```

Or manage it through Plugin Manager in the Web UI.
