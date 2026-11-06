"""Harness model configuration; no scientific or runtime policy."""

def dsh_model_patch(runtime: dict, model: str) -> list[dict]:
    config = runtime["dsh"]
    entries = {entry["id"]: entry for entry in config["models"]}
    if model not in entries:
        raise ValueError(f"unknown DSH model {model!r}; choose from {sorted(entries)}")
    models = [{
        "id": entry["id"],
        "name": entry["id"],
        "contextWindow": entry["context_window"],
        "maxTokens": entry["max_tokens"],
        "input": config["input"],
        "reasoningEfforts": {level: None if level == "off" else level
                             for level in config["reasoning_efforts"]},
    } for entry in entries.values()]
    provider = config["provider"]
    return [
        {
            "id": "llm-pi-ai",
            "name": "@deepseek-ai/dsh-llm-pi-ai",
            "config": {"providers": {provider: {
                "apiKeyEnv": config["api_key_env"],
                "api": config["api"],
                "baseURL": config["base_url"],
                "models": models,
            }}},
        },
        {
            "id": "agent-default-model",
            "name": "@deepseek-ai/dsh-agent-default-model",
            "config": {"provider": provider, "model": model},
        },
    ]

