"""Closed-loop candidate search: pool -> policy -> operators -> reward -> pool.

The explicit cycle that replaces the Codex agent's open-ended exploration:
the policy is a pure function over JSON documents (`loop.policy`), candidate
sequences come from the operator registry (`loop.operators`), and all
science still runs through `tools.py` / `generate.py` subprocesses, so this
package never imports `biology`. Entry point: `python3 -m loop`.
"""
