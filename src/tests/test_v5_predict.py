import unittest
from types import SimpleNamespace

import numpy as np

from biology.v5_predict import _chai_pair_matrix


class ChaiNativeOutputTests(unittest.TestCase):
    def test_pair_confidence_removes_only_singleton_batch_axis(self):
        ranked = SimpleNamespace(ptm_scores=SimpleNamespace(
            per_chain_pair_iptm=np.array([[[0.8, 0.6], [0.7, 0.9]]])))
        self.assertEqual(_chai_pair_matrix(ranked), [[0.8, 0.6], [0.7, 0.9]])

    def test_pair_confidence_rejects_ambiguous_shape(self):
        ranked = SimpleNamespace(ptm_scores=SimpleNamespace(
            per_chain_pair_iptm=np.zeros((2, 2, 2))))
        with self.assertRaisesRegex(ValueError, "unexpected shape"):
            _chai_pair_matrix(ranked)


if __name__ == "__main__":
    unittest.main()
