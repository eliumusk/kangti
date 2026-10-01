import copy
import hashlib
from pathlib import Path
import tempfile
import unittest

from kangti.scoring.measure import prediction_input


class TargetMsaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "target.a3m"
        self.path.write_text(">query\nACDE\n>homolog\nACqqD-\n")
        self.protocol = {"msa_mode": "target", "templates": "none", "af3_seeds": [7],
                         "target_msa": {"path": "target.a3m", "sha256": hashlib.sha256(self.path.read_bytes()).hexdigest()}}
        self.target = {"chain_sequences": {"A": "ACDE"}}
        self.candidate = {"sequence": "VWY"}

    def build(self):
        return prediction_input(self.root, self.protocol, self.target, self.candidate)

    def test_only_target_receives_msa_and_no_msa_input_is_unchanged(self):
        data = self.build()
        self.assertEqual(data["sequences"][0]["protein"]["unpairedMsa"], self.path.read_text())
        binder = data["sequences"][1]["protein"]
        self.assertEqual((binder["sequence"], binder["unpairedMsa"], binder["pairedMsa"], binder["templates"]),
                         ("VWY", "", "", []))
        self.protocol = {"msa_mode": "none", "templates": "none", "af3_seeds": [7]}
        data["sequences"][0]["protein"]["unpairedMsa"] = ""
        self.assertEqual(self.build(), data)

    def test_missing_changed_or_wrong_target_artifact_fails_closed(self):
        original = self.path.read_text()
        self.path.unlink()
        with self.assertRaisesRegex(ValueError, "checksum"):
            self.build()
        self.path.write_text(original + "\n")
        with self.assertRaisesRegex(ValueError, "checksum"):
            self.build()
        self.path.write_text(original)
        self.target["chain_sequences"]["A"] = "ACDF"
        with self.assertRaisesRegex(ValueError, "query"):
            self.build()

    def test_invalid_alignments_are_rejected_even_with_valid_checksum(self):
        for msa in ("ACDE", ">query\nACDE\n", ">query\nACDE\n>homolog\nACD\n",
                    ">query\nACDE\n>homolog\nACD*\n", ">query\nACDE\n>empty\n"):
            with self.subTest(msa=msa):
                self.path.write_text(msa)
                self.protocol["target_msa"]["sha256"] = hashlib.sha256(self.path.read_bytes()).hexdigest()
                with self.assertRaises(ValueError):
                    self.build()

    def test_protocol_never_silently_ignores_msa_or_enables_templates(self):
        original = copy.deepcopy(self.protocol)
        for key, value in (("msa_mode", "none"), ("msa_mode", "binder"), ("templates", "known_complex")):
            self.protocol = original | {key: value}
            with self.assertRaises(ValueError):
                self.build()
        self.protocol = original
        del self.protocol["target_msa"]
        with self.assertRaisesRegex(ValueError, "requires"):
            self.build()


if __name__ == "__main__":
    unittest.main()
