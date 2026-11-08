"""Execute registered scientific actions and publish typed objects automatically."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
import importlib
from pathlib import Path
import uuid

from kernel.utils import digest, file_hash, read_json, write_json, now
from .domain import Candidate, Evaluation, Measurement, Prediction, Structure
from .lab import new_id
from .registry import normalize, OPERATIONS
from .tools.base import ToolContext, ToolRequest


class ToolFailure(RuntimeError):
    def __init__(self, message, *, stage, details=None, kind="tool_error", retryable=True):
        super().__init__(message)
        self.stage = stage
        self.details = details or {}
        self.kind = kind
        self.retryable = retryable


def outcome(data, *, production="not_applicable"):
    return {"execution": "succeeded", "production": production, "data": data}


class Operations:
    def __init__(self, lab, progress=None):
        self.lab = lab
        self.progress = progress or (lambda phase, result=None: None)

    def run(self, request, job_id=None):
        request = normalize(request)
        op = OPERATIONS[request["operation"]]
        if op.action not in {"inspect", "tools"}:
            self.lab._experiment(self.lab.store.read(), request.get("experiment"))
        self.progress("validating")
        return getattr(self, "_" + op.action)(op, request, job_id)

    def _call(self, name, params):
        self.progress(f"executing:{name}")
        if name in {"sample", "design", "perturb", "predict", "reward", "doctor", "number"}:
            from .tools.science import science_registry
            adapter = science_registry().get(name)
            action = name
        else:
            module = importlib.import_module("lab.tools." + name)
            adapter = getattr(module, name + "_registry")().get(name)
            action = "design" if name == "bindcraft2" else "generate" if name in {
                "boltzgen", "rfantibody", "iggm", "germinal"} else "predict"
        result = adapter.run(ToolRequest(action, params), ToolContext(self.lab.workspace, self.lab.campaign))
        if result.status != "completed":
            if result.outputs.get("error_type") == "ValueError":
                raise ValueError(result.outputs.get("error", f"Invalid {name} input"))
            raise ToolFailure(result.outputs.get("error", f"{name} failed"), stage=name,
                              kind=result.error_kind, retryable=result.retryable,
                              details={"outputs": dict(result.outputs), "artifacts": list(result.artifacts)})
        outputs = dict(result.outputs)
        if outputs.get("result_path"):
            native = read_json(self.lab.workspace.path(outputs["result_path"]))
        else:
            native = outputs
        from kernel.config import ROOT
        import inspect
        provenance = {"adapter_sha256": file_hash(inspect.getfile(type(adapter))),
                      "contract_sha256": self.lab.campaign.contract_sha256}
        manifest = ROOT / "assets/manifests" / f"{name}.json"
        if manifest.is_file():
            provenance.update(manifest=str(manifest.relative_to(ROOT)), manifest_sha256=file_hash(manifest))
        return native, {"tool": name, "outputs": outputs, "artifacts": list(result.artifacts), **provenance}

    def _source(self, request):
        ref = request.get("source")
        if ref is None or ref == "seed":
            existing = next((s for s in self.lab.list("structure") if s.source.get("campaign_seed")), None)
            if existing is None:
                batch = self.lab.register_batch(request["experiment"], "seed", [{
                    "sequence": self.lab.workspace.context()["target"]["seed_binder_sequence"],
                    "structure_file": "inputs/seed-complex.pdb"}],
                    source={"description": "Frozen campaign seed", "campaign_seed": True,
                            "contract_sha256": self.lab.campaign.contract_sha256}, role="reference")
                existing = self.lab.get(batch.items[0]["structure_id"], Structure)
            return existing.path, existing
        if ref.startswith("struct-"):
            # A prediction may guide design of a different sequence. Registration
            # preserves the parent and prevents unchanged sequences being relabeled.
            _, s = self.lab.resolve([ref], allow_prediction=True)[0]
            return s.path, s
        raise ValueError("source must be a registered structure ID or seed")

    def _generate(self, op, request, job_id):
        params = dict(request["parameters"])
        parent_ids = []
        parent = None
        if op.method == "mpnn":
            path, parent = self._source(request)
            params["source"] = path
            if parent:
                parent_ids = [parent.candidate_id]
        elif request.get("source"):
            raise ValueError(f"{op.method} does not accept a parent structure")
        if op.method == "germinal":
            params = {"max_trajectories": params["trajectories"], "max_passing_designs": params["passing_designs"]}
        native, source = self._call(op.adapter, params)
        designs = native["samples"] if op.method == "mpnn" else native.get("designs", [])
        rows = []
        for design in designs:
            rows.append({"sequence": design["sequence"], "structure_file": design.get("structure_file"),
                         "parent_ids": parent_ids, "source_structure_id": parent.id if parent else None, "metrics": design.get("metrics", {}),
                         "source": source | {"native_id": design.get("id"), "category": "generated"}})
        self.progress("recording")
        batch = self.lab.register_batch(request["experiment"], op.method, rows, parameters=request["parameters"],
                                       source=source, rejected=native.get("rejected", []), job_id=job_id)
        diagnostics = native.get("execution_evidence") or {}
        result = self._batch_summary(batch)
        if diagnostics:
            result["execution_evidence"] = diagnostics
        production = "partial" if diagnostics.get("errors") else "produced" if batch.items else "empty"
        return outcome(result, production=production)

    @staticmethod
    def _batch_summary(batch):
        return {"candidate_set_id": batch.id, "count": len(batch.items),
                "results_command": f"lab show results {batch.id}",
                "unique_candidates": len({item["candidate_id"] for item in batch.items}),
                "items": [{k: item[k] for k in ("candidate_id", "structure_id", "source_structure_id", "metrics") if k in item}
                          for item in batch.items]}

    def _structure(self, op, request, job_id):
        if op.method == "prepare":
            return self._prepare_structure(request, job_id)
        params = dict(request["parameters"])
        rows = []
        if op.method == "repack":
            selected = self.lab.resolve(request["refs"], require_structure=False)
            if not selected:
                raise ValueError("repack requires at least one candidate")
            path, parent = self._source(request)
            for candidate, old in selected:
                native, source = self._call("design", params | {"sequence": candidate.sequence, "source": path})
                rows.append({"sequence": candidate.sequence, "structure_file": native["structure_file"],
                             "parent_structure_id": parent.id if parent else None,
                             "source_structure_id": parent.id if parent else None, "source": source})
        else:
            selected = self.lab.resolve(request["refs"])
            if len(selected) != 1:
                raise ValueError("perturb requires exactly one structure")
            candidate, old = selected[0]
            native, source = self._call("perturb", params | {"source": old.path})
            rows = [{"sequence": candidate.sequence, "structure_file": item["structure_file"],
                     "parent_structure_id": old.id, "source": source | {"variant": item}}
                    for item in native["variants"]]
        batch = self.lab.register_batch(request["experiment"], op.name, rows,
                                       parameters=params, source={"tool": op.name}, job_id=job_id)
        return outcome(self._batch_summary(batch),
                       production="produced" if batch.items else "empty")

    def _prepare_structure(self, request, job_id):
        from Bio.PDB import PDBParser, MMCIFParser, PDBIO, Structure as BioStructure, Model
        source = self.lab.workspace.path(request.get("file", ""))
        parser = MMCIFParser(QUIET=True) if source.suffix.lower() in {".cif", ".mmcif"} else PDBParser(QUIET=True)
        raw = parser.get_structure("input", str(source))
        params = request["parameters"]
        models = list(raw)
        if params["model_index"] >= len(models):
            raise ValueError("model_index is outside input structure")
        model = models[params["model_index"]]
        if params["target_chain"] == params["binder_chain"]:
            raise ValueError("Target and binder chains must differ")
        normalized = BioStructure.Structure("prepared")
        out_model = Model.Model(0)
        normalized.add(out_model)
        mapping = {}
        for output_id, input_id in (("A", params["target_chain"]), ("B", params["binder_chain"])):
            if input_id not in model:
                raise ValueError(f"Input chain {input_id} is missing")
            chain = deepcopy(model[input_id])
            chain.detach_parent()
            chain.id = output_id
            residues = list(chain)
            # Assign through temporary negative ids to avoid collisions with existing numbers.
            for i, residue in enumerate(residues, 1):
                if residue.id[0] != " ":
                    raise ValueError("Non-protein residues require explicit input preparation")
                if residue.is_disordered():
                    raise ValueError("Ambiguous alternate residues require explicit selection")
                if any(atom.is_disordered() for atom in residue):
                    raise ValueError("Alternate atom locations require explicit selection")
                old_id = list(residue.id)
                residue.id = (" ", -i, " ")
                mapping[f"{output_id}:{i}"] = {"chain": input_id, "residue": old_id}
            for i, residue in enumerate(residues, 1):
                residue.id = (" ", i, " ")
            out_model.add(chain)
        path = self.lab.workspace.artifacts_dir / "prepared" / f"{new_id('prepare')}.pdb"
        path.parent.mkdir(parents=True, exist_ok=True)
        writer = PDBIO()
        writer.set_structure(normalized)
        writer.save(str(path))
        from biology.structures import pdb_sequences
        chains = pdb_sequences(path)
        batch = self.lab.register_batch(request["experiment"], "prepare", [
            {"sequence": chains["B"], "structure_file": str(path)}], parameters=params,
            source={"tool": "structure.prepare", "input_file": str(source.relative_to(self.lab.workspace.root)),
                    "residue_mapping": mapping}, job_id=job_id)
        return outcome(self._batch_summary(batch), production="produced")

    def _predict(self, op, request, job_id):
        selected = self.lab.resolve(request["refs"], require_structure=False, allow_prediction=True)
        if not selected:
            raise ValueError("predict needs candidate IDs")
        ids = []
        for candidate, structure in selected:
            if op.method == "af3":
                native, source = self._call("predict", {"sequence": candidate.sequence})
                raw_path = Path(native["artifacts"]["structure"])
                if not raw_path.is_absolute():
                    raw_path = self.lab.workspace.path(str(raw_path))
                path = raw_path.with_name(raw_path.stem + "-lab.pdb")
                from biology.structures import cif_to_pdb
                cif_to_pdb(raw_path, path)
                metrics = native["metrics"]
                protocol = self.lab.workspace.context()["reward"]["measurement_protocol"]
            else:
                if structure is None:
                    raise ValueError(f"{op.method} requires an A/B input structure")
                native, source = self._call(op.method, request["parameters"] | {"structure": structure.path})
                directory = self.lab.workspace.path(native["step_record"]).parent
                path = directory / native["prediction"]
                metrics = native.get("metrics") or native["summary"]
                protocol = request["parameters"]
            batch = self.lab.register_batch(request["experiment"], op.name, [{"sequence": candidate.sequence,
                                            "structure_file": str(path)}], source=source, role="prediction", job_id=job_id)
            prediction = Prediction(id=new_id("pred"), created_at=now(), candidate_id=candidate.id,
                                    structure_id=batch.items[0]["structure_id"], model=op.method,
                                    protocol=protocol, metrics=metrics, source=source,
                                    input_structure_id=structure.id if structure else None, job_id=job_id)
            self.lab.store.put(prediction)
            ids.append(prediction.id)
            self.progress("recording", {"prediction_ids": list(ids)})
        return outcome({"prediction_ids": ids, "count": len(ids)}, production="produced")

    def _measure(self, op, request, job_id):
        ids = []
        for candidate, structure in self.lab.resolve(request["refs"], allow_prediction=True):
            native, source = self._call("esmfold2", {"structure": structure.path})
            measurement = Measurement(id=new_id("measure"), created_at=now(), candidate_id=candidate.id,
                                      structure_id=structure.id, method="esmfold2-base300M-distogram",
                                      values=native["summary"], source=source, job_id=job_id,
                                      definitions={"interface_contacts_p50": "residue pairs with P(distance<5A)>0.5",
                                                   "contact_tm_inter": "custom function of expected distances; NOT native ipTM"})
            self.lab.store.put(measurement)
            ids.append(measurement.id)
            self.progress("recording", {"measurement_ids": list(ids)})
        if not ids:
            raise ValueError("measure needs input objects")
        return outcome({"measurement_ids": ids, "count": len(ids)}, production="produced")

    def _evaluate(self, op, request, job_id):
        from contextlib import ExitStack
        import fcntl
        import time
        from kernel.cancellation import Cancellation
        selected = self.lab.resolve(request["refs"], structure_id=request.get("structure_id"))
        directory = self.lab.workspace.root / "jobs/evaluation-locks"
        directory.mkdir(parents=True, exist_ok=True)
        # Distinct submission requests may overlap. Serialize only the shared
        # candidate/pose identities, then recheck completed evaluations under lock.
        with ExitStack() as stack:
            for key in sorted({digest({"candidate": c.id, "structure": s.id}) for c, s in selected}):
                handle = stack.enter_context((directory / key).open("a"))
                while True:
                    if Cancellation().is_set():
                        raise InterruptedError("Evaluation cancelled while waiting for another submission")
                    try:
                        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        break
                    except BlockingIOError:
                        self.progress("waiting:evaluation")
                        time.sleep(.2)
            return self._evaluate_locked(op, request, job_id)

    def _evaluate_locked(self, op, request, job_id):
        selected = self.lab.resolve(request["refs"], structure_id=request.get("structure_id"))
        if not selected:
            raise ValueError("evaluate needs nonempty candidate selection")
        keys = {(candidate.id, structure.id): digest({"candidate": candidate.id, "structure": structure.id,
                 "contract": self.lab.campaign.contract_sha256}) for candidate, structure in selected}
        existing = {e.source.get("evaluation_key"): e.id for e in self.lab.list("evaluation") if e.verdict != "incomplete"}
        resolved, pending, reused_ids = {}, [], set()
        for candidate, structure in selected:
            key = keys[candidate.id, structure.id]
            if key in existing:
                resolved[key] = existing[key]
                reused_ids.add(existing[key])
            else:
                pending.append((candidate, structure))
        # Keep AF3's native batch amortization. Different poses of the same sequence
        # go into separate panels because the fixed Reward forbids duplicate sequences.
        groups = []
        for pair in pending:
            for group in groups:
                if len(group) < 6 and all(c.id != pair[0].id for c, _ in group):
                    group.append(pair)
                    break
            else:
                groups.append([pair])
        def evaluate_group(group):
            panel_key = digest([keys[c.id, s.id] for c, s in group])
            output = f"artifacts/evaluation/{panel_key}"
            candidates_path = f"artifacts/requests/{panel_key}.json"
            write_json(self.lab.workspace.path(candidates_path), [
                {"id": c.id, "sequence": c.sequence, "structure_file": s.path} for c, s in group])
            native, source = self._call("reward", {"candidates": candidates_path, "output": output})
            while native.get("pending_candidates"):
                previous = len(native["pending_candidates"])
                native, source = self._call("reward", {"candidates": candidates_path, "output": output})
                if len(native.get("pending_candidates", [])) >= previous:
                    raise ToolFailure("Reward made no progress", stage="reward", details=source)
            rows = native.get("candidates", [])
            by_id = {row["id"]: row for row in rows}
            if len(rows) != len(by_id) or set(by_id) != {c.id for c, _ in group}:
                raise ToolFailure("Reward did not cover the submitted panel", stage="reward")
            records = []
            for candidate, structure in group:
                row = by_id[candidate.id]
                key = keys[candidate.id, structure.id]
                predicted = row.get('prediction')
                prediction_source = {}
                if predicted:
                    pid = predicted['id']
                    path, sha = self.lab.workspace.freeze(predicted['structure_file'])
                    origin = {'tool': 'evaluate.v4', 'input_type': 'sequence_only',
                              'prediction_cache_key': predicted['cache_key'],
                              'af3_files': predicted['artifact_provenance']['af3_files']}
                    predicted_structure = Structure(id='struct-' + pid, created_at=now(),
                        candidate_id=candidate.id, path=path, sha256=sha, role='prediction',
                        chains=structure.chains, source=origin)
                    prediction = Prediction(id=pid, created_at=now(), candidate_id=candidate.id,
                        structure_id=predicted_structure.id, model='af3',
                        protocol=self.lab.workspace.context()['reward']['measurement_protocol'],
                        metrics={k: v for k, v in predicted['metrics'].items()
                                 if k in {'external_plddt', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae', 'pdockq2'}},
                        source=origin, job_id=job_id)
                    records.extend([predicted_structure, prediction])
                    prediction_source = {'prediction_id': pid, 'prediction_reused': predicted['reused'],
                                         'prediction_reused_from': predicted['reused_from']}
                evaluation = Evaluation(id=new_id("eval"), created_at=now(), candidate_id=candidate.id,
                                        structure_id=structure.id, experiment_id=request["experiment"],
                                        contract_sha256=self.lab.campaign.contract_sha256,
                                        verdict=row["status"], failed_rules=row.get("failed_rules", []),
                                        checks=row.get("checks", {}), job_id=job_id,
                                        source=source | prediction_source | {"evaluation_key": key,
                                                        "evaluation_reused": False,
                                                        "reward_sha256": native.get("reward_sha256"), "ruleset": "v4"})
                records.append(evaluation)
            # Overlapping pose panels can finish together with the same Prediction.
            # Publish it once atomically; each pose still gets its own Evaluation.
            self.lab.store.transaction(lambda state: ([r for r in records if r.id not in state], None))
            return [r for r in records if isinstance(r, Evaluation)]

        # Independent panels can use different GPU workers. The fixed six-item
        # AF3 panel and scientific protocol remain unchanged.
        from concurrent.futures import ThreadPoolExecutor, as_completed
        import os
        parallel = int(os.environ.get("KANGTI_LAB_PARALLEL_EVALUATIONS", "4"))
        if not 1 <= parallel <= 32:
            raise ValueError("KANGTI_LAB_PARALLEL_EVALUATIONS must be in 1..32")
        if groups:
            with ThreadPoolExecutor(max_workers=min(parallel, len(groups))) as executor:
                futures = [executor.submit(evaluate_group, group) for group in groups]
                for future in as_completed(futures):
                    for evaluation in future.result():
                        resolved[evaluation.source["evaluation_key"]] = evaluation.id
                    self.progress("recording", {"evaluation_ids": list(resolved.values())})
        ids = [resolved[keys[c.id, s.id]] for c, s in selected]
        from .transparency import evaluation_response
        return outcome(evaluation_response(self.lab, ids, reused_ids, job_id, request['experiment']),
                       production="produced")

    def _inspect(self, op, request, job_id):
        from biology.structures import pdb_sequences
        rows = []
        if not request["refs"]:
            raise ValueError("inspect requires at least one input object")
        for candidate, structure in self.lab.resolve(request["refs"], require_structure=False, allow_prediction=True):
            item = {"candidate_id": candidate.id, "sequence": candidate.sequence, "length": len(candidate.sequence),
                    "structure_id": structure.id if structure else None}
            if structure:
                item["chains"] = pdb_sequences(self.lab.workspace.path(structure.path))
                item["structure_valid"] = True
            if request["parameters"]["number"]:
                item["numbering"], _ = self._call("number", {"sequence": candidate.sequence})
            rows.append(item)
        return outcome({"items": rows})

    def _tools(self, op, request, job_id):
        native, source = self._call("doctor", {})
        return outcome({"result": native, "source": source})
