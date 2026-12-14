# Can a Fund Deliver a Forecast?

**Yiming Ma and Xinyu Chen** · Replication package 1.0.0

[Download the complete ZIP](DeliverForecast_Replication.zip?raw=true) · [SHA-256](SHA256SUMS) · [Python requirements](requirements.txt)

This archive contains 143 files supporting the article and its Internet Appendix. The six-state model uses constructed distributions. The equity exercise covers 1,204 monthly observations from July 1926 through October 2026. The option exercise uses 108 month-ends from 2017 through 2025. The forecasting rules and hypothetical manager calls are described in the paper.

## Quick check

In a fresh directory containing the ZIP and SHA256SUMS, use CPython 3.12 and a POSIX shell.

```sh
sha256sum --check SHA256SUMS
python3.12 -m venv .venv
. .venv/bin/activate
python -m zipfile -e DeliverForecast_Replication.zip replication
cd replication
python -m pip install -r requirements.txt
python -B verify.py
```

The verifier checks the 142 files listed in the internal manifest and replays seven calculations, including an independent four-cell check. The full historical analysis requires the longer workflow in `REPRODUCE.md` inside the ZIP.

## Contents

| File in the archive | Purpose |
| --- | --- |
| `README.md` | Numerical examples, output descriptions and figure instructions |
| `REPRODUCE.md` | Full numerical workflow and input transformations |
| `PROOF_AUDIT.md` | Bounds for the two purchases that pass both tests |
| `SOURCES.tsv` | Original locations and checksums for third-party sources |
| `SHA256SUMS` | Per-file integrity checks |

The archive contains transformed inputs and calculated results. The original providers retain their raw files, and their terms apply to their data.
