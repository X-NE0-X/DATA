# Polynomial-Time Minimax Prediction for Stationary Renewal Processes

**Xinyu Chen and Yiming Ma** · Replication package 1.0.0

[Download ZIP](RenewalPrediction_Replication.zip?raw=true) · [SHA-256](SHA256SUMS) · [Preprint](https://arxiv.org/abs/2611.01430)

Reproducibility materials for Appendix A of Polynomial-Time Minimax Prediction for Stationary Renewal Processes (arXiv:2611.01430). The archive includes the renewal predictor, an exhaustive finite check, and reference results for prefix masses, normalization and computational growth. No training data or external observations are required.

## Reproduction

The script uses Python 3.10 or later and the standard library. A fresh run rewrites appendix_results.json in the extracted directory. Timings may differ from the reference results.

~~~sh
python -B reproduce_appendix.py
~~~

The ZIP contains 5 files including the internal SHA256SUMS manifest. Detailed instructions are in README.txt inside the ZIP. Use a fresh extraction to preserve the archived reference results.
