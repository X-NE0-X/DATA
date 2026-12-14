"""Replay distributable calculations in fresh, per-paper directories."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


def replay(paper, path):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        with zipfile.ZipFile(path) as z:
            z.extractall(root)
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8",
                   OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
                   MPLBACKEND="Agg", MPLCONFIGDIR=str(root / "mpl"))
        env.pop("PYTHONOPTIMIZE", None)

        def run(name, *args, reference=None):
            result = subprocess.run([sys.executable, "-B", name, *args], cwd=root,
                                    env=env, capture_output=True, encoding="utf-8", timeout=360)
            if result.returncode:
                raise RuntimeError(name + " failed\n" + result.stdout[-450:] + result.stderr[-800:])
            if reference is not None:
                expected = (root / reference).read_text(encoding="utf-8")
                if expected.split() != result.stdout.split():
                    raise RuntimeError(name + " output differs from " + reference)
            print(f"Checked {name}", flush=True)
            return result.stdout

        if paper == "CrossImpact":
            log = (root / "anc" / "verification.txt").read_text(encoding="utf-8")
            scripts = [l.strip() for l in log.splitlines() if l.strip().endswith(".py")]
            if len(scripts) != 19 or any("/" in name or "\\" in name for name in scripts):
                raise ValueError("Unexpected list of numerical checks")
            outputs = [run("anc/" + name) for name in scripts]
            passes = sum(l.startswith("PASS") for text in outputs for l in text.splitlines())
            if passes != 55:
                raise ValueError(f"Expected 55 PASS lines, got {passes}")
            print("Confirmed 55 PASS lines")
        elif paper == "ForecastArchive":
            run("check_supplement.py")
            run("reproduce_archive.py", "--out", "regenerated")
            run("check_supplement.py", "--results", "regenerated")
            run("verify_archive.py")
        elif paper == "ForecastNoise":
            run("reproduce.py")
        elif paper == "FreshStatePrediction":
            run("anc/verify_small_cases.py")
            run("anc/plot_data_allocation.py")
        elif paper == "IncompleteTrajectories":
            for stem, output in [("verify", "verification"), ("binary_checks", "binary_verification"),
                                 ("review_checks", "review_verification"),
                                 ("extension_checks", "extension_verification")]:
                run(f"anc/{stem}.py", reference=f"anc/{output}.txt")
            run("anc/figure.py")
            run("anc/mechanism.py")
        elif paper == "PricingAdvice":
            for task in ("audit", "operations", "settlement", "supply", "invoice", "mandate", "fee_audit"):
                run(task + ".py")
        elif paper == "RenewalPrediction":
            run("reproduce_appendix.py")
        else:
            raise ValueError("No numerical replay defined for this paper")
        print(f"Verified {paper}", flush=True)


if __name__ == "__main__":
    name = sys.argv[1]
    replay(name, Path("build") / name / f"{name}_Replication.zip")
