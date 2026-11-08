"""Reproduce published numerical values with the installed scientific environment."""
from pathlib import Path
import tempfile
import unittest

from biology.af3 import confidence_metrics
from biology.ipsae import calculate
from kernel.config import ROOT, load_context
from kernel.utils import read_json


class PublicReferenceTests(unittest.TestCase):
    def test_public_ipsae_and_confidence_values(self):
        fixture = Path(__file__).parent / "fixtures/ipsae"
        paths = {"structure": fixture / "fold_aurka_0_tpx2_0_model_0.cif",
                 "full_data": fixture / "fold_aurka_0_tpx2_0_full_data_0.json"}
        with tempfile.TemporaryDirectory() as tmp:
            config = load_context("pdl1", tmp)["calculator"]["ipsae"]
            values, _ = calculate(ROOT, config, paths, Path(tmp) / "ipsae", "A", "B")
            self.assertEqual(values, {"ipsae": 0.866498, "pdockq2": 0.7120})
        values, missing = confidence_metrics(read_json(paths["full_data"]))
        self.assertAlmostEqual(values["external_plddt"], 0.8987513257575758)
        self.assertAlmostEqual(values["external_pae"], 5.273879205688519)
        self.assertEqual(set(missing), {"external_iptm", "external_ptm"})
