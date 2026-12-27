# Official XGBoost adapter

The existing `xgboost` tool is a separately labeled pure-Python approximation.
The `xgboost_official` tool is an optional path to the Apache-2.0 XGBoost
package (`pip install ".[xgboost-official]"`). It supports one-shot
`fit_predict` for classification or regression, with numeric, rectangular
features; up to 2,000 rows, 64 features, and 64 KiB of JSON per input. The
adapter fixes the random state, limits training to 25 trees and one thread,
and does not persist models or contact a service.

The package is not installed in the current Python 3.15 environment, so its
real runtime and wheel compatibility remain unverified; tests use a mocked
estimator and confirm a clear missing-dependency error.
