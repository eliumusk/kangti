"""Execute registered scientific actions and publish typed objects automatically."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
import importlib
from pathlib import Path
import uuid

from utils import digest, read_json, write_json, now
from .domain import Candidate, Evaluation, Measurement, Prediction, Structure
from .lab import new_id
from .registry import normalize, OPERATIONS
from .tools.base import ToolContext, ToolRequest


class ToolFailure(RuntimeError):
    def __init__(self, message, *, stage, details=None):
        super().__init__(message)
        self.stage = stage
        self.details = details or {}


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
            raise ToolFailure(result.outputs.get("error", f"{name} failed"), stage=name,
                              details={"outputs": dict(result.outputs), "artifacts": list(result.artifacts)})
        outputs = dict(result.outputs)
        if outputs.get("result_path"):
            native = read_json(self.lab.workspace.path(outputs["result_path"]))
        else:
            native = outputs
        return native, {"tool": name, "outputs": outputs, "artifacts": list(result.artifacts)}

    def _source(self, request):
        ref = request.get("source")
        if ref is None or ref == "seed":
            return "inputs/seed-complex.pdb", None
        if ref.startswith("struct-"):
            s = self.lab.get(ref, Structure)
            return s.path, s
        raise ValueError("source must be a registered structure ID or seed")

    def _generate(self, op, request, job_id):
        params = dict(request["parameters"])
        parent_ids = []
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
                         "parent_ids": parent_ids, "metrics": design.get("metrics", {}),
                         "source": source | {"native_id": design.get("id"), "category": "generated"}})
        self.progress("recording")
        batch = self.lab.register_batch(request["experiment"], op.method, rows, parameters=request["parameters"],
                                       source=source, rejected=native.get("rejected", []), job_id=job_id)
        return outcome({"candidate_set_id": batch.id, "count": len(batch.items), "items": batch.items,
                        "source": source}, production="produced" if batch.items else "empty")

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
                             "parent_structure_id": parent.id if parent else None, "source": source})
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
        return outcome({"candidate_set_id": batch.id, "count": len(batch.items), "items": batch.items},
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
        return outcome({"candidate_set_id": batch.id, "items": batch.items, "count": len(batch.items)}, production="produced")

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
        selected = self.lab.resolve(request["refs"], structure_id=request.get("structure_id"))
        if not selected:
            raise ValueError("evaluate needs nonempty candidate selection")
        ids = []
        for candidate, structure in selected:
            key = digest({"candidate": candidate.id, "structure": structure.id,
                          "contract": self.lab.campaign.contract_sha256})
            existing = next((e for e in self.lab.list("evaluation") if e.source.get("evaluation_key") == key
                             and e.verdict != "incomplete"), None)
            if existing:
                ids.append(existing.id)
                continue
            output = f"artifacts/evaluation/{key}"
            candidates_path = f"artifacts/requests/{key}.json"
            write_json(self.lab.workspace.path(candidates_path), [{"id": candidate.id,
                       "sequence": candidate.sequence, "structure_file": structure.path}])
            native, source = self._call("reward", {"candidates": candidates_path, "output": output})
            while native.get("pending_candidates"):
                previous = len(native["pending_candidates"])
                native, source = self._call("reward", {"candidates": candidates_path, "output": output})
                if len(native.get("pending_candidates", [])) >= previous:
                    raise ToolFailure("Reward made no progress", stage="reward", details=source)
            rows = native.get("candidates", [])
            if len(rows) != 1 or rows[0]["id"] != candidate.id:
                raise ToolFailure("Reward did not cover submitted candidate", stage="reward")
            row = rows[0]
            evaluation = Evaluation(id=new_id("eval"), created_at=now(), candidate_id=candidate.id,
                                    structure_id=structure.id, experiment_id=request["experiment"],
                                    contract_sha256=self.lab.campaign.contract_sha256,
                                    verdict=row["status"], failed_rules=row.get("failed_rules", []),
                                    checks=row.get("checks", {}), job_id=job_id,
                                    source=source | {"evaluation_key": key, "reward_sha256": native.get("reward_sha256"),
                                                    "ruleset": "v4"})
            self.lab.store.put(evaluation)
            ids.append(evaluation.id)
            self.progress("recording", {"evaluation_ids": list(ids)})
        return outcome({"evaluation_ids": ids, "verdicts": {e: self.lab.get(e).verdict for e in ids},
                        "count": len(ids)}, production="produced")

    def _inspect(self, op, request, job_id):
        from biology.structures import pdb_sequences
        rows = []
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
