"""Architecture rule: imports only point downward (kernel < biology < compute < lab)."""
import ast
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]

LAYERS = {"kernel": 0, "biology": 1, "compute": 2, "lab": 3}


def layer_of(module):
    root = module.split(".")[0]
    return LAYERS.get(root)


BIO_HEAVY = {"structures", "perturb"}

LAB_GROUPS = {"core": 0, "orchestration": 1, "observation": 2, "entry": 3}
LAB_MODULES = {
    **{name: "core" for name in ("domain", "store", "workspace", "contract", "lab",
                                 "provenance", "transparency", "interaction", "diversity")},
    **{name: "orchestration" for name in ("registry", "jobs", "operations", "tools")},
    **{name: "orchestration" for name in ("runtime", "actions")},
    **{name: "observation" for name in ("catalogue", "facts", "history", "discovery", "views", "queries")},
    **{name: "entry" for name in ("cli", "api", "server", "launch", "harness", "__main__", "__init__")},
}


def lab_level(module):
    if not module.startswith("lab"):
        return None
    parts = module.split(".")
    name = parts[1] if len(parts) > 1 else "__init__"
    return LAB_GROUPS[LAB_MODULES[name]]


class LayeringTests(unittest.TestCase):
    def test_lab_internal_groups_point_downward(self):
        violations = []
        for path in (SRC / "lab").rglob("*.py"):
            if "__pycache__" in path.parts:
                continue
            relative = path.relative_to(SRC)
            own = lab_level(".".join(relative.with_suffix("").parts))
            tree = ast.parse(path.read_text())
            package = ".".join(relative.with_suffix("").parts)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom):
                    if node.level:
                        base = package.split(".")[: len(package.split(".")) - node.level]
                        names = [".".join(base + ([node.module] if node.module else []))]
                    else:
                        names = [node.module or ""]
                else:
                    continue
                for name in names:
                    target = lab_level(name)
                    if target is None:
                        continue
                    if target > own or (own == 2 and target == 1):
                        violations.append(f"{relative}: imports upward {name}")
        self.assertEqual(violations, [])


    def test_lab_keeps_bio_dependent_modules_lazy(self):
        violations = []
        for path in (SRC / "lab").rglob("*.py"):
            if "__pycache__" in path.parts:
                continue
            tree = ast.parse(path.read_text())
            for node in tree.body:
                module = None
                if isinstance(node, ast.Import):
                    module = node.names[0].name
                elif isinstance(node, ast.ImportFrom) and node.level:
                    continue
                elif isinstance(node, ast.ImportFrom):
                    module = node.module
                if module and module.startswith("biology.") and module.split(".")[1] in BIO_HEAVY:
                    violations.append(f"{path.relative_to(SRC)}: top-level import of {module}")
        self.assertEqual(violations, [])

    def test_no_statement_after_raise_or_return(self):
        violations = []

        class Scan(ast.NodeVisitor):
            def check(self, body, where):
                for i, stmt in enumerate(body[:-1]):
                    if isinstance(stmt, (ast.Return, ast.Raise)):
                        violations.append(f"{where}: unreachable statement at line {body[i + 1].lineno}")

            def visit(self, node):
                for attr in ("body", "orelse", "finalbody"):
                    body = getattr(node, attr, None)
                    if isinstance(body, list) and body and isinstance(body[0], ast.stmt):
                        self.check(body, f"{type(node).__name__}@{getattr(node, 'lineno', 0)}")
                        for stmt in body:
                            self.visit(stmt)

        for path in SRC.rglob("*.py"):
            if any(part in {"tests", "vendor", "__pycache__"} for part in path.parts):
                continue
            tree = ast.parse(path.read_text())
            Scan().visit(tree)
        self.assertEqual(violations, [])

    def test_imports_only_point_downward(self):
        violations = []
        for path in SRC.rglob("*.py"):
            if any(part in {"tests", "vendor", "__pycache__"} for part in path.parts):
                continue
            relative = path.relative_to(SRC)
            if relative.parts[0] not in LAYERS:
                continue
            own = LAYERS[relative.parts[0]]
            tree = ast.parse(path.read_text())
            package = ".".join(relative.with_suffix("").parts)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom):
                    if node.level:
                        base = package.split(".")[: len(package.split(".")) - node.level]
                        names = [".".join(base + ([node.module] if node.module else []))]
                    else:
                        names = [node.module or ""]
                else:
                    continue
                for name in names:
                    target = layer_of(name)
                    if target is not None and target > own:
                        violations.append(f"{relative}: imports upward {name}")
        self.assertEqual(violations, [])


if __name__ == "__main__":
    unittest.main()
