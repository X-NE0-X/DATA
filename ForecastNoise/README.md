# Buying the Noise in a Rival's Forecast

**Yiming Ma and Xinyu Chen** · Replication package 1.0.0

[Download ZIP](ForecastNoise_Replication.zip?raw=true) · [SHA-256](SHA256SUMS)

Constructed market examples for the information and contracting results. The package contains exact finite checks, C++17 region certificates, and recorded reference outputs. All numerical inputs come from theoretical examples.

## Reproduction

The Python checks use the standard library. The optional full region verification requires a C++17 compiler with signed 128-bit integers. The supplied output was generated with GCC 14.2.0.

~~~sh
python -B reproduce.py
# Optional full region verification
python -B reproduce.py --regions
~~~

The ZIP contains 24 files including the internal SHA256SUMS manifest. Detailed instructions are in README.md inside the ZIP. Use a fresh extraction to preserve the archived reference results.
