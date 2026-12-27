# CatBoost local model fitting

The optional CatBoost client is registered as `catboost_model`; install the
upstream package with:

```powershell
python -m pip install ".[catboost]"
```

`fit_predict` accepts numeric feature rows and matching numeric regression
targets or string/integer/boolean classification labels. It is local-only,
limits rows/features/iterations/depth, disables CatBoost file output, and uses
one worker. Returned predictions are explicitly **in-sample**; this tool does
not report them as a held-out score or as proof of model quality. It does not
persist a model or download data.
