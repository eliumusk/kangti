"""Run advisory AF3 diagnostics without performing the full V5 evaluation."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from biology.v5_prefilter import main, measure_candidate, screen, screen_seed


if __name__ == "__main__":
    raise SystemExit(main())
