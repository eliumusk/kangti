def obj(properties):
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


STRING = {"type": "string"}
TASK = obj({"id": STRING, "target_id": STRING, "direction": STRING,
            "parent_task_id": STRING, "prompt": STRING})
PLAN = obj({"rationale": STRING, "tasks": {"type": "array", "items": TASK}})
RESULT = obj({"status": {"type": "string", "enum": ["completed", "blocked"],
                        "description": "completed means a real candidate is delivered, even if Reward fails or search budget is exhausted; blocked means no candidate can be delivered"},
              "summary": STRING, "workflow": STRING, "candidates_file": STRING,
              "blockers": {"type": "array", "items": STRING}})
PIPELINE_RESULT = obj({**RESULT["properties"], "pipeline_file": STRING})
EXPLORATION_TASK = obj({**TASK["properties"], "gpu_calls": {"type": "integer"},
                        "timeout_seconds": {"type": "integer"}})
EXPLORATION_PLAN = obj({"rationale": STRING, "tasks": {"type": "array", "items": EXPLORATION_TASK}})
