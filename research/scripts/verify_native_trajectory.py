"""One real CLI/tool call to check native transcripts survive container cleanup."""
import json
import os
from pathlib import Path
import threading

from kangti.agents.codex import CodexBackend
from kangti.campaign.config import load_config
from kangti.campaign import schema as schemas
from kangti.io import now, write_json

root = Path(__file__).resolve().parents[2]
cfg = load_config(root, "research/configs/pdl1-live.json")[0]
cfg["capture_native_sessions"] = True
run = root / "runs" / ("native-session-probe-" + now().replace(":", "").replace("+", "-"))
env = os.environ.copy()
env.update({k: str(root / "shared/cache") for k in ("HF_HOME", "TORCH_HOME", "XDG_CACHE_HOME")})
prompt = ("This is a logging integration check, not an antibody experiment. Run one Python command "
          "to compute 17*19 and save the result in answer.txt. Then return the required JSON: status "
          "completed, summary the answer, workflow logging probe, candidates_file answer.txt, blockers empty. "
          "No other tools or network requests.")
final, result = CodexBackend(root, cfg, threading.Event(), lambda: env).call(
    run / "attempt-01", prompt, schemas.RESULT, 180)
assert (run / "attempt-01/work/answer.txt").read_text().strip() == "323"
assert all(result["trajectory"]["roles"].get(role, 0) > 0 for role in ("user", "assistant", "tool"))
write_json(run / "verification.json", {"status": "verified", "final": final, "trajectory": result["trajectory"]})
print(json.dumps({"run": str(run), "status": "verified", "trajectory": result["trajectory"]}, indent=2))
