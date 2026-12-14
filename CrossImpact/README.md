# What Does Cross-Impact Reveal About Private Information?

**Yiming Ma and Xinyu Chen** · Replication package 1.0.0

[Download ZIP](CrossImpact_Replication.zip?raw=true) · [SHA-256](SHA256SUMS)

Synthetic market calculations and checks of published cross-impact moments from Back and Crotty (2015). Includes public table entries, constructed examples, numerical certificates, three sets of plot coordinates and reference output. The underlying trade-level panel is not included.

## Reproduction

From the extracted root, the 19 checks use NumPy, SciPy and python-flint. The optional comparison with the published article requires a separately obtained PDF.

~~~sh
python -m pip install -r anc/requirements.txt
bash anc/run_checks.sh python
~~~

The ZIP contains 32 files including the internal SHA256SUMS manifest. Detailed instructions are in anc/README.md inside the ZIP. Use a fresh extraction to preserve the archived reference results.
