"""Unit tests for aesthetic-compress-probe."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from aesthetic_compress_probe.core import build_reference_scene, evaluate_frame, save_report  # noqa: E402
from aesthetic_compress_probe.plot import render_pareto_chart  # noqa: E402


class AestheticCompressProbeTests(unittest.TestCase):
    def test_pareto_lossless_boundary_and_chart(self) -> None:
        scene = build_reference_scene(128, 128)
        rep = evaluate_frame(scene)
        self.assertGreaterEqual(rep.best_lossless_compression_x, 10.0)
        self.assertGreater(rep.baseline_focus_score, 10.0)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            jp = save_report(rep, out)
            cp = render_pareto_chart(rep, out / "pareto.png")
            self.assertTrue(jp.exists())
            self.assertTrue(cp.exists())
            self.assertGreater(cp.stat().st_size, 5000)


if __name__ == "__main__":
    unittest.main()
