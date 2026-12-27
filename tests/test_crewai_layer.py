"""CrewAI native layer tests — MIT port (repo #18).

Covers the CrewAI contract end-to-end: Agent/Task/Crew, sequential + hierarchical
process, delegation, guardrails with retries, tools, memory (short/long/entity),
knowledge retrieval, Flows with routers and persisted state, output converters,
callbacks, async tasks, persistence, hash-chained audit, registry tool + router.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP = tempfile.mkdtemp(prefix="oktimas_crewai_")
os.environ["OKTIMAS_CREWAI_STATE"] = str(Path(_TMP) / "state.json")
os.environ["OKTIMAS_CREWAI_AUDIT"] = str(Path(_TMP) / "audit.jsonl")
os.environ["OKTIMAS_CREWAI_MEMORY"] = str(Path(_TMP) / "mem")

from brain import crewai_layer as C


def llm_ok(prompt, agent=None, task=None):
    return "answer: " + str(prompt).splitlines()[-1][:40]


class Base(unittest.TestCase):
    def setUp(self):
        C.reset()
        C.SHORT_TERM.clear()
        C.memory_reset()
        C._LIVE_LLMS.clear()

    def agent(self, role="Writer", **kw):
        kw.setdefault("memory", False)
        return C.Agent(role=role, **kw)


# ---------------------------------------------------------------------------
# module / info
# ---------------------------------------------------------------------------

class TestModuleInfo(Base):
    def test_version(self):
        self.assertTrue(C.VERSION)

    def test_license_mit(self):
        self.assertEqual(C.LICENSE, "MIT")

    def test_source_upstream(self):
        self.assertIn("crewAIInc/crewAI", C.SOURCE)

    def test_get_info(self):
        info = C.crewai_get_info()
        self.assertEqual(info["name"], "CrewAI")
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["module"], "brain.crewai_layer")

    def test_features_include_flows(self):
        self.assertIn("flows", C.crewai_get_info()["features"])

    def test_check_view_header(self):
        self.assertIn("CREWAI LAYER", C.check_view())

    def test_stats_keys(self):
        g = C.stats()
        for key in ("agents", "crews", "flows", "tools", "memory", "state"):
            self.assertIn(key, g)

    def test_reset_ok(self):
        self.assertEqual(C.reset(), "reset ok")


# ---------------------------------------------------------------------------
# memory
# ---------------------------------------------------------------------------

class TestVectorMemory(Base):
    def test_add_and_len(self):
        m = C.VectorMemory()
        m.add("alpha beta gamma")
        self.assertEqual(len(m), 1)

    def test_empty_add_ignored(self):
        m = C.VectorMemory()
        m.add("   ")
        self.assertEqual(len(m), 0)

    def test_search_ranks_overlap(self):
        m = C.VectorMemory()
        m.add("kubernetes cluster rollout")
        m.add("banana bread recipe")
        hits = m.search("cluster rollout", k=1)
        self.assertTrue(hits)
        self.assertIn("kubernetes", hits[0].text)

    def test_search_score_positive(self):
        m = C.VectorMemory()
        m.add("vector store cosine")
        self.assertGreater(m.search("cosine")[0].score, 0)

    def test_search_no_match_empty(self):
        m = C.VectorMemory()
        m.add("zzz qqq")
        self.assertEqual(m.search("mars rover"), [])

    def test_clear(self):
        m = C.VectorMemory()
        m.add("one")
        self.assertEqual(m.clear(), 1)
        self.assertEqual(len(m), 0)

    def test_max_items_trims(self):
        m = C.VectorMemory(max_items=2)
        for i in range(4):
            m.add("item %d" % i)
        self.assertEqual(len(m), 2)
        self.assertIn("item 3", m.all()[-1].text)

    def test_all_limit(self):
        m = C.VectorMemory()
        for i in range(5):
            m.add("row %d" % i)
        self.assertEqual(len(m.all(2)), 2)

    def test_short_term_no_path(self):
        self.assertIsNone(C.SHORT_TERM.path)

    def test_long_term_kind(self):
        self.assertEqual(C.LongTermMemory().kind, "long_term")

    def test_long_term_persists(self):
        path = Path(_TMP) / "lt.json"
        a = C.LongTermMemory(path=path)
        a.add("persisted fact about audits")
        b = C.LongTermMemory(path=path)
        self.assertEqual(len(b), 1)
        self.assertIn("audits", b.search("audits")[0].text)


class TestEntityMemory(Base):
    def test_extract_names(self):
        names = C.EntityMemory.extract("Hassan built OOTIMAS with Python.")
        self.assertIn("Hassan", names)

    def test_add_returns_names(self):
        em = C.EntityMemory(path=Path(_TMP) / "ent.json")
        self.assertTrue(em.add("Bilal owns the deploy pipeline."))

    def test_search_by_entity(self):
        em = C.EntityMemory(path=Path(_TMP) / "ent2.json")
        em.add("Karachi office runs the audit.")
        hits = em.search("Karachi status", k=1)
        self.assertTrue(hits)
        self.assertIn("Karachi", hits[0].text)

    def test_clear(self):
        em = C.EntityMemory(path=Path(_TMP) / "ent3.json")
        em.add("Zain uses vector search.")
        self.assertGreaterEqual(em.clear(), 1)
        self.assertEqual(len(em), 0)

    def test_invalid_path_safe(self):
        em = C.EntityMemory(path=Path(_TMP) / "nope" / "deep" / "ent.json")
        em.add("Safe Folder fact")
        self.assertGreaterEqual(len(em), 0)

    def test_memory_stats_keys(self):
        m = C.memory_stats()
        for key in ("short_term", "long_term", "entities", "dir"):
            self.assertIn(key, m)

    def test_memory_reset_keys(self):
        self.assertEqual(set(C.memory_reset()),
                         {"short_term", "long_term", "entities"})


# ---------------------------------------------------------------------------
# tools
# ---------------------------------------------------------------------------

class TestTools(Base):
    def test_basetool_run(self):
        t = C.BaseTool(name="double", func=lambda x: int(x) * 2, args=["x"])
        self.assertEqual(t.run(4), "8")

    def test_basetool_error_is_text(self):
        def boom(x):
            raise ValueError("bad")
        t = C.BaseTool(name="boom", func=boom, args=["x"])
        out = t.run(1)
        self.assertTrue(out.startswith("❌"))
        self.assertIn("ValueError", out)

    def test_basetool_default_no_impl(self):
        self.assertTrue(C.BaseTool(name="noop").run().startswith("❌"))

    def test_tool_decorator_name(self):
        @C.tool("shout", "uppercase text")
        def _f(text):
            return text.upper()
        self.assertEqual(_f.name, "shout")
        self.assertEqual(_f.run("hi"), "HI")

    def test_tool_decorator_doc_fallback(self):
        @C.tool()
        def helps(text):
            """Helps the crew."""
            return text
        self.assertEqual(helps.name, "helps")
        self.assertIn("Helps", helps.description)

    def test_tool_to_dict(self):
        d = C.CalculatorTool().to_dict()
        self.assertEqual(d["name"], "calculator")
        self.assertEqual(d["args"], ["expression"])

    def test_calculator_basic(self):
        self.assertEqual(C.CalculatorTool().run("2 + 3 * 4"), "14")

    def test_calculator_float(self):
        self.assertEqual(C.CalculatorTool().run("7 / 2"), "3.5")

    def test_calculator_rejects_names(self):
        out = C.CalculatorTool().run("__import__('os')")
        self.assertTrue(out.startswith("❌"))

    def test_calculator_rejects_power_abuse(self):
        out = C.CalculatorTool().run("9 ** 9 ** 9")
        self.assertTrue(out.startswith("❌") or len(out) < 40)

    def test_file_read_inside_project(self):
        out = C.FileReadTool().run("brain/crewai_layer.py", 200)
        self.assertIn("CrewAI Layer", out)

    def test_file_read_outside_blocked(self):
        out = C.FileReadTool().run("C:/Windows/win.ini")
        self.assertIn("❌", out)

    def test_file_read_missing(self):
        self.assertIn("❌", C.FileReadTool().run("brain/nope_missing.txt"))

    def test_directory_list_project(self):
        # brain/ 8k+ entries tak barh gaya hai; BaseTool.run() output 20k chars
        # par cap karta hai, is liye alphabetical aakhri files kabhi nahi aatin.
        # Test sirf ye verify karta hai ke in-project listing chalti hai aur
        # bounded rehti hai (2026-12-09).
        out = C.DirectoryListTool().run("brain")
        self.assertIn("__init__.py", out)
        self.assertLessEqual(len(out), 20001)

    def test_directory_list_outside_blocked(self):
        self.assertIn("❌", C.DirectoryListTool().run("C:/Windows"))

    def test_json_extract_nested(self):
        out = C.JsonExtractTool().run('{"a": {"b": [1, 2]}}', "a.b.1")
        self.assertEqual(out, "2")

    def test_json_extract_missing_key(self):
        self.assertIn("❌", C.JsonExtractTool().run("{}", "x"))

    def test_json_extract_invalid(self):
        self.assertIn("❌", C.JsonExtractTool().run("{bad", "x"))

    def test_json_extract_index_range(self):
        self.assertIn("❌", C.JsonExtractTool().run("[1]", "5"))

    def test_get_tool_by_name(self):
        self.assertEqual(C.get_tool("calculator").name, "calculator")

    def test_get_tool_unknown(self):
        self.assertIsNone(C.get_tool("nope"))

    def test_list_tools_count(self):
        self.assertGreaterEqual(len(C.list_tools()), 4)


# ---------------------------------------------------------------------------
# knowledge
# ---------------------------------------------------------------------------

class TestKnowledge(Base):
    def test_text_source_search(self):
        ks = C.TextKnowledgeSource("Alpha doc about audits.\n\nBeta doc about vectors.")
        self.assertIn("audits", ks.search("audits")[0])

    def test_text_source_len(self):
        ks = C.TextKnowledgeSource("one\n\ntwo\n\nthree")
        self.assertEqual(len(ks), 3)

    def test_add_text_more(self):
        ks = C.TextKnowledgeSource("seed")
        self.assertEqual(ks.add_text("extra fact"), 1)
        self.assertEqual(len(ks), 2)

    def test_empty_source(self):
        self.assertEqual(len(C.TextKnowledgeSource("")), 0)

    def test_file_source_missing(self):
        ks = C.TextFileKnowledgeSource(str(Path(_TMP) / "nope.txt"))
        self.assertTrue(ks.path_error)

    def test_file_source_reads(self):
        p = Path(_TMP) / "kb.txt"
        p.write_text("Knowledge about maritime routing.", encoding="utf-8")
        ks = C.TextFileKnowledgeSource(str(p))
        self.assertIn("maritime", ks.search("maritime")[0])


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

class TestAgent(Base):
    def test_defaults(self):
        a = C.Agent(role="Analyst")
        self.assertEqual(a.role, "Analyst")
        self.assertTrue(a.goal)
        self.assertTrue(a.backstory)
        self.assertEqual(a.id, "analyst")

    def test_name_falls_back_to_role(self):
        self.assertEqual(C.Agent(role="Editor").name, "Editor")

    def test_max_iter_clamped(self):
        self.assertEqual(C.Agent(role="X", max_iter=10_000).max_iter, 500)

    def test_tool_map_from_names(self):
        a = self.agent(tools=["calculator", "json_extract"])
        self.assertEqual(sorted(a.tool_map()), ["calculator", "json_extract"])

    def test_tool_map_skips_unknown(self):
        self.assertEqual(self.agent(tools=["nope"]).tool_map(), {})

    def test_add_tool_accepts_name(self):
        a = self.agent()
        self.assertTrue(a.add_tool("calculator"))
        self.assertIn("calculator", a.tool_map())

    def test_add_tool_rejects_garbage(self):
        self.assertFalse(self.agent().add_tool(42))

    def test_run_tool_missing(self):
        self.assertIn("❌", self.agent().run_tool("calculator", ["2+2"]))

    def test_run_tool_works(self):
        a = self.agent(tools=["calculator"])
        self.assertEqual(a.run_tool("calculator", ["2+2"]), "4")

    def test_run_tool_sets_last_result(self):
        a = self.agent(tools=["calculator"])
        a.run_tool("calculator", ["3*3"])
        self.assertEqual(a.last_tool_result, "9")

    def test_remember_and_recall(self):
        a = C.Agent(role="Memo", memory=True)
        a.remember("Karachi port handles the audit trail.")
        self.assertTrue(a.recall("Karachi audit"))

    def test_remember_disabled(self):
        a = self.agent(memory=False)
        a.remember("should not persist")
        self.assertEqual(len(C.SHORT_TERM), 0)

    def test_knowledge_context(self):
        ks = C.TextKnowledgeSource("Maritime routing needs verified waypoints.")
        a = self.agent(knowledge=[ks])
        self.assertTrue(a.knowledge_context("maritime waypoints"))

    def test_build_prompt_has_goal(self):
        a = self.agent(goal="Ship verified briefs")
        p = a.build_prompt(C.Task(description="write"), "write")
        self.assertIn("Ship verified briefs", p)

    def test_build_prompt_has_expected(self):
        t = C.Task(description="write", expected_output="3 bullets")
        self.assertIn("3 bullets", self.agent().build_prompt(t, "write"))

    def test_build_prompt_includes_context(self):
        p = self.agent().build_prompt(C.Task(description="x"), "x", context="PRIOR")
        self.assertIn("PRIOR", p)

    def test_build_prompt_includes_feedback(self):
        p = self.agent().build_prompt(C.Task(description="x"), "x", feedback="FIXME")
        self.assertIn("FIXME", p)

    def test_build_prompt_lists_tools(self):
        p = self.agent(tools=["calculator"]).build_prompt(C.Task(description="x"), "x")
        self.assertIn("calculator", p)

    def test_build_prompt_delegation_block(self):
        a = self.agent(allow_delegation=True)
        a.coworkers = [C.Agent(role="Editor")]
        p = a.build_prompt(C.Task(description="x"), "x")
        self.assertIn(C.DELEGATE_PREFIX, p)

    def test_build_prompt_system_template(self):
        a = self.agent(system_template="SYS {role}")
        self.assertTrue(a.build_prompt(C.Task(description="x"), "x").startswith("SYS"))

    def test_house_reply_deterministic(self):
        a = self.agent(memory=False)
        t = C.Task(description="do the thing", expected_output="a report")
        first = a.execute_task(t)
        second = a.execute_task(t)
        self.assertEqual(first, second)

    def test_house_reply_marks_engine(self):
        out = self.agent().execute_task(C.Task(description="x"))
        self.assertIn("house", out)

    def test_llm_used_when_injected(self):
        a = self.agent(llm=lambda prompt, agent=None, task=None: "MODEL-OUT")
        self.assertIn("MODEL-OUT", a.execute_task(C.Task(description="x")))

    def test_llm_one_arg_signature(self):
        a = self.agent(llm=lambda prompt: "ONE-ARG")
        self.assertIn("ONE-ARG", a.execute_task(C.Task(description="x")))

    def test_llm_empty_falls_back(self):
        a = self.agent(llm=lambda prompt, agent=None, task=None: "   ")
        self.assertIn("house", a.execute_task(C.Task(description="x")))

    def test_tool_directive_executed(self):
        a = self.agent(tools=["calculator"],
                       llm=lambda prompt, agent=None, task=None: "calc: TOOL: calculator | 6*7")
        out = a.execute_task(C.Task(description="x"))
        self.assertIn("42", out)

    def test_interpolation_in_task(self):
        a = self.agent(llm=lambda prompt, agent=None, task=None: prompt)
        t = C.Task(description="brief for {project}", inputs={"project": "OKTIMAS"})
        self.assertIn("OKTIMAS", a.execute_task(t))

    def test_step_callback_called(self):
        seen = []
        a = self.agent(step_callback=lambda agent, raw: seen.append(raw))
        a.execute_task(C.Task(description="x"))
        self.assertEqual(len(seen), 1)

    def test_step_callback_error_swallowed(self):
        def boom(agent, raw):
            raise RuntimeError("x")
        a = self.agent(step_callback=boom)
        self.assertTrue(a.execute_task(C.Task(description="x")))

    def test_to_dict_roundtrip(self):
        a = C.Agent(role="QA", goal="verify", tools=["calculator"],
                    allow_delegation=True, name="qa")
        back = C.Agent.from_dict(a.to_dict())
        self.assertEqual(back.role, "QA")
        self.assertEqual(back.goal, "verify")
        self.assertEqual(back.tools, ["calculator"])
        self.assertTrue(back.allow_delegation)

    def test_to_dict_has_llm_flag(self):
        self.assertTrue(C.Agent(role="X", llm=llm_ok).to_dict()["has_llm"])

    def test_repr(self):
        self.assertIn("Agent", repr(C.Agent(role="X")))


# ---------------------------------------------------------------------------
# Task / TaskOutput / CrewOutput
# ---------------------------------------------------------------------------

class TestTask(Base):
    def test_id_stable(self):
        a = C.Task(description="same", expected_output="x")
        b = C.Task(description="same", expected_output="x")
        self.assertEqual(a.id, b.id)

    def test_context_normalized(self):
        self.assertEqual(C.Task(description="x", context="task-1").context, ["task-1"])

    def test_retries_clamped(self):
        self.assertEqual(C.Task(description="x", guardrail_max_retries=99)
                         .guardrail_max_retries, 10)

    def test_agent_role_property(self):
        t = C.Task(description="x", agent=C.Agent(role="Writer"))
        self.assertEqual(t.agent_role, "Writer")

    def test_to_dict_keys(self):
        d = C.Task(description="x", expected_output="y").to_dict()
        for key in ("id", "description", "expected_output", "status", "attempts"):
            self.assertIn(key, d)

    def test_task_output_roundtrip(self):
        o = C.TaskOutput(description="d", raw="r", agent="a", attempts=2)
        back = C.TaskOutput.from_dict(o.to_dict())
        self.assertEqual(back.raw, "r")
        self.assertEqual(back.attempts, 2)

    def test_crew_output_str(self):
        self.assertEqual(str(C.CrewOutput(raw="final")), "final")

    def test_crew_output_json_from_last_task(self):
        out = C.CrewOutput(raw="x", tasks_output=[
            C.TaskOutput(description="d", raw="x", json_dict={"a": 1})])
        self.assertEqual(out.json_dict, {"a": 1})

    def test_crew_output_json_fallback(self):
        self.assertEqual(C.CrewOutput(raw="x").json_dict, {"raw": "x"})

    def test_crew_output_no_pydantic(self):
        self.assertIsNone(C.CrewOutput().pydantic)


# ---------------------------------------------------------------------------
# Crew — sequential
# ---------------------------------------------------------------------------

class TestCrewSequential(Base):
    def crew(self, n_tasks=2, **kw):
        a = self.agent("Researcher")
        b = self.agent("Writer")
        tasks = [C.Task(description="task %d" % i, agent=[a, b][i % 2])
                 for i in range(n_tasks)]
        return C.Crew(agents=[a, b], tasks=tasks, **kw)

    def test_kickoff_returns_output(self):
        out = self.crew().kickoff()
        self.assertIsInstance(out, C.CrewOutput)
        self.assertTrue(out.raw)

    def test_tasks_output_count(self):
        self.assertEqual(len(self.crew(3).kickoff().tasks_output), 3)

    def test_task_status_done(self):
        crew = self.crew()
        crew.kickoff()
        self.assertTrue(all(t.status == "done" for t in crew.tasks))

    def test_raises_without_agents(self):
        with self.assertRaises(C.CrewError):
            C.Crew(tasks=[C.Task(description="x")]).kickoff()

    def test_raises_without_tasks(self):
        with self.assertRaises(C.CrewError):
            C.Crew(agents=[self.agent()]).kickoff()

    def test_process_fallback(self):
        self.assertEqual(self.crew(process="nonsense").process, "sequential")

    def test_auto_assigns_agents(self):
        a, b = self.agent("A"), self.agent("B")
        tasks = [C.Task(description="1"), C.Task(description="2")]
        crew = C.Crew(agents=[a, b], tasks=tasks)
        crew.kickoff()
        self.assertEqual({t.agent.role for t in tasks}, {"A", "B"})

    def test_inputs_recorded(self):
        crew = self.crew(1)
        crew.kickoff({"project": "OKTIMAS"})
        self.assertEqual(crew.tasks[0].inputs["project"], "OKTIMAS")

    def test_context_flows_to_later_task(self):
        a = self.agent("A")
        t1 = C.Task(description="first", agent=a)
        t2 = C.Task(description="second", agent=a, context=[t1])
        C.Crew(agents=[a], tasks=[t1, t2]).kickoff()
        self.assertIn("used context", t2.result.raw)

    def test_usage_metrics(self):
        crew = self.crew()
        crew.kickoff()
        u = crew.usage_metrics()
        self.assertEqual(u["tasks"], 2)
        self.assertEqual(u["successful_tasks"], 2)
        self.assertGreater(u["total_tokens"], 0)

    def test_kickoff_for_each(self):
        outs = self.crew(1).kickoff_for_each([{"a": 1}, {"a": 2}])
        self.assertEqual(len(outs), 2)

    def test_callbacks_before_after(self):
        seen = []
        crew = self.crew(
            1, before_kickoff_callbacks=[lambda d: seen.append("before") or d],
            after_kickoff_callbacks=[lambda o: seen.append("after") or o])
        crew.kickoff()
        self.assertEqual(seen, ["before", "after"])

    def test_callback_error_swallowed(self):
        def boom(_):
            raise RuntimeError("x")
        out = self.crew(1, before_kickoff_callbacks=[boom],
                        after_kickoff_callbacks=[boom]).kickoff()
        self.assertTrue(out.raw)

    def test_task_callback(self):
        seen = []
        self.crew(1, task_callback=lambda row: seen.append(row.agent)).kickoff()
        self.assertEqual(len(seen), 1)

    def test_add_agent_and_task(self):
        crew = C.Crew()
        self.assertTrue(crew.add_agent(self.agent()))
        self.assertTrue(crew.add_task(C.Task(description="x")))
        self.assertFalse(crew.add_agent("nope"))

    def test_memory_flag_adds_context(self):
        a = self.agent("A", memory=False)
        t1 = C.Task(description="first", agent=a)
        t2 = C.Task(description="second", agent=a)
        C.Crew(agents=[a], tasks=[t1, t2], memory=True).kickoff()
        self.assertIn("used context", t2.result.raw)

    def test_async_tasks_parallel(self):
        a, b = self.agent("A"), self.agent("B")
        tasks = [C.Task(description="p1", agent=a, async_execution=True),
                 C.Task(description="p2", agent=b, async_execution=True)]
        out = C.Crew(agents=[a, b], tasks=tasks).kickoff()
        self.assertEqual(len(out.tasks_output), 2)

    def test_output_file_written(self):
        target = Path(_TMP) / "out" / "task.txt"
        a = self.agent("A")
        C.Crew(agents=[a], tasks=[C.Task(description="x", agent=a,
                                         output_file=str(target))]).kickoff()
        self.assertTrue(target.is_file())
        self.assertTrue(target.read_text(encoding="utf-8"))

    def test_output_json_dict_spec(self):
        a = self.agent("A", llm=lambda p, agent=None, task=None: '{"score": 5}')
        t = C.Task(description="x", agent=a, output_json={"score": None})
        out = C.Crew(agents=[a], tasks=[t]).kickoff()
        self.assertEqual(out.tasks_output[0].json_dict, {"score": 5})

    def test_output_json_type_spec(self):
        class Row:
            score: int
        a = self.agent("A", llm=lambda p, agent=None, task=None: '{"score": 7}')
        t = C.Task(description="x", agent=a, output_json=Row)
        out = C.Crew(agents=[a], tasks=[t]).kickoff()
        self.assertEqual(out.tasks_output[0].json_dict["score"], 7)

    def test_output_json_non_json_raw(self):
        a = self.agent("A")
        t = C.Task(description="x", agent=a, output_json={"result": None})
        out = C.Crew(agents=[a], tasks=[t]).kickoff()
        self.assertIn("result", out.tasks_output[0].json_dict)

    def test_to_dict_serializable(self):
        crew = self.crew()
        crew.kickoff()
        json.dumps(crew.to_dict(), ensure_ascii=False)

    def test_repr(self):
        self.assertIn("Crew", repr(self.crew()))


# ---------------------------------------------------------------------------
# guardrails
# ---------------------------------------------------------------------------

class TestGuardrails(Base):
    def run_task(self, guardrail, **kw):
        a = self.agent("A")
        task = C.Task(description="x", agent=a, guardrail=guardrail, **kw)
        return C.Crew(agents=[a], tasks=[task]).kickoff().tasks_output[0]

    def test_passing_guardrail(self):
        out = self.run_task(lambda probe: (True, ""))
        self.assertEqual(out.guardrail_failures, 0)

    def test_bool_guardrail(self):
        self.assertEqual(self.run_task(lambda probe: True).guardrail_failures, 0)

    def test_string_guardrail_empty_passes(self):
        self.assertEqual(self.run_task(lambda probe: "  ").guardrail_failures, 0)

    def test_string_guardrail_feedback_fails(self):
        out = self.run_task(lambda probe: "needs citations", guardrail_max_retries=0)
        self.assertEqual(out.guardrail_failures, 1)

    def test_tuple_guardrail_retries(self):
        calls = {"n": 0}

        def guard(probe):
            calls["n"] += 1
            return (False, "again")

        out = self.run_task(guard, guardrail_max_retries=2)
        self.assertEqual(out.guardrail_failures, 3)
        self.assertEqual(calls["n"], 3)

    def test_guardrail_exception_counts_failure(self):
        def boom(probe):
            raise ValueError("bad")
        self.assertEqual(self.run_task(boom, guardrail_max_retries=0)
                         .guardrail_failures, 1)

    def test_guardrail_receives_task_output(self):
        seen = {}

        def guard(probe):
            seen["type"] = type(probe).__name__
            return True

        self.run_task(guard)
        self.assertEqual(seen["type"], "TaskOutput")

    def test_guardrail_none_result_passes(self):
        self.assertEqual(self.run_task(lambda probe: None).guardrail_failures, 0)

    def test_normalize_tuple_empty(self):
        self.assertEqual(C._normalize_guardrail(()), (True, ""))

    def test_normalize_non_bool(self):
        self.assertEqual(C._normalize_guardrail(1), (True, ""))

    def test_feedback_reaches_retry_prompt(self):
        prompts = []

        def llm(prompt, agent=None, task=None):
            prompts.append(prompt)
            return "draft"

        a = self.agent("A", llm=llm)
        task = C.Task(description="x", agent=a,
                      guardrail=lambda probe: (False, "ADD-CITATIONS"),
                      guardrail_max_retries=1)
        C.Crew(agents=[a], tasks=[task]).kickoff()
        self.assertIn("ADD-CITATIONS", prompts[-1])


# ---------------------------------------------------------------------------
# delegation
# ---------------------------------------------------------------------------

class TestDelegation(Base):
    def test_delegation_allowed(self):
        lead = self.agent("Lead", allow_delegation=True,
                          llm=lambda p, agent=None, task=None: "DELEGATE: Editor :: polish it")
        editor = self.agent("Editor")
        crew = C.Crew(agents=[lead, editor],
                      tasks=[C.Task(description="write", agent=lead)])
        out = crew.kickoff()
        self.assertIn("delegated to", out.raw)
        self.assertEqual(len(crew.delegations), 1)

    def test_delegation_denied(self):
        lead = self.agent("Lead", allow_delegation=False,
                          llm=lambda p, agent=None, task=None: "DELEGATE: Editor :: polish")
        editor = self.agent("Editor")
        out = C.Crew(agents=[lead, editor],
                     tasks=[C.Task(description="x", agent=lead)]).kickoff()
        self.assertIn("delegation ignored", out.raw)

    def test_delegation_unknown_coworker(self):
        lead = self.agent("Lead", allow_delegation=True,
                          llm=lambda p, agent=None, task=None: "DELEGATE: Ghost :: x")
        out = C.Crew(agents=[lead], tasks=[C.Task(description="x")]).kickoff()
        self.assertIn("delegation failed", out.raw)

    def test_delegation_empty_subtask(self):
        lead = self.agent("Lead", allow_delegation=True,
                          llm=lambda p, agent=None, task=None: "DELEGATE: Editor ::  ")
        editor = self.agent("Editor")
        out = C.Crew(agents=[lead, editor],
                     tasks=[C.Task(description="x")]).kickoff()
        self.assertIn("delegation failed", out.raw)

    def test_no_delegate_prefix_untouched(self):
        lead = self.agent("Lead", allow_delegation=True,
                          llm=lambda p, agent=None, task=None: "normal answer")
        out = C.Crew(agents=[lead], tasks=[C.Task(description="x")]).kickoff()
        self.assertIn("normal answer", out.raw)


# ---------------------------------------------------------------------------
# hierarchical
# ---------------------------------------------------------------------------

def manager_llm(prompt, agent=None, task=None):
    if "Assign each task" in prompt:
        return "1 -> analyst\n2 -> editor"
    return "verdict: done"


class TestCrewHierarchical(Base):
    def crew(self, **kw):
        a = self.agent("Analyst")
        b = self.agent("Editor")
        tasks = [C.Task(description="analyse", agent=a),
                 C.Task(description="edit", agent=b)]
        return C.Crew(agents=[a, b], tasks=tasks, process="hierarchical", **kw)

    def test_process_kept(self):
        self.assertEqual(self.crew().kickoff().process, "hierarchical")

    def test_manager_summary_present(self):
        self.assertIn("verdict", self.crew(manager_llm=manager_llm).kickoff()
                      .manager_summary)

    def test_manager_plan_routes_tasks(self):
        crew = self.crew(manager_llm=manager_llm)
        crew.kickoff()
        self.assertEqual(crew.tasks[0].agent.role, "Analyst")
        self.assertEqual(crew.tasks[1].agent.role, "Editor")

    def test_manager_plan_unparsable_falls_back(self):
        crew = self.crew(manager_llm=lambda p, agent=None, task=None: "no plan here")
        crew.kickoff()
        self.assertEqual({t.agent.role for t in crew.tasks}, {"Analyst", "Editor"})

    def test_delegations_recorded(self):
        crew = self.crew(manager_llm=manager_llm)
        crew.kickoff()
        self.assertEqual(len(crew.delegations), 2)

    def test_custom_manager_agent(self):
        mgr = C.Agent(role="Boss", llm=manager_llm)
        out = self.crew(manager_agent=mgr).kickoff()
        self.assertEqual(out.process, "hierarchical")

    def test_usage_delegations_counted(self):
        crew = self.crew(manager_llm=manager_llm)
        crew.kickoff()
        self.assertEqual(crew.usage_metrics()["delegations"], 2)

    def test_hierarchical_without_llm(self):
        out = self.crew().kickoff()
        self.assertEqual(len(out.tasks_output), 2)


# ---------------------------------------------------------------------------
# Flow
# ---------------------------------------------------------------------------

class SimpleFlow(C.Flow):
    def __init__(self, **kw):
        super().__init__("simple_flow", **kw)

    @C.start
    def begin(self):
        self.state.step = 1
        return "begin"

    @C.listen("begin")
    def middle(self):
        self.state.step = 2
        return "middle"

    @C.router
    @C.trigger_condition("middle")
    def choose(self):
        return "finish" if self.state.step == 2 else "other"

    def finish(self):
        self.state.done = True
        return "finish"

    def other(self):
        return "other"


class NoStartFlow(C.Flow):
    def __init__(self):
        super().__init__("no_start")


class PersistFlow(C.Flow):
    def __init__(self, path, **kw):
        super().__init__("persist_flow", path=path, **kw)

    @C.start
    @C.persist
    def seed(self):
        self.state.hits = int(self.state.get("hits") or 0) + 1
        return self.state.hits


class TestFlowState(Base):
    def test_attribute_set_get(self):
        s = C.FlowState()
        s.alpha = 3
        self.assertEqual(s["alpha"], 3)
        self.assertEqual(s.alpha, 3)

    def test_missing_attribute_raises(self):
        with self.assertRaises(AttributeError):
            C.FlowState().nope

    def test_to_dict(self):
        self.assertEqual(C.FlowState({"a": 1}).to_dict(), {"a": 1})

    def test_from_dict(self):
        self.assertEqual(C.FlowState.from_dict({"b": 2}).b, 2)

    def test_save_and_load(self):
        p = Path(_TMP) / "flow_state.json"
        s = C.FlowState({"x": 5})
        self.assertTrue(s.save(p))
        self.assertEqual(C.FlowState.load(p).x, 5)

    def test_load_missing_empty(self):
        self.assertEqual(len(C.FlowState.load(Path(_TMP) / "nope.json")), 0)


class TestFlow(Base):
    def test_kickoff_runs_chain(self):
        f = SimpleFlow()
        self.assertEqual(f.kickoff(), "finish")
        self.assertEqual(f.executed, ["begin", "middle", "choose", "finish"])

    def test_state_updated(self):
        f = SimpleFlow()
        f.kickoff()
        self.assertTrue(f.state.done)

    def test_inputs_enter_state(self):
        f = SimpleFlow()
        f.kickoff({"topic": "X"})
        self.assertEqual(f.state.topic, "X")

    def test_no_start_raises(self):
        with self.assertRaises(C.FlowError):
            NoStartFlow().kickoff()

    def test_plot_nodes(self):
        p = SimpleFlow().plot()
        self.assertEqual(len(p["nodes"]), 3)
        self.assertTrue(any(e["from"] == "middle" for e in p["edges"]))

    def test_history_ok(self):
        f = SimpleFlow()
        f.kickoff()
        self.assertTrue(all(row["ok"] for row in f.history))

    def test_persist_decorator_writes(self):
        path = Path(_TMP) / "persist_flow.json"
        PersistFlow(path).kickoff()
        self.assertTrue(path.is_file())

    def test_persistence_resumes_state(self):
        path = Path(_TMP) / "persist_flow2.json"
        PersistFlow(path, persistence=True).kickoff()
        second = PersistFlow(path, persistence=True)
        second.kickoff()
        self.assertEqual(second.state.hits, 2)

    def test_research_flow_route(self):
        f = C.ResearchFlow()
        self.assertEqual(str(f.kickoff({"topic": "Audit"})),
                         "Audit -> 3 facts verified")

    def test_research_flow_default_topic(self):
        f = C.ResearchFlow()
        self.assertIn("OKTIMAS", str(f.kickoff()))

    def test_listen_and_triggers(self):
        for kind in ("start", "listen", "router"):
            self.assertTrue(hasattr(C, kind))

    def test_persist_marks_function(self):
        def fn():
            return 1
        self.assertTrue(C.persist(fn)._flow_persist)

    def test_trigger_condition_marks(self):
        def fn(state):
            return True
        self.assertEqual(C.trigger_condition("a", "b")(fn)._flow_triggers, ("a", "b"))

    def test_or_triggers(self):
        class OrFlow(C.Flow):
            def __init__(self):
                super().__init__("or_flow")

            @C.start
            def a(self):
                return "a"

            @C.listen(or_=["a"])
            def b(self):
                return "b"

        f = OrFlow()
        self.assertEqual(f.kickoff(), "b")

    def test_and_triggers_block_until_all(self):
        class AndFlow(C.Flow):
            def __init__(self):
                super().__init__("and_flow")

            @C.start
            def one(self):
                return 1

            @C.start
            def two(self):
                return 2

            @C.listen(and_=["one", "two"])
            def both(self):
                return 3

        self.assertEqual(AndFlow().kickoff(), 3)

    def test_router_unknown_target_noop(self):
        class BadRouter(C.Flow):
            def __init__(self):
                super().__init__("bad_router")

            @C.start
            def a(self):
                return "a"

            @C.router
            @C.trigger_condition("a")
            def r(self):
                return "missing_method"

        f = BadRouter()
        self.assertEqual(f.kickoff(), "missing_method")
        self.assertEqual(f.executed, ["a", "r"])

    def test_repr(self):
        self.assertIn("Flow", repr(SimpleFlow()))


# ---------------------------------------------------------------------------
# registry
# ---------------------------------------------------------------------------

class TestRegistry(Base):
    def test_create_and_list(self):
        C.create_agent("Researcher", role="Researcher")
        ids = [row["id"] for row in C.list_agents()]
        self.assertIn("researcher", ids)

    def test_get_agent_role(self):
        C.create_agent("Writer", role="Writer", goal="ship")
        got = C.get_agent("Writer")
        self.assertEqual(got.role, "Writer")
        self.assertEqual(got.goal, "ship")

    def test_get_agent_missing(self):
        self.assertIsNone(C.get_agent("ghost"))

    def test_remove_agent(self):
        C.create_agent("Temp", role="Temp")
        self.assertTrue(C.remove_agent("Temp"))
        self.assertFalse(C.remove_agent("Temp"))

    def test_state_file_written(self):
        C.create_agent("Persisted", role="Persisted")
        self.assertTrue(C.state_path().is_file())

    def test_live_llm_reattached(self):
        C.create_agent("LlmAgent", role="LlmAgent", llm_fn=llm_ok)
        got = C.get_agent("LlmAgent")
        self.assertTrue(callable(got.llm))

    def test_create_agent_idempotent_id(self):
        a = C.create_agent("Same", role="Same")
        b = C.create_agent("Same", role="Same")
        self.assertEqual(a.id, b.id)
        self.assertEqual(len(C.list_agents()), 1)

    def test_task_from_spec_str(self):
        t = C.task_from_spec("do it")
        self.assertEqual(t.description, "do it")

    def test_task_from_spec_dict(self):
        t = C.task_from_spec({"description": "x", "expected_output": "y"})
        self.assertEqual(t.expected_output, "y")

    def test_task_from_spec_task_passthrough(self):
        t = C.task_from_spec(C.Task(description="x"))
        self.assertIsInstance(t, C.Task)

    def test_build_crew_auto_creates_agents(self):
        crew = C.build_crew(["Planner"], ["task one"])
        self.assertEqual(len(crew.agents), 1)
        self.assertTrue(C.get_agent("Planner"))

    def test_build_crew_with_objects(self):
        a, b = self.agent("A"), self.agent("B")
        crew = C.build_crew([a, b], [C.Task(description="x")])
        self.assertEqual(len(crew.agents), 2)

    def test_run_crew_smoke(self):
        out = C.run_crew(["Runner"], ["brief for {topic}"],
                         inputs={"topic": "X"})
        self.assertTrue(out.raw)

    def test_run_crew_hierarchical(self):
        out = C.run_crew(["A", "B"], ["t1", "t2"], process="hierarchical")
        self.assertEqual(out.process, "hierarchical")


# ---------------------------------------------------------------------------
# tool + command router
# ---------------------------------------------------------------------------

class TestTool(Base):
    def test_check(self):
        self.assertIn("CREWAI LAYER", C.tool_crewai("check"))

    def test_stats_json(self):
        data = json.loads(C.tool_crewai("stats"))
        self.assertEqual(data["license"], "MIT")

    def test_agents_json(self):
        C.create_agent("T1", role="T1")
        data = json.loads(C.tool_crewai("agents"))
        self.assertEqual(data[0]["id"], "t1")

    def test_create_agent_op(self):
        out = C.tool_crewai("create_agent", name="ToolAgent", role="ToolAgent")
        self.assertIn("created agent", out)

    def test_remove_agent_op(self):
        C.create_agent("ToolAgent2", role="ToolAgent2")
        self.assertIn("removed", C.tool_crewai("remove", name="ToolAgent2"))

    def test_remove_missing(self):
        self.assertIn("❌", C.tool_crewai("remove", name="ghost"))

    def test_tools_json(self):
        data = json.loads(C.tool_crewai("tools"))
        self.assertTrue(any(row["name"] == "calculator" for row in data))

    def test_run_op(self):
        out = C.tool_crewai("run", agents="Runner", tasks="a;b")
        data = json.loads(out)
        self.assertEqual(len(data["tasks_output"]), 2)

    def test_run_op_inputs_json(self):
        out = C.tool_crewai("run", agents="Runner", tasks="brief {topic}",
                            inputs='{"topic": "Mars"}')
        self.assertIn("Mars", out)

    def test_memory_add_and_search(self):
        C.tool_crewai("memory_add", text="Karachi audit pipeline record")
        self.assertIn("Karachi", C.tool_crewai("memory_search", query="Karachi"))

    def test_memory_search_empty(self):
        self.assertIn("nahi mila", C.tool_crewai("memory_search", query="zzz"))

    def test_flow_op(self):
        data = json.loads(C.tool_crewai("flow", text="Alpha"))
        self.assertEqual(data["result"], "Alpha -> 3 facts verified")

    def test_demo_op(self):
        self.assertIn("✅", C.tool_crewai("demo"))

    def test_bench_op(self):
        data = json.loads(C.tool_crewai("bench", limit=2).split("✅ ", 1)[1])
        self.assertEqual(data["runs"], 2)

    def test_verify_op(self):
        data = json.loads(C.tool_crewai("verify"))
        self.assertIn("ok", data)

    def test_audit_op(self):
        C.run_crew(["A"], ["x"])
        self.assertTrue(C.tool_crewai("audit"))

    def test_unknown_op(self):
        self.assertIn("❌", C.tool_crewai("nonsense"))

    def test_reset_op(self):
        self.assertEqual(C.tool_crewai("reset"), "reset ok")


class TestCommandRouter(Base):
    def test_none_for_other_commands(self):
        self.assertIsNone(C.handle_crewai_command("langchain check"))

    def test_check_alias(self):
        self.assertIn("CREWAI LAYER", C.handle_crewai_command("crewai"))

    def test_layer_alias(self):
        self.assertIn("CREWAI LAYER", C.handle_crewai_command("crewai_layer check"))

    def test_create_agent(self):
        out = C.handle_crewai_command("crewai create_agent Scout Scout")
        self.assertIn("created agent", out)

    def test_remove_agent(self):
        C.handle_crewai_command("crewai create_agent Scout2 Scout2")
        self.assertIn("removed", C.handle_crewai_command("crewai remove Scout2"))

    def test_run_with_double_colon(self):
        out = C.handle_crewai_command("crewai run Scout :: task one ; task two")
        self.assertIn("tasks_output", out)

    def test_memory_add_search(self):
        C.handle_crewai_command("crewai memory add Lahore delivery node")
        self.assertIn("Lahore", C.handle_crewai_command("crewai memory search Lahore"))

    def test_memory_usage_hint(self):
        self.assertIn("memory:", C.handle_crewai_command("crewai memory"))

    def test_flow(self):
        self.assertIn("facts verified", C.handle_crewai_command("crewai flow Beta"))

    def test_bench_and_audit(self):
        self.assertIn("runs", C.handle_crewai_command("crewai bench 2"))
        C.run_crew(["A"], ["x"])
        self.assertTrue(C.handle_crewai_command("crewai audit 5"))

    def test_verify_and_reset(self):
        self.assertIn("ok", C.handle_crewai_command("crewai verify"))
        self.assertEqual(C.handle_crewai_command("crewai reset"), "reset ok")

    def test_unknown_subcommand(self):
        self.assertIn("❌", C.handle_crewai_command("crewai blah"))

    def test_agents_and_tools(self):
        self.assertIn("[", C.handle_crewai_command("crewai agents"))
        self.assertIn("calculator", C.handle_crewai_command("crewai tools"))


# ---------------------------------------------------------------------------
# demo / bench / audit
# ---------------------------------------------------------------------------

class TestDemoBench(Base):
    def test_demo_ok(self):
        d = C.demo()
        self.assertTrue(d["ok"], msg=json.dumps(d["checks"]))
        self.assertEqual(d["version"], C.VERSION)

    def test_bench_shape(self):
        b = C.bench(2)
        self.assertEqual(b["runs"], 2)
        self.assertEqual(b["tasks"], 4)
        self.assertGreaterEqual(b["tasks_per_sec"], 0)

    def test_audit_tail_after_run(self):
        C.run_crew(["A"], ["x"])
        self.assertTrue(C.audit_tail(5))

    def test_verify_audit_ok(self):
        C.run_crew(["A"], ["x"])
        self.assertTrue(C.verify_audit()["ok"])

    def test_limits_constant(self):
        self.assertGreaterEqual(C.MAX_AGENTS, 8)
        self.assertGreaterEqual(C.MAX_TASKS, 32)


if __name__ == "__main__":
    unittest.main(verbosity=2)
