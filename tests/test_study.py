import json
import os
import subprocess
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import analysis  # noqa: E402
import pipeline as P  # noqa: E402


def test_decide_tie_and_outside():
    assert analysis.decide([0.01, 0.0, 0.005, 0.002, -0.003])["verdict"] == "tie"
    assert analysis.decide([0.2, 0.21, 0.19, 0.2])["verdict"] == "density better"
    assert analysis.decide([-0.2, -0.21, -0.19, -0.2])["verdict"] == "supercluster better"
    assert analysis.decide([0.0, 0.1, -0.1, 0.05])["verdict"] == "inconclusive"


def test_mechanism_check():
    assert analysis.mechanism_check([0.9, 0.8], [0.95, 0.85])["holds"]
    assert not analysis.mechanism_check([0.9, 0.8], [0.95, 0.8])["holds"]


def test_drop_small():
    out = P.drop_small(np.array([0, 0, 0, 1, -1]), 2)
    assert out.tolist() == [0, 0, 0, -1, -1]


def test_planted_blobs_recovered():
    rng = np.random.default_rng(0)
    centers = np.repeat(np.array([[0, 0], [6, 6], [0, 6]]), 2000, 0)
    u = P.to_unit((rng.normal(size=(6000, 2)) + centers).astype(np.float32))
    r = P.evaluate(u, np.repeat([0, 1, 2], 2000), {})
    assert r["density_clusters"] == 3
    assert r["nmi_density_covered"] > 0.95
    assert r["sc_coverage"] >= P.SC_MIN_COVERAGE


def test_density_wasm_peak_locations(tmp_path):
    yy, xx = np.mgrid[0:200, 0:200]
    d = np.exp(-((xx - 50) ** 2 + (yy - 50) ** 2) / 200) + np.exp(-((xx - 150) ** 2 + (yy - 140) ** 2) / 300)
    dp = tmp_path / "d.f32"
    d.astype("<f4").tofile(dp)
    out = tmp_path / "o.json"
    subprocess.run(["node", os.path.join(PKG, "src", "density_clusters.mjs"), str(dp), "200", "200", "-", str(out)], check=True)
    peaks = sorted(tuple(c["maxDensityLocation"]) for c in json.loads(out.read_text())["clusters"])
    assert peaks == [(50, 50), (150, 140)]


def test_runner_refuses_without_valid_seal(tmp_path, monkeypatch):
    import run_primary
    seal = os.path.join(PKG, "results", "freeze.json")
    if not os.path.exists(seal):
        with pytest.raises(SystemExit, match="no seal"):
            run_primary.main(str(tmp_path / "primary"))
    else:
        monkeypatch.setattr(run_primary.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
        with pytest.raises(SystemExit, match="seal check failed"):
            run_primary.main(str(tmp_path / "primary"))


def test_runner_refuses_existing_output(tmp_path, monkeypatch):
    import run_primary
    monkeypatch.setattr(run_primary.os.path, "exists", lambda p: True)
    monkeypatch.setattr(run_primary.integrity, "check_seal", lambda pkg: [])
    existing = tmp_path / "primary"
    existing.mkdir()
    with pytest.raises(FileExistsError):
        run_primary.main(str(existing))


def test_unit_refuses_overwrite(tmp_path):
    out = tmp_path / "u.json"
    out.write_text("{}")
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_unit.py"), "--seed", "0", "--out", str(out)],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "refusing to overwrite" in r.stderr
