# Official LightGBM adapter

The existing `lightgbm` tool is a separately labeled pure-Python approximation.
The `lightgbm_official` tool is an optional path to the MIT LightGBM package
(`pip install ".[lightgbm-official]"`). It provides one-shot `fit_predict` for
classification or regression with numeric features. The shared input validator
caps each JSON input at 64 KiB, training/prediction data at 2,000 rows and 64
features. Training is limited to 25 trees, depth 6, one thread, and fixed
random state; models are not persisted and no network calls are made.

The package is absent from the current environment, so tests use a mocked
estimator and confirm a clear missing-dependency error. Real runtime and
Python 3.15 wheel compatibility remain unverified.
