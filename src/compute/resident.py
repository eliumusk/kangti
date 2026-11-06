"""Construct and supervise model-specific predictors in pinned interpreters."""
import multiprocessing
import os
import time


def _serve_resident(model, gpu_uuid, builder, connection):
    try:
        predictor = builder(model, gpu_uuid)
    except Exception as exc:
        import traceback
        connection.send({"status": "failed", "error": f"{type(exc).__name__}: {exc}",
                         "traceback": traceback.format_exc()})
        connection.close()
        return
    connection.send({"status": "ready"})
    while True:
        try:
            payload = connection.recv()
        except EOFError:
            break
        if payload is None:
            break
        try:
            predictor(payload)
        except Exception as exc:
            import traceback
            result = {"status": "failed", "error": f"{type(exc).__name__}: {exc}",
                      "traceback": traceback.format_exc()}
        else:
            result = {"status": "completed"}
        connection.send(result)
    connection.close()


class ResidentProcess:
    def __init__(self, model, gpu_uuid, builder=None):
        context = multiprocessing.get_context("spawn")
        self.connection, child_connection = context.Pipe()
        self.process = context.Process(
            target=_serve_resident,
            args=(model, gpu_uuid, builder or build_resident, child_connection),
            name=f"kangti-{model}-resident-{os.getpid()}",
        )
        self.process.start()
        child_connection.close()
        self.ready = False
        try:
            result = self.connection.recv()
        except EOFError:
            self.process.join()
            self.connection.close()
            raise RuntimeError("resident model process exited during initialization") from None
        if result["status"] != "ready":
            self.process.join()
            self.connection.close()
            raise RuntimeError(f"resident model initialization failed: {result['error']}\n{result['traceback']}")
        self.ready = True

    def predict(self, payload, timeout=None, cancel=None):
        if not self.ready:
            raise RuntimeError("resident model process is not ready")
        if cancel and cancel.is_set():
            return {"status": "cancelled"}
        if timeout is not None and timeout <= 0:
            return {"status": "timeout"}
        try:
            self.connection.send(payload)
        except (BrokenPipeError, EOFError, OSError):
            self._kill()
            return {"status": "failed", "error": "resident model process is unavailable"}
        deadline = time.monotonic() + timeout if timeout is not None else None
        while True:
            if cancel and cancel.is_set():
                self._kill()
                return {"status": "cancelled"}
            remaining = None if deadline is None else deadline - time.monotonic()
            if remaining is not None and remaining <= 0:
                self._kill()
                return {"status": "timeout"}
            if self.connection.poll(0.1 if remaining is None else min(0.1, remaining)):
                return self.connection.recv()
            if not self.process.is_alive():
                self._kill()
                return {"status": "failed", "error": "resident model process exited during prediction"}

    def _kill(self):
        if self.process.is_alive():
            self.process.kill()
        self.process.join()
        self.connection.close()
        self.ready = False

    def close(self):
        if self.ready:
            try:
                self.connection.send(None)
            except (BrokenPipeError, EOFError, OSError):
                pass
        self.process.join(timeout=2)
        if self.process.is_alive():
            self.process.kill()
        self.process.join()
        self.connection.close()
        self.ready = False


def build_resident(model, gpu_uuid):
    if model == "esmfold2":
        from lab.tools.esmfold2 import ESM_CCD, ESM_WEIGHTS, _environment
        os.environ.update(_environment(gpu_uuid))
        os.environ["ESMCFOLD_CCD_PATH"] = str(ESM_CCD)
        from .esmfold2_resident import load_model, predict
        from utils import read_json
        instance = load_model(str(ESM_WEIGHTS))
        return lambda payload: predict(read_json(payload["request"]), payload["result"], model=instance)
    if model == "mol1":
        from lab.tools.mol1 import _environment
        os.environ.update(_environment(gpu_uuid))
        from settings import ROOT
        from utils import read_json, verified_file
        from mol.runner.batch_inference import get_default_runner, inference_configs
        manifest = read_json(ROOT / "assets/manifests/mol1.json")
        weights = verified_file(ROOT, manifest["models"][0])
        inference_configs["dump_dir"] = f"/tmp/mol1-resident-{os.getpid()}"
        runner = get_default_runner(
            seeds=[0], n_cycle=10, n_step=200, n_sample=2, dtype="bf16", device="cuda",
            model_name="mol-1-base", use_msa=True, use_template=False,
            need_atom_confidence=True, load_checkpoint_path=str(weights))
        from .mol1_resident import predict
        return lambda payload: predict(payload, runner=runner)
    if model == "chai":
        from lab.tools.chai import _environment
        os.environ.update(_environment(gpu_uuid))
        from .chai_resident import predict
        from utils import read_json
        cache = {}
        return lambda payload: predict(read_json(payload["request"]), payload["result"], cache=cache)
    raise ValueError(f"unsupported resident model: {model}")
