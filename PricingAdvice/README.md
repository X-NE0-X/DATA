# Pricing Advice When Buyers Can Act on Their Own

**Yiming Ma and Xinyu Chen** · Replication package 1.0.0

[Download ZIP](PricingAdvice_Replication.zip?raw=true) · [SHA-256](SHA256SUMS)

Replication code for the pricing, production and portfolio examples. Includes aggregate cell statistics, fitted portfolios, fee schedules, a public filing index and reference results. The source and monthly return series are excluded. The input preparation script rebuilds the required panel from files obtained directly from the Kenneth R. French Data Library.

## Reproduction

The following checks need no private data or downloads beyond the Python dependencies. For the three historical return checks, consult REPRODUCE.md in the archive to obtain and prepare the source files locally.

~~~sh
python -m pip install -r inputs/requirements.txt
for task in audit operations settlement supply invoice mandate fee_audit; do
    python -B -Werror "$task.py" || exit 1
done
~~~

The ZIP contains 26 files including the internal SHA256SUMS manifest. Detailed instructions are in REPRODUCE.md inside the ZIP. Use a fresh extraction to preserve the archived reference results.
