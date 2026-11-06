"""CLI compatibility for the V5 ensemble evaluator."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from biology.v5_panel import main, measure_one, predict_shard, prepare, run


if __name__ == "__main__":
    raise SystemExit(main())
