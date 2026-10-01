from pathlib import Path
import os
import subprocess
import tempfile
import unittest

from kangti.runtime.container import docker_command, remove_container
from kangti.runtime.process import run_process


class ContainerBoundaryTests(unittest.TestCase):
    def test_release_retrieves_and_mounts_selected_shared_experience(self):
        from kangti.campaign.experience import retrieve
        from kangti.io import write_json
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp).resolve()
            root = project / "releases/version"
            root.mkdir(parents=True)
            shared = project / "shared"
            experience = shared / "experience"
            experience.mkdir(parents=True)
            (root / "shared").symlink_to(shared, target_is_directory=True)
            for directory in ("toolchain", "work"):
                (root / directory).mkdir()
            (root / "schema.json").write_text("{}")
            record = experience / "selected.json"
            write_json(record, {"id": "selected", "target_id": "target", "reward_sha256": "reward",
                "run_dir": str(project / "runs/old"), "created_at": "2026-10-01",
                "evidence_sha256": {}})
            selected = retrieve(root, {"target"}, "reward")[0]["experience_record"]
            self.assertEqual(selected, str(record))
            env = {k: str(shared / "cache") for k in ("HF_HOME", "TORCH_HOME", "XDG_CACHE_HOME")}
            cmd, _ = docker_command(root, {}, root / "work", root / "schema.json", ["python3"],
                env, read_only=[selected], authenticate=False)
            self.assertIn(f"type=bind,src={record},dst={record},readonly", cmd)
            unrelated = shared / "unrelated.json"
            unrelated.write_text("{}")
            escaped = experience / "escaped.json"
            escaped.symlink_to(unrelated)
            for denied in (shared, experience, unrelated, escaped):
                with self.assertRaises(ValueError):
                    docker_command(root, {}, root / "work", root / "schema.json", ["python3"],
                        env, read_only=[denied], authenticate=False)

    def test_release_mounts_resolved_agent_executable(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp).resolve()
            root = project / "releases/version"
            root.mkdir(parents=True)
            store = project / "toolchain"
            store.mkdir()
            executable = store / "codex"
            executable.write_text("fixture")
            (root / "toolchain").symlink_to(store, target_is_directory=True)
            (root / "work").mkdir()
            (root / "schema.json").write_text("{}")
            env = {k: str(root / "shared/cache") for k in ("HF_HOME", "TORCH_HOME", "XDG_CACHE_HOME")}
            cmd, _ = docker_command(root, {}, root / "work", root / "schema.json",
                [str(executable), "--version"], env, authenticate=False)
            mounts = [cmd[i+1] for i, value in enumerate(cmd) if value == "--mount"]
            self.assertIn(f"type=bind,src={store},dst={store},readonly", mounts)
            self.assertIn(f"type=bind,src={store},dst={root}/toolchain,readonly", mounts)

    def test_only_task_artifacts_mounted_and_parent_readonly(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for directory in ("toolchain", "work", "parent", "auth", "private-evaluator"):
                (root / directory).mkdir()
            for filename in ("schema.json", "auth/auth.json", "auth/config.toml", "toolchain/codex"):
                (root / filename).write_text("{}")
            cfg = {"docker": {"auth_dir": str(root / "auth")}}
            env = {k: str(root / "shared/cache") for k in ("HF_HOME", "TORCH_HOME", "XDG_CACHE_HOME")}
            cmd, name = docker_command(root, cfg, root / "work", root / "schema.json",
                                       [str(root / "toolchain/codex")], env, read_only=[root / "parent"])
            mounts = [cmd[i+1] for i, value in enumerate(cmd) if value == "--mount"]
            self.assertTrue(name.startswith("kangti-"))
            self.assertIn(f"type=bind,src={root}/work,dst={root}/work", mounts)
            self.assertIn(f"type=bind,src={root}/parent,dst={root}/parent,readonly", mounts)
            self.assertFalse(any(f"src={root}," in mount for mount in mounts))
            self.assertFalse(any("private-evaluator" in mount or "docker.sock" in mount for mount in mounts))
            self.assertIn("--read-only", cmd)
            self.assertNotIn("--privileged", cmd)
            self.assertNotIn("--gpus", cmd)
            replay_cfg = {"docker": {"network": "none", "auth_dir": str(root / "missing-auth")}}
            replay_cmd, _ = docker_command(root, replay_cfg, root / "work", root / "schema.json",
                ["python3", "workflow.py"], env, authenticate=False)
            self.assertFalse(any("kangti-auth.json" in arg or "kangti-config.toml" in arg for arg in replay_cmd))
            self.assertEqual(replay_cmd[replay_cmd.index("--network") + 1], "none")
            with self.assertRaises(ValueError):
                docker_command(root, cfg, root / "work", root / "schema.json",
                               [str(root / "toolchain/codex")], env, read_only=[root])

    @unittest.skipUnless(os.environ.get("KANGTI_TEST_DOCKER") == "1", "requires running Docker daemon")
    def test_runtime_isolation_and_timeout_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for directory in ("toolchain", "work", "parent", "auth", "private-evaluator"):
                (root / directory).mkdir()
            for filename in ("schema.json", "auth/auth.json", "auth/config.toml", "toolchain/codex",
                             "parent/reference.txt", "private-evaluator/sentinel.txt"):
                (root / filename).write_text("fixture")
            cfg = {"docker": {"auth_dir": str(root / "auth"), "network": "none"}}
            env = {k: str(root / "shared/cache") for k in ("HF_HOME", "TORCH_HOME", "XDG_CACHE_HOME")}
            probe = '''
from pathlib import Path
import sys
root = Path(sys.argv[1])
(root / 'work/result.txt').write_text('ok')
assert (root / 'parent/reference.txt').read_text() == 'fixture'
try:
    (root / 'parent/reference.txt').write_text('changed')
except OSError:
    pass
else:
    raise AssertionError('Parent is writable')
assert not (root / 'private-evaluator/sentinel.txt').exists()
assert not Path('/var/run/docker.sock').exists()
print('boundary_ok')
native = Path('/home/codex/.codex/sessions')
(native / 'rollout-fixture.jsonl').write_text('persistent fixture')
'''
            for label, code, timeout in (("boundary", probe, 20), ("timeout", "import time; time.sleep(30)", 1)):
                cmd, name = docker_command(root, cfg, root / "work", root / "schema.json",
                                           [str(root / "toolchain/codex")], env, read_only=[root / "parent"],
                                           sessions=root / "sessions")
                # Exercise the same mounts/resources without invoking an LLM or reading credentials.
                image_index = cmd.index("python:3.12-slim")
                cmd[cmd.index("--entrypoint") + 1] = "python3"
                cmd[image_index+1:] = ["-c", code, str(root)]
                try:
                    result = run_process(cmd, root / "work", root / label, timeout)
                finally:
                    self.assertTrue(remove_container(name))
                self.assertEqual(result["status"], "completed" if label == "boundary" else "timeout")
                self.assertNotEqual(subprocess.run(["docker", "inspect", name], capture_output=True).returncode, 0)
            self.assertEqual((root / "work/result.txt").read_text(), "ok")
            self.assertEqual((root / "parent/reference.txt").read_text(), "fixture")
            self.assertEqual((root / "sessions/rollout-fixture.jsonl").read_text(), "persistent fixture")


if __name__ == "__main__":
    unittest.main()
