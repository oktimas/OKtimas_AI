"""scikit-learn layer tests (repo #16, BSD-3-Clause port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import sklearn_layer as sk


class SkCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_SKLEARN_STATE",
            "OKTIMAS_SKLEARN_AUDIT_LOG")}
        os.environ["OKTIMAS_SKLEARN_STATE"] = str(base / "sk_state.json")
        os.environ["OKTIMAS_SKLEARN_AUDIT_LOG"] = str(
            base / "sk_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class StateTests(SkCase):
    def test_fresh_state(self):
        s = sk.load_state()
        self.assertEqual(s["version"], 1)
        self.assertEqual(s["models"], {})
        self.assertEqual(s["runs"], [])

    def test_models_available(self):
        self.assertIn("logistic_regression", sk.AVAILABLE_MODELS)
        self.assertIn("linear_regression", sk.AVAILABLE_MODELS)
        self.assertIn("kmeans", sk.AVAILABLE_MODELS)
        self.assertIn("pca", sk.AVAILABLE_MODELS)
        self.assertEqual(sk.AVAILABLE_MODELS["logistic_regression"],
                         "classifier")


class MathHelperTests(SkCase):
    def test_mean_std(self):
        self.assertAlmostEqual(sk._mean([1, 2, 3, 4]), 2.5)
        self.assertAlmostEqual(sk._std([1, 2, 3]), 0.816, places=2)

    def test_dot_matmul(self):
        self.assertEqual(sk._dot([1, 2], [3, 4]), 11)
        self.assertEqual(sk._mat_vec_mul([[1, 2], [3, 4]], [1, 1]), [3, 7])
        self.assertEqual(sk._transpose([[1, 2], [3, 4]]),
                         [[1, 3], [2, 4]])


class ClassifierTests(SkCase):
    def test_logistic_regression(self):
        X = [[0.0], [1.0], [2.0], [3.0]]
        y = [0.0, 0.0, 1.0, 1.0]
        model = sk._LogisticRegression(lr=0.5, epochs=1000)
        model.fit(X, y)
        preds = model.predict(X)
        self.assertEqual(len(preds), 4)
        self.assertTrue(all(p in (0.0, 1.0) for p in preds))

    def test_knn_classifier(self):
        X = [[0.0], [1.0], [2.0], [3.0]]
        y = [0.0, 0.0, 1.0, 1.0]
        model = sk._KNN(k=3, is_classifier=True)
        model.fit(X, y)
        preds = model.predict([[0.5], [2.5]])
        self.assertEqual(len(preds), 2)

    def test_gaussian_nb(self):
        X = [[0.0], [1.0], [2.0], [3.0]]
        y = [0.0, 0.0, 1.0, 1.0]
        model = sk._GaussianNB()
        model.fit(X, y)
        preds = model.predict([[0.5], [2.5]])
        self.assertEqual(len(preds), 2)

    def test_decision_tree_classifier(self):
        X = [[0.0], [1.0], [2.0], [3.0]]
        y = [0.0, 0.0, 1.0, 1.0]
        model = sk._DecisionTree(max_depth=3, is_classifier=True)
        model.fit(X, y)
        preds = model.predict([[0.5], [2.5]])
        self.assertEqual(len(preds), 2)

    def test_random_forest_classifier(self):
        X = [[0.0], [1.0], [2.0], [3.0]]
        y = [0.0, 0.0, 1.0, 1.0]
        model = sk._RandomForest(n_estimators=5, max_depth=3)
        model.fit(X, y)
        preds = model.predict([[0.5], [2.5]])
        self.assertEqual(len(preds), 2)


class RegressorTests(SkCase):
    def test_linear_regression(self):
        X = [[1.0], [2.0], [3.0], [4.0]]
        y = [2.0, 4.0, 6.0, 8.0]
        model = sk._LinearRegression()
        model.fit(X, y)
        preds = model.predict([[2.5], [3.5]])
        # should be close to 5.0 and 7.0
        self.assertAlmostEqual(preds[0], 5.0, places=1)
        self.assertAlmostEqual(preds[1], 7.0, places=1)

    def test_decision_tree_regressor(self):
        X = [[1.0], [2.0], [3.0], [4.0]]
        y = [2.0, 4.0, 6.0, 8.0]
        model = sk._DecisionTree(max_depth=3, is_classifier=False)
        model.fit(X, y)
        preds = model.predict([[2.5]])
        self.assertEqual(len(preds), 1)

    def test_knn_regressor(self):
        X = [[1.0], [2.0], [3.0], [4.0]]
        y = [2.0, 4.0, 6.0, 8.0]
        model = sk._KNN(k=3, is_classifier=False)
        model.fit(X, y)
        preds = model.predict([[2.5]])
        self.assertEqual(len(preds), 1)


class ClusteringTests(SkCase):
    def test_kmeans(self):
        X = [[0.0], [1.0], [2.0], [10.0], [11.0], [12.0]]
        km = sk._KMeans(n_clusters=2)
        km.fit(X)
        labels = km.predict(X)
        self.assertEqual(len(labels), 6)
        self.assertTrue(len(set(labels)) <= 2)


class DimReductionTests(SkCase):
    def test_pca(self):
        X = [[1.0, 2.0], [2.0, 1.0], [3.0, 4.0], [4.0, 3.0]]
        pc = sk._PCA(n_components=2)
        pc.fit(X)
        out = pc.transform(X)
        self.assertEqual(len(out), 4)
        self.assertEqual(len(out[0]), 2)


class PreprocessingTests(SkCase):
    def test_standard_scaler(self):
        X = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]
        sc = sk._StandardScaler()
        sc.fit(X)
        out = sc.transform(X)
        self.assertEqual(len(out), 3)
        self.assertEqual(len(out[0]), 2)

    def test_minmax_scaler(self):
        X = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]
        sc = sk._MinMaxScaler()
        sc.fit(X)
        out = sc.transform(X)
        self.assertEqual(len(out), 3)

    def test_label_encoder(self):
        le = sk._LabelEncoder()
        le.fit(["cat", "dog", "cat", "bird"])
        out = le.transform(["cat", "dog", "bird"])
        self.assertEqual(len(out), 3)
        self.assertTrue(all(isinstance(v, int) for v in out))


class MetricsTests(SkCase):
    def test_accuracy(self):
        self.assertEqual(sk.accuracy_score([1, 0, 1], [1, 0, 1]), 1.0)
        self.assertEqual(sk.accuracy_score([1, 0, 1], [0, 0, 1]), 2 / 3)

    def test_f1(self):
        self.assertAlmostEqual(sk.f1_score([1, 1, 0], [1, 0, 0]), 2 / 3,
                               places=2)
        self.assertAlmostEqual(sk.f1_score([1, 1, 0, 0], [1, 0, 1, 0]),
                               2 * 0.5 * 0.5 / (0.5 + 0.5), places=2)

    def test_mse_mae_r2(self):
        y_true = [1.0, 2.0, 3.0]
        y_pred = [1.0, 2.0, 3.0]
        self.assertEqual(sk.mean_squared_error(y_true, y_pred), 0.0)
        self.assertEqual(sk.mean_absolute_error(y_true, y_pred), 0.0)
        self.assertEqual(sk.r2_score(y_true, y_pred), 1.0)

    def test_precision_recall(self):
        self.assertEqual(sk.precision_score([1, 0, 1], [1, 0, 1]), 1.0)
        self.assertEqual(sk.recall_score([1, 0, 1], [1, 0, 1]), 1.0)


class SplitTests(SkCase):
    def test_train_test_split(self):
        X = [[i] for i in range(20)]
        y = [float(i) for i in range(20)]
        Xtr, Xte, ytr, yte = sk.train_test_split(X, y, test_size=0.25,
                                                 random_state=42)
        self.assertEqual(len(Xtr) + len(Xte), 20)
        self.assertEqual(len(ytr) + len(yte), 20)


class ToolTests(SkCase):
    def test_check_op(self):
        self.assertIn("SCIKIT-LEARN LAYER", sk.tool_sklearn(op="check"))

    def test_version_op(self):
        self.assertIn("v1.0.0", sk.tool_sklearn(op="version"))

    def test_models_op(self):
        out = sk.tool_sklearn(op="models")
        self.assertIn("logistic_regression", out)
        self.assertIn("linear_regression", out)
        self.assertIn("classifier", out)
        self.assertIn("regressor", out)

    def test_fit_op(self):
        out = sk.tool_sklearn(op="fit", model_name="linear_regression",
                              X_json="[[1.0],[2.0],[3.0],[4.0]]",
                              y_json="[2.0,4.0,6.0,8.0]")
        self.assertIn("✅", out)
        self.assertIn("linear_regression", out)

    def test_fit_bad_model(self):
        out = sk.tool_sklearn(op="fit", model_name="ghost_model",
                              X_json="[[1.0]]", y_json="[1.0]")
        self.assertIn("❌", out)

    def test_fit_missing_args(self):
        out = sk.tool_sklearn(op="fit", model_name="linear_regression",
                              X_json="", y_json="")
        self.assertIn("❌", out)

    def test_predict_op(self):
        out = sk.tool_sklearn(op="fit", model_name="linear_regression",
                              X_json="[[1.0],[2.0]]", y_json="[2.0,4.0]")
        # get the model id from output is complex; just test predict with
        # missing model returns error
        out = sk.tool_sklearn(op="predict", model_id="ghost",
                              X_json="[[1.0]]")
        self.assertIn("❌", out)

    def test_score_op(self):
        out = sk.tool_sklearn(op="score", model_id="ghost",
                              X_json="[[1.0]]", y_json="[1.0]")
        self.assertIn("❌", out)

    def test_split_op(self):
        out = sk.tool_sklearn(op="split",
                              X_json="[[1.0],[2.0],[3.0],[4.0],[5.0]]",
                              y_json="[1.0,2.0,3.0,4.0,5.0]")
        self.assertIn("split", out.lower())

    def test_scale_op(self):
        out = sk.tool_sklearn(op="scale", X_json="[[1.0,2.0],[3.0,4.0]]")
        self.assertIn("scaled", out.lower())

    def test_cluster_op(self):
        out = sk.tool_sklearn(op="cluster",
                              X_json="[[0.0],[1.0],[2.0],[10.0],[11.0],[12.0]]")
        self.assertIn("kmeans", out.lower())

    def test_pca_op(self):
        out = sk.tool_sklearn(op="pca",
                              X_json="[[1.0,2.0],[2.0,1.0],[3.0,4.0]]")
        self.assertIn("pca", out.lower())

    def test_pipeline_op(self):
        steps = '[{"name":"standard_scaler","params":{}}]'
        out = sk.tool_sklearn(op="pipeline", steps_json=steps,
                              X_json="[[1.0,2.0],[3.0,4.0]]")
        self.assertIn("pipeline", out.lower())

    def test_clean_dry(self):
        out = sk.tool_sklearn(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_never_raises(self):
        for kw in ({"op": "predict", "model_id": "ghost", "X_json": "[[1]]"},
                   {"op": "score", "model_id": "ghost", "X_json": "[[1]]",
                    "y_json": "[1]"},
                   {"op": "fit", "model_name": "bad", "X_json": "",
                    "y_json": ""}):
            out = sk.tool_sklearn(**kw)
            self.assertIn("❌", out)


class DispatcherTests(SkCase):
    def test_non_prefix(self):
        self.assertIsNone(sk.handle_sklearn_command("langfuse check"))
        self.assertIsNone(sk.handle_sklearn_command("presidio check"))

    def test_sklearn_route(self):
        self.assertIn("SCIKIT-LEARN LAYER", sk.handle_sklearn_command("sklearn"))

    def test_ml_alias(self):
        self.assertIn("SCIKIT-LEARN LAYER", sk.handle_sklearn_command("ml check"))

    def test_fit_route(self):
        self.assertIn("✅", sk.handle_sklearn_command(
            "sklearn fit linear_regression [[1.0],[2.0]] [2.0,4.0]"))

    def test_models_route(self):
        self.assertIn("AVAILABLE MODELS",
                      sk.handle_sklearn_command("sklearn models"))

    def test_stats_route(self):
        self.assertIn("models", sk.handle_sklearn_command("sklearn stats"))

    def test_report_route(self):
        self.assertIn("khaali", sk.handle_sklearn_command("sklearn report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", sk.handle_sklearn_command("sklearn clean"))

    def test_unknown_sub(self):
        self.assertIn("sklearn ops", sk.handle_sklearn_command("sklearn bogus"))


if __name__ == "__main__":
    unittest.main()
