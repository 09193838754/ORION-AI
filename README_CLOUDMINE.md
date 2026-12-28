# AEGIS CloudMine X

Read-only mining intelligence and economics engine for ZEC, XMR, RVN, LTC and DOGE. It stress-tests operator-supplied assumptions and issues advisory decisions; it does not execute mining or use GitHub/Colab as mining workers.

Run:
python cloudmine.py --input examples/cloudmine_candidates.example.json --out cloudmine-report.json
python -m unittest tests.test_cloudmine -v

See docs/CLOUDMINE_X.md for formulas, advisory stress gates, supported profiles and limitations. The intelligence layer is not live-data powered and cannot earn mining rewards by itself.
