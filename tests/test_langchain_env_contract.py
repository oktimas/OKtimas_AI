"""Environment contract tests: LangChain/LangGraph stack + zstandard shim.

These exist because of a real, painful failure mode (2026-12-03/04):

    langgraph 1.2.19 -> langchain-core >= 1.4.7 -> langsmith >= 0.14.9
                     -> zstandard >= 0.23  -> needs MSVC C++ Build Tools
                     -> no cp315 wheel    -> import langgraph dies with
                        "Reviver.__init__() got an unexpected keyword
                        argument 'allowed_objects'"

The fix (tools/zstd_shim + pins in requirements.lock.txt) must stay
fixed.  These tests fail loudly when the stack drifts again, instead of
letting ~550 downstream tests fail with a cryptic TypeError.
"""
import importlib.metadata as metadata
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from packaging.requirements import Requirement
from packaging.version import Version


def _installed(name):
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


class ZstandardShimTests(unittest.TestCase):
    """The pure-Python zstandard shim must satisfy and actually work."""

    def test_shim_installed_and_new_enough(self):
        version = _installed("zstandard")
        self.assertIsNotNone(version, "zstandard distribution missing")
        self.assertGreaterEqual(
            Version(version),
            Version("0.23"),
            "langsmith requires zstandard>=0.23",
        )

    def test_roundtrip_module_level(self):
        import zstandard as zstd

        payload = (b"oktimas-zstd-shim " * 512) + bytes(range(256))
        packed = zstd.compress(payload)
        self.assertLess(len(packed), len(payload))
        self.assertEqual(zstd.decompress(packed), payload)

    def test_compressor_object_writes_complete_frame(self):
        import zstandard as zstd

        payload = b"frame-complete-check" * 100
        packed = zstd.ZstdCompressor(level=3).compress(payload)
        # A complete frame must be readable by the stdlib decoder, which is
        # exactly what a real zstandard stream guarantees.
        self.assertEqual(zstd.decompress(packed), payload)
        self.assertEqual(zstd.ZstdDecompressor().decompress(packed), payload)

    def test_stream_reader_probe_matches_pandas_usage(self):
        import zstandard as zstd

        # pandas/io/common.py does exactly this at import time; without it
        # every to_csv/read_csv call raises AttributeError.
        with zstd.ZstdDecompressor().stream_reader(b"") as reader:
            self.assertEqual(reader.read(), b"")

        payload = b"stream roundtrip" * 50
        packed = zstd.compress(payload)
        with zstd.ZstdDecompressor().stream_reader(packed) as reader:
            self.assertEqual(reader.read(), payload)

    def test_stream_writer_emits_readable_frame(self):
        import io

        import zstandard as zstd

        payload = b"writer payload" * 64
        sink = io.BytesIO()
        writer = zstd.ZstdCompressor(level=3).stream_writer(sink, closefd=False)
        writer.write(payload)
        writer.close()
        self.assertEqual(zstd.decompress(sink.getvalue()), payload)

    def test_open_roundtrip_and_pandas_zstd_csv(self):
        import os
        import tempfile

        import zstandard as zstd

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "sample.zst")
        with zstd.open(path, "wt") as handle:
            handle.write("a,b\n1,2\n")
        with zstd.open(path, "rt") as handle:
            self.assertEqual(handle.read(), "a,b\n1,2\n")

        try:
            import pandas as pd
        except ImportError:
            self.skipTest("pandas not installed")
        df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
        csv_path = os.path.join(tmp.name, "frame.csv.zst")
        df.to_csv(csv_path, index=False, compression="zstd")
        self.assertTrue(pd.read_csv(csv_path).equals(df))


class LangChainStackContractTests(unittest.TestCase):
    """Installed versions must satisfy the constraint chain that broke."""

    def test_langgraph_requirements_satisfied(self):
        langgraph_version = _installed("langgraph")
        if langgraph_version is None:
            self.skipTest("langgraph not installed")
        requirements = metadata.requires("langgraph") or []
        for raw in requirements:
            requirement = Requirement(raw)
            if requirement.marker is not None and not requirement.marker.evaluate():
                continue
            installed = _installed(requirement.name)
            if installed is None:
                self.fail(f"{requirement.name} required by langgraph is missing")
            self.assertIn(
                Version(installed),
                requirement.specifier,
                f"langgraph {langgraph_version} needs {requirement}, "
                f"installed {installed}",
            )

    def test_langgraph_sdk_imports(self):
        try:
            from langgraph.checkpoint.serde.jsonplus import LC_REVIVER  # noqa: F401
            from langgraph.graph import StateGraph  # noqa: F401
        except ImportError:
            self.skipTest("langgraph SDK not installed")
        except TypeError as exc:  # pragma: no cover - the exact regression
            self.fail(
                "langgraph/langchain-core drift is back (Reviver mismatch): "
                f"{exc}"
            )

    def test_reviver_accepts_allowed_objects(self):
        try:
            from langchain_core.load.load import Reviver
        except ImportError:
            self.skipTest("langchain-core not installed")
        try:
            Reviver(allowed_objects="core")
        except TypeError as exc:  # pragma: no cover - the exact regression
            self.fail(f"langchain-core Reviver too old for langgraph: {exc}")

    def test_langchain_agent_factory_importable(self):
        if _installed("langchain") is None:
            self.skipTest("langchain not installed")
        from langchain.agents import create_agent  # noqa: F401

    def test_langgraph_sdk_runs_a_real_graph(self):
        """Importability is not enough: the SDK must execute a graph."""
        try:
            from langgraph.graph import END, START, StateGraph
        except ImportError:
            self.skipTest("langgraph SDK not installed")

        def _inc(state):
            return {"n": state.get("n", 0) + 1}

        graph = StateGraph(dict)
        graph.add_node("inc", _inc)
        graph.add_edge(START, "inc")
        graph.add_edge("inc", END)
        self.assertEqual(graph.compile().invoke({"n": 41}), {"n": 42})

    def test_oktimas_lcel_conversation_chain_runs(self):
        """brain.benchmarks_engine's LCEL path must still run on core 1.9."""
        try:
            from brain.benchmarks_engine import _c_chain, _t_langchain_chain
        except ImportError:
            self.skipTest("benchmarks engine unavailable")
        result = _t_langchain_chain()
        if result is None:
            self.skipTest("conversation chain builder unavailable")
        self.assertTrue(_c_chain(result), f"unexpected chain result: {result!r}")


class IntegrationAvailabilityTests(unittest.TestCase):
    """The OKTIMAS bridge must report the now-working stack as available."""

    def test_langgraph_bridge_available(self):
        from brain import langgraph_integration as bridge

        self.assertTrue(
            bridge.is_langgraph_available(),
            "brain.langgraph_integration lost the SDK even though it is installed",
        )


if __name__ == "__main__":
    unittest.main()
