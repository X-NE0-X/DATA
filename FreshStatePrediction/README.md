# When Do Unlabeled States Improve Markov Prediction?

**Xinyu Chen and Yiming Ma** · Replication package 1.0.0

[Download ZIP](FreshStatePrediction_Replication.zip?raw=true) · [SHA-256](SHA256SUMS)

Finite checks of Markov prediction with unlabeled states, including exact matching counts, stationary-state comparisons and fixed-start examples. The archive includes the figure calculation, plotting program and reference plot. The examples require no external observations.

## Reproduction

The finite checks use the Python standard library. The second command installs the packages needed only for regenerating the allocation plot. The archived plot is in the root directory.

~~~sh
python -B anc/verify_small_cases.py
python -m pip install numpy matplotlib
python -B anc/plot_data_allocation.py
~~~

The ZIP contains 6 files including the internal SHA256SUMS manifest. Detailed instructions are in README.md inside the ZIP. Use a fresh extraction to preserve the archived reference results.
