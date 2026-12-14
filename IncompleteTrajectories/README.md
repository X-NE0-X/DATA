# Learning to Predict from Incomplete Trajectories under Absolute Regularity

**Xinyu Chen and Yiming Ma** · Replication package 1.0.0

[Download ZIP](IncompleteTrajectories_Replication.zip?raw=true) · [SHA-256](SHA256SUMS)

Finite calculations for prediction from incomplete trajectories. The archive includes the learner, coupling and binary-law checks, exact risk calculations, verification logs and scripts for the two figures. The examples are generated from the mathematical constructions in the paper.

## Reproduction

Python 3.11 or later is sufficient for the four numerical checks. NumPy and Matplotlib are optional for regenerating the two figures. Run these commands at the root of a fresh extraction.

~~~sh
python -B anc/verify.py
python -B anc/binary_checks.py
python -B anc/review_checks.py
python -B anc/extension_checks.py
~~~

The ZIP contains 15 files including the internal SHA256SUMS manifest. Detailed instructions are in anc/README.md inside the ZIP. Use a fresh extraction to preserve the archived reference results.
