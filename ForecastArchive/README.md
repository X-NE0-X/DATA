# What Can a Return Forecast Guarantee After the Spread? Sharp trading bounds from an unordered forecast archive

**Yiming Ma and Xinyu Chen** · Replication package 1.0.0

[Download ZIP](ForecastArchive_Replication.zip?raw=true) · [SHA-256](SHA256SUMS)

Supplement S1 contains 1,413 dated foreign-exchange forecasts and closing prices for seven contracts, transaction-cost scenarios, linear-program solutions and reference tables. The archived forecast outputs suffice to reconstruct the analysis without a trained model.

## Reproduction

The first check uses only the Python standard library. The remaining commands regenerate the tables and check the new solutions. The provenance file records the origin of the forecasts. No model checkpoint or training corpus is included.

~~~sh
python -B check_supplement.py
python -m pip install -r requirements.txt
python -B reproduce_archive.py --out regenerated
python -B check_supplement.py --results regenerated
python -B verify_archive.py
~~~

The ZIP contains 17 files including the internal SHA256SUMS manifest. Detailed instructions are in README.md inside the ZIP. Use a fresh extraction to preserve the archived reference results.
