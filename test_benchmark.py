import tempfile
import unittest
from pathlib import Path

import numpy as np
from run_all import FEATURES, WIDTHS, load_data, metrics


class BenchmarkTests(unittest.TestCase):
    def test_recall_by_type(self):
        y = np.array([True, True, False, False])
        unknown = np.array([True, False, False, False])
        d = np.array([True, False, False, True])
        m = metrics(y, d, unknown)
        self.assertEqual((m["known_recall"], m["unseen_recall"]), (0, 1))
        self.assertEqual((m["fpr"], m["precision"], m["f1"]), (.5, .5, .5))
        self.assertIsNone(m["auc"])

    def test_constant_predictions_are_retained(self):
        y = np.array([True, False])
        m = metrics(y, np.zeros_like(y), y, np.zeros(2))
        self.assertEqual((m["precision"], m["recall"], m["auc"]), (0, 0, .5))

    def test_architectures(self):
        self.assertEqual(len(set(FEATURES)), 20)
        for name, target in [("compact", 521), ("large", 49321)]:
            widths = [20, *WIDTHS[name], 1]
            self.assertEqual(sum((a+1)*b for a,b in zip(widths,widths[1:])), target)

    def test_bad_input_stops_before_parsing(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            with self.assertRaisesRegex(SystemExit, "Missing"):
                load_data(path)
            (path/"KDDTrain+.txt").write_text("invalid")
            with self.assertRaisesRegex(SystemExit, "Unexpected bytes"):
                load_data(path)

    @unittest.skipUnless(Path("data/KDDTrain+.txt").exists(), "optional benchmark files")
    def test_reference_split(self):
        X, T, y, truth, unseen = load_data(Path("data"))
        self.assertEqual(list(X.columns), list(T.columns))
        self.assertTrue(set(FEATURES).issubset(X.columns))
        self.assertEqual(((~y).sum(), (truth & ~unseen).sum(), unseen.sum()), (67343,9083,3750))
