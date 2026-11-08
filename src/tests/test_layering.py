"""Architecture rule: imports only point downward (kernel < biology < compute < lab)."""
import ast
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]

LAYERS = {"kernel": 0, "biology": 1, "compute": 2, "lab": 3}


def layer_of(module):
    root = module.split(".")[0]
    return LAYERS.get(root)


class LayeringTests(unittest.TestCase):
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
