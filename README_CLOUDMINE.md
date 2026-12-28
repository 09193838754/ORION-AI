# AEGIS CloudMine X

Read-only mining economics and algorithm-compatibility engine for ZEC, XMR, RVN, LTC and DOGE. It does not execute mining or use GitHub/Colab as mining workers.

Run:
python cloudmine.py --input examples/cloudmine_candidates.example.json --out cloudmine-report.json
python -m unittest tests.test_cloudmine -v

See docs/CLOUDMINE_X.md for formulas, supported profiles and limitations.
