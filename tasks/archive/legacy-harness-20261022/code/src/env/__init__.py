"""kangti as an environment for recursive-self-improvement drivers.

Nothing here is on the path a running kangti run depends on. The package only
starts work by spawning `src/run.py` and only reads what the launcher and the
tools already wrote, so a driver plugged in through `plan`/`results` cannot change
how an exploration run behaves -- it can only decide which runs happen.

The shape is deliberately the one the RSI-Anything runner speaks
(`plan(config) -> Plan`, `results(run_root) -> dict`, `Stage{command, cwd, env,
expected, retry_outputs}`), so this layer can later be driven by that runner, by
`python -m env`, or by a driver we write, without touching the adapters.
"""
from env.adapter import episodes, plan, results, stage
from env.episode import episode_command, read_episode, reward_totals, run_episode
from env.types import Observation, Plan, Stage

__all__ = ["episodes", "plan", "results", "stage", "episode_command", "read_episode",
           "reward_totals", "run_episode", "Observation", "Plan", "Stage"]
