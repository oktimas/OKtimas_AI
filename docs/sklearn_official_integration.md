# Official scikit-learn adapter

The existing `sklearn` tool is a separately labeled pure-Python approximation.
The new `sklearn_official` tool uses the optional `sklearn-official` package
extra and exposes a bounded, single-call `fit_predict` operation for
linear/logistic regression, decision trees, random forests, and KNN
classification. It accepts numeric feature matrices and JSON targets, caps
input text at 64 KiB, training rows at 2,000, and features at 64. Randomized
estimators use fixed random states; forest execution is single-threaded.

Models are not persisted, no files are written, and no network calls are made.
The official optional dependency is not installed by the project by default.
The local Python 3.15 environment has scikit-learn 1.9.1 installed, and a real
local linear-regression fit/predict smoke test passed.
