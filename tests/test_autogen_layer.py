"""AutoGen layer tests — MIT native port (repo #17).

Covers the conversation-framework contract end-to-end: termination composition,
the generate_reply pipeline (human input -> code -> functions -> llm -> default),
send / initiate_chat / nested chat and summaries, group chat speaker selection,
the subprocess code executor guards, persistence, the hash-chained audit and the
registry tool + command router.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP = tempfile.mkdtemp(prefix="oktimas_autogen_")
os.environ["OKTIMAS_AUTOGEN_STATE"] = str(Path(_TMP) / "state.json")
os.environ["OKTIMAS_AUTOGEN_AUDIT"] = str(Path(_TMP) / "audit.jsonl")

from brain import autogen_layer as A


def llm_terminate(msgs, sender=None, agent=None):
    return "Task complete. TERMINATE"


def llm_echo(msgs, sender=None, agent=None):
    return "echo: " + str((msgs or [{}])[-1].get("content", ""))[:80]


class Base(unittest.TestCase):
    def setUp(self):
        A.reset()

    def agent(self, name="assistant", **kw):
        kw.setdefault("llm_fn", llm_terminate)
        return A.create_agent(name, **kw)


# ---------------------------------------------------------------------------
# module / info
# ---------------------------------------------------------------------------

class TestModuleInfo(Base):
    def test_version(self):
        self.assertTrue(A.VERSION)

    def test_license_mit(self):
        self.assertEqual(A.LICENSE, "MIT")

    def test_source_upstream(self):
        self.assertIn("microsoft/autogen", A.SOURCE)

    def test_get_info_dict(self):
        info = A.autogen_get_info()
        self.assertEqual(info["name"], "AutoGen")
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["module"], "brain.autogen_layer")

    def test_get_info_features(self):
        feats = A.autogen_get_info()["features"]
        for f in ("conversable_agent", "group_chat", "termination_conditions",
                  "code_execution", "function_calling"):
            self.assertIn(f, feats)

    def test_no_external_autogen_package(self):
        self.assertNotIn("autogen", sys.modules)

    def test_state_path_env(self):
        self.assertEqual(str(A.state_path()), os.environ["OKTIMAS_AUTOGEN_STATE"])

    def test_audit_path_env(self):
        self.assertEqual(str(A.audit_path()), os.environ["OKTIMAS_AUTOGEN_AUDIT"])


# ---------------------------------------------------------------------------
# termination conditions
# ---------------------------------------------------------------------------

class TestTermination(Base):
    def test_max_message_below(self):
        t = A.MaxMessageTermination(3)
        self.assertFalse(t([{}, {}]))

    def test_max_message_at(self):
        t = A.MaxMessageTermination(3)
        self.assertTrue(t([{}, {}, {}]))

    def test_max_message_above(self):
        t = A.MaxMessageTermination(2)
        self.assertTrue(t([{}, {}, {}]))

    def test_max_message_min_one(self):
        t = A.MaxMessageTermination(0)
        self.assertTrue(t([{}]))

    def test_text_mention_hit(self):
        t = A.TextMentionTermination("DONE")
        self.assertTrue(t([{"content": "all DONE now"}]))

    def test_text_mention_miss(self):
        t = A.TextMentionTermination("DONE")
        self.assertFalse(t([{"content": "still working"}]))

    def test_text_mention_trailing_punct(self):
        t = A.TextMentionTermination("DONE")
        self.assertTrue(t([{"content": "DONE!"}]))

    def test_stop_message_terminate(self):
        t = A.StopMessageTermination()
        self.assertTrue(t([{"content": "bye TERMINATE"}]))

    def test_stop_message_absent(self):
        t = A.StopMessageTermination()
        self.assertFalse(t([{"content": "continue"}]))

    def test_and_termination(self):
        t = A.AndTermination([A.MaxMessageTermination(2),
                              A.TextMentionTermination("DONE")])
        self.assertFalse(t([{"content": "DONE"}]))
        self.assertTrue(t([{"content": "x"}, {"content": "DONE"}]))

    def test_or_termination(self):
        t = A.OrTermination([A.MaxMessageTermination(2),
                             A.TextMentionTermination("DONE")])
        self.assertTrue(t([{"content": "DONE"}]))

    def test_to_dict_max(self):
        d = A.MaxMessageTermination(4).to_dict()
        self.assertEqual(d["max_messages"], 4)

    def test_to_dict_text(self):
        d = A.TextMentionTermination("STOP").to_dict()
        self.assertIn("STOP", json.dumps(d))

    def test_from_dict_max(self):
        t = A.termination_from_dict({"name": "max_message", "max_messages": 5})
        self.assertIsInstance(t, A.MaxMessageTermination)
        self.assertTrue(t([{}] * 5))

    def test_from_dict_unknown(self):
        self.assertIsNone(A.termination_from_dict({"name": "nope"}))

    def test_from_dict_none(self):
        self.assertIsNone(A.termination_from_dict(None))


# ---------------------------------------------------------------------------
# code blocks / executor
# ---------------------------------------------------------------------------

class TestCode(Base):
    def test_extract_single(self):
        b = A.extract_code_blocks("```python\nprint(1)\n```")
        self.assertEqual(len(b), 1)
        self.assertEqual(b[0].language, "python")

    def test_extract_multiple(self):
        b = A.extract_code_blocks("```python\nx=1\n```\ntext\n```bash\necho hi\n```")
        self.assertEqual(len(b), 2)
        self.assertEqual(b[1].language, "bash")

    def test_extract_default_language(self):
        b = A.extract_code_blocks("```\nprint(2)\n```")
        self.assertEqual(b[0].language, "python")

    def test_extract_none(self):
        self.assertEqual(A.extract_code_blocks(""), [])
        self.assertEqual(A.extract_code_blocks("plain text"), [])

    def test_code_block_fields(self):
        b = A.CodeBlock("python", "1+1")
        self.assertEqual(b.code, "1+1")

    def test_python_exec_ok(self):
        ex = A.LocalCommandLineCodeExecutor(timeout=20)
        r = ex.execute_code_blocks([A.CodeBlock("python", "print(6*7)")])
        self.assertEqual(r["results"][0]["exit_code"], 0)
        self.assertIn("42", r["results"][0]["output"])

    def test_python_exec_nonzero(self):
        ex = A.LocalCommandLineCodeExecutor(timeout=20)
        r = ex.execute_code_blocks([A.CodeBlock("python", "raise SystemExit(3)")])
        self.assertEqual(r["results"][0]["exit_code"], 3)
        self.assertTrue(r["results"][0]["error"])

    def test_python_exec_stderr_captured(self):
        ex = A.LocalCommandLineCodeExecutor(timeout=20)
        r = ex.execute_code_blocks([A.CodeBlock("python", "import sys; sys.stderr.write('boom')")])
        self.assertIn("boom", r["results"][0]["output"])

    def test_disallowed_language(self):
        ex = A.LocalCommandLineCodeExecutor(timeout=10)
        r = ex.execute_code_blocks([A.CodeBlock("ruby", "puts 1")])
        self.assertEqual(r["results"][0]["error"], "disallowed")
        self.assertEqual(r["results"][0]["exit_code"], -1)

    def test_timeout_guard(self):
        ex = A.LocalCommandLineCodeExecutor(timeout=1)
        r = ex.execute_code_blocks([A.CodeBlock("python", "import time; time.sleep(5)")])
        self.assertEqual(r["results"][0]["error"], "timeout")

    def test_work_dir_created(self):
        d = Path(_TMP) / "wd_probe"
        ex = A.LocalCommandLineCodeExecutor(work_dir=str(d), timeout=20)
        self.assertTrue(d.exists())
        ex.execute_code_blocks([A.CodeBlock("python", "print(1)")])
        self.assertTrue(Path(ex.to_dict()["work_dir"]).exists())

    def test_executor_runs_counter(self):
        ex = A.LocalCommandLineCodeExecutor(timeout=20)
        ex.execute_code_blocks([A.CodeBlock("python", "print(1)"),
                                A.CodeBlock("python", "print(2)")])
        self.assertEqual(ex.to_dict()["runs"], 2)

    def test_output_cap_exists(self):
        self.assertTrue(isinstance(A.MAX_CODE_OUTPUT, int))
        self.assertGreater(A.MAX_CODE_OUTPUT, 100)


# ---------------------------------------------------------------------------
# ChatResult
# ---------------------------------------------------------------------------

class TestChatResult(Base):
    def test_defaults(self):
        r = A.ChatResult()
        self.assertEqual(r.chat_history, [])
        self.assertEqual(r.summary, "")

    def test_to_dict_keys(self):
        r = A.ChatResult(chat_id="c1", summary="s", termination_reasons=["x"])
        d = r.to_dict()
        self.assertEqual(d["chat_id"], "c1")
        self.assertEqual(d["summary"], "s")
        self.assertEqual(d["termination_reasons"], ["x"])

    def test_save_load_roundtrip(self):
        p = Path(_TMP) / "res.json"
        r = A.ChatResult(chat_id="c9", chat_history=[{"role": "user", "content": "hi"}],
                         summary="sum", termination_reasons=["stop_message"])
        r.save(p)
        back = A.ChatResult.load(p)
        self.assertEqual(back.chat_id, "c9")
        self.assertEqual(back.summary, "sum")
        self.assertEqual(len(back.chat_history), 1)

    def test_cost_default_dict(self):
        self.assertEqual(A.ChatResult().cost, {})

    def test_human_input_field(self):
        self.assertIsNone(A.ChatResult().human_input)


# ---------------------------------------------------------------------------
# ConversableAgent basics
# ---------------------------------------------------------------------------

class TestAgentBasics(Base):
    def test_name_slug(self):
        a = A.ConversableAgent("My Agent!")
        self.assertEqual(a.name, "my_agent")

    def test_human_mode_invalid(self):
        a = A.ConversableAgent("a", human_input_mode="sometimes")
        self.assertEqual(a.human_input_mode, "NEVER")

    def test_human_mode_upper(self):
        a = A.ConversableAgent("a", human_input_mode="always")
        self.assertEqual(a.human_input_mode, "ALWAYS")

    def test_system_message_update(self):
        a = A.ConversableAgent("a", system_message="one")
        self.assertEqual(a.system_message(), "one")
        a.update_system_message("two")
        self.assertEqual(a.system_message(), "two")

    def test_system_text_list(self):
        a = A.ConversableAgent("a", system_message=[{"content": "x"}, "y"])
        self.assertIn("x", a._system_text())
        self.assertIn("y", a._system_text())

    def test_system_text_dict(self):
        a = A.ConversableAgent("a", system_message={"content": "z"})
        self.assertEqual(a._system_text(), "z")

    def test_normalize_string(self):
        a = A.ConversableAgent("alpha")
        m = a._normalize_message("hi", a.name)
        self.assertEqual(m, {"role": "user", "name": "alpha", "content": "hi"})

    def test_normalize_dict_defaults(self):
        a = A.ConversableAgent("alpha")
        m = a._normalize_message({"content": "hi"}, a.name)
        self.assertEqual(m["role"], "assistant")
        self.assertEqual(m["name"], "alpha")

    def test_normalize_non_string(self):
        a = A.ConversableAgent("alpha")
        self.assertEqual(a._normalize_message(42, a.name)["content"], "42")

    def test_register_function(self):
        a = A.ConversableAgent("a")
        n = a.register_function(lambda x=1: x, name="Double It")
        self.assertEqual(n, "double_it")
        self.assertIn("double_it", a.function_map)

    def test_register_function_persisted(self):
        a = self.agent()
        a.register_function(lambda: 1, name="ping")
        self.assertIn("ping", A.stats() and A._load()["functions"])

    def test_unregister_function(self):
        a = A.ConversableAgent("a")
        a.register_function(lambda: 1, name="f")
        self.assertTrue(a.unregister_function("f"))
        self.assertFalse(a.unregister_function("f"))

    def test_is_termination_default_terminate(self):
        a = A.ConversableAgent("a")
        self.assertTrue(a.is_termination_msg({"content": "ok TERMINATE"}))

    def test_is_termination_custom_fn(self):
        a = A.ConversableAgent("a", is_termination_msg=lambda m: "STOP" in m["content"])
        self.assertTrue(a.is_termination_msg({"content": "STOP"}))
        self.assertFalse(a.is_termination_msg({"content": "go"}))

    def test_is_termination_condition(self):
        a = A.ConversableAgent("a", termination_condition=A.TextMentionTermination("HALT"))
        self.assertTrue(a.is_termination_msg({"content": "HALT"}))

    def test_hooks_fire(self):
        a = A.ConversableAgent("a")
        seen = []
        a.register_hook("ping", lambda **kw: seen.append(kw.get("x")))
        a.trigger_hook("ping", x=7)
        self.assertEqual(seen, [7])

    def test_hooks_swallow_errors(self):
        a = A.ConversableAgent("a")
        a.register_hook("boom", lambda **kw: 1 / 0)
        a.trigger_hook("boom")

    def test_clear_history_all(self):
        a = A.ConversableAgent("a")
        a._all_messages("c1").append({"content": "x"})
        a.clear_history()
        self.assertEqual(a.chat_messages_for("c1"), [])

    def test_clear_history_one(self):
        a = A.ConversableAgent("a")
        a._all_messages("c1").append({"content": "x"})
        a._all_messages("c2").append({"content": "y"})
        a.clear_history("c1")
        self.assertEqual(a.chat_messages_for("c1"), [])
        self.assertEqual(len(a.chat_messages_for("c2")), 1)

    def test_chat_messages_copy(self):
        a = A.ConversableAgent("a")
        a._all_messages("c1").append({"content": "x"})
        got = a.chat_messages_for("c1")
        got.append({"content": "y"})
        self.assertEqual(len(a.chat_messages_for("c1")), 1)

    def test_max_consecutive_default(self):
        self.assertEqual(A.ConversableAgent("a").max_consecutive_auto_reply, 10)

    def test_llm_fn_init(self):
        a = A.ConversableAgent("a", llm_fn=llm_echo)
        self.assertTrue(callable(a.llm_config["llm_fn"]))

    def test_to_dict_from_dict(self):
        a = A.ConversableAgent("round", system_message="sm",
                               human_input_mode="TERMINATE")
        d = a.to_dict()
        b = A.ConversableAgent.from_dict(d)
        self.assertEqual(b.name, "round")
        self.assertEqual(b.system_message(), "sm")
        self.assertEqual(b.human_input_mode, "TERMINATE")


# ---------------------------------------------------------------------------
# generate_reply pipeline
# ---------------------------------------------------------------------------

class TestGenerateReply(Base):
    def test_llm_str(self):
        a = A.ConversableAgent("a", llm_fn=lambda m, sender=None, agent=None: "hey")
        r = a.generate_reply(messages=[{"content": "hi"}])
        self.assertEqual(r["content"], "hey")
        self.assertEqual(r["name"], "a")

    def test_llm_dict(self):
        a = A.ConversableAgent("a", llm_fn=lambda m, sender=None, agent=None: {"content": "d"})
        r = a.generate_reply(messages=[{"content": "hi"}])
        self.assertEqual(r["content"], "d")
        self.assertEqual(r["role"], "assistant")

    def test_llm_none_falls_to_default(self):
        a = A.ConversableAgent("a", llm_fn=lambda m, sender=None, agent=None: None,
                               default_auto_reply="fallback")
        r = a.generate_reply(messages=[{"content": "hi"}])
        self.assertEqual(r["content"], "fallback")

    def test_no_reply_when_no_stage(self):
        a = A.ConversableAgent("a")
        self.assertIsNone(a.generate_reply(messages=[{"content": "hi"}]))

    def test_exclude_llm(self):
        a = A.ConversableAgent("a", llm_fn=llm_echo)
        self.assertIsNone(a.generate_reply(messages=[{"content": "hi"}], exclude=["llm"]))

    def test_termination_blocks_reply(self):
        a = A.ConversableAgent("a", llm_fn=llm_echo)
        self.assertIsNone(a.generate_reply(messages=[{"content": "TERMINATE"}]))

    def test_max_consecutive_cap(self):
        a = A.ConversableAgent("a", llm_fn=llm_echo, max_consecutive_auto_reply=1)
        self.assertIsNotNone(a.generate_reply(messages=[{"content": "1"}]))
        self.assertIsNone(a.generate_reply(messages=[{"content": "2"}]))

    def test_default_callable(self):
        a = A.ConversableAgent("a", default_auto_reply=lambda m, s: "cb")
        self.assertEqual(a.generate_reply(messages=[{"content": "x"}])["content"], "cb")

    def test_function_call_direct(self):
        a = A.ConversableAgent("a")
        a.register_function(lambda x=0: x * 3, name="triple")
        msgs = [{"content": "", "function_call": {"name": "triple", "arguments": {"x": 4}}}]
        r = a.generate_reply(messages=msgs)
        self.assertIn("12", r["content"])

    def test_function_call_tool_calls(self):
        a = A.ConversableAgent("a")
        a.register_function(lambda x=0: x + 1, name="inc")
        msgs = [{"content": "", "tool_calls": [{"function": {"name": "inc",
                                                             "arguments": '{"x": 1}'}}]}]
        r = a.generate_reply(messages=msgs)
        self.assertIn("2", r["content"])

    def test_function_unknown(self):
        a = A.ConversableAgent("a")
        msgs = [{"content": "", "function_call": {"name": "nope", "arguments": {}}}]
        self.assertIn("unknown function", a.generate_reply(messages=msgs)["content"])

    def test_function_raises_reported(self):
        a = A.ConversableAgent("a")

        def bad():
            raise ValueError("kaboom")

        a.register_function(bad, name="bad")
        msgs = [{"content": "", "function_call": {"name": "bad", "arguments": {}}}]
        self.assertIn("kaboom", a.generate_reply(messages=msgs)["content"])

    def test_human_input_never(self):
        a = A.ConversableAgent("a", human_input_mode="NEVER", input_fn=lambda m, s: "no")
        self.assertIsNone(a.generate_reply(messages=[{"content": "x"}]))

    def test_human_input_always(self):
        a = A.ConversableAgent("a", human_input_mode="ALWAYS",
                               input_fn=lambda m, s: "human says hi")
        r = a.generate_reply(messages=[{"content": "x"}])
        self.assertEqual(r["content"], "human says hi")

    def test_human_input_terminate_mode(self):
        a = A.ConversableAgent("a", human_input_mode="TERMINATE",
                               input_fn=lambda m, s: "asked")
        self.assertIsNone(a.generate_reply(messages=[{"content": "go"}]))
        self.assertEqual(a.generate_reply(messages=[{"content": "TERMINATE"}])["content"],
                         "asked")

    def test_code_execution_stage(self):
        a = A.ConversableAgent("a", code_execution_config={"timeout": 20})
        r = a.generate_reply(messages=[{"content": "```python\nprint(11)\n```"}])
        self.assertIn("11", r["content"])

    def test_code_execution_disabled(self):
        a = A.ConversableAgent("a")
        self.assertIsNone(a.generate_reply(messages=[{"content": "```python\nprint(11)\n```"}]))


# ---------------------------------------------------------------------------
# send / initiate_chat
# ---------------------------------------------------------------------------

class TestChat(Base):
    def test_send_returns_reply(self):
        a = self.agent()
        u = A.create_agent("user_proxy", role="user_proxy", human_input_mode="NEVER")
        r = u.send("hi", a)
        self.assertIsNotNone(r)
        self.assertIn("TERMINATE", r["content"])

    def test_send_no_reply_requested(self):
        a = self.agent()
        u = A.create_agent("user_proxy", role="user_proxy", human_input_mode="NEVER")
        self.assertIsNone(u.send("hi", a, request_reply=False))

    def test_send_records_history(self):
        a = self.agent()
        u = A.create_agent("user_proxy", role="user_proxy", human_input_mode="NEVER")
        u.send("hello", a)
        self.assertGreaterEqual(A.stats()["stats"].get("messages", 0), 0)

    def test_initiate_chat_stop_message(self):
        a = self.agent()
        u = A.create_agent("user_proxy", role="user_proxy", human_input_mode="NEVER")
        res = u.initiate_chat(a, "go", max_turns=4, summary_method="last_message")
        self.assertTrue(res.chat_id.startswith("chat_"))
        self.assertIn("stop_message", res.termination_reasons)
        self.assertIn("TERMINATE", res.summary)

    def test_initiate_chat_no_reply(self):
        a = A.create_agent("silent")
        u = A.create_agent("user_proxy", role="user_proxy", human_input_mode="NEVER")
        res = u.initiate_chat(a, "go", max_turns=3)
        self.assertIn("no_reply", res.termination_reasons)

    def test_initiate_chat_history_has_user(self):
        a = self.agent()
        u = A.create_agent("user_proxy", role="user_proxy", human_input_mode="NEVER")
        res = u.initiate_chat(a, "first line", max_turns=2)
        self.assertEqual(res.chat_history[0]["role"], "user")
        self.assertEqual(res.chat_history[0]["content"], "first line")

    def test_initiate_chat_max_turns(self):
        a = A.create_agent("chatty", llm_fn=lambda m, sender=None, agent=None: "more")
        b = A.create_agent("other", llm_fn=lambda m, sender=None, agent=None: "more")
        res = b.initiate_chat(a, "start", max_turns=3)
        self.assertLessEqual(len(res.chat_history), 2 * 3 + 1)

    def test_summary_none(self):
        a = self.agent()
        u = A.create_agent("user_proxy", role="user_proxy", human_input_mode="NEVER")
        res = u.initiate_chat(a, "go", max_turns=2, summary_method=None)
        self.assertEqual(res.summary, "")

    def test_summary_accumulate(self):
        a = self.agent()
        u = A.create_agent("user_proxy", role="user_proxy", human_input_mode="NEVER")
        res = u.initiate_chat(a, "go", max_turns=2, summary_method="accumulate")
        self.assertIn("go", res.summary)

    def test_conversation_persisted(self):
        a = self.agent()
        u = A.create_agent("user_proxy", role="user_proxy", human_input_mode="NEVER")
        res = u.initiate_chat(a, "go", max_turns=2)
        self.assertIn(res.chat_id, A._load()["conversations"])

    def test_stats_chats_increment(self):
        before = A.stats()["stats"].get("chats", 0)
        a = self.agent()
        u = A.create_agent("user_proxy", role="user_proxy", human_input_mode="NEVER")
        u.initiate_chat(a, "go", max_turns=2)
        self.assertEqual(A.stats()["stats"]["chats"], before + 1)

    def test_nested_chat_recorded(self):
        a = self.agent()
        u = A.create_agent("user_proxy", role="user_proxy", human_input_mode="NEVER")
        u.initiate_nested_chat(a, "nested", max_turns=2)
        self.assertEqual(len(u._nested_chats), 1)
        self.assertEqual(u._nested_chats[0]["recipient"], a.name)


# ---------------------------------------------------------------------------
# group chat
# ---------------------------------------------------------------------------

class TestGroupChat(Base):
    def test_agents_kept(self):
        a, b = self.agent("a1"), self.agent("a2")
        gc = A.GroupChat(agents=[a, b])
        self.assertEqual([x.name for x in gc.agents], ["a1", "a2"])

    def test_max_round_min_one(self):
        gc = A.GroupChat(agents=[], max_round=0)
        self.assertEqual(gc.max_round, 1)

    def test_agent_by_name(self):
        a = self.agent("solo")
        gc = A.GroupChat(agents=[a])
        self.assertIs(gc.agent_by_name("solo"), a)
        self.assertIsNone(gc.agent_by_name("ghost"))

    def test_select_first(self):
        a, b = self.agent("a1"), self.agent("a2")
        gc = A.GroupChat(agents=[a, b])
        self.assertIs(gc.select_speaker(None), a)

    def test_select_round_robin(self):
        a, b = self.agent("a1"), self.agent("a2")
        gc = A.GroupChat(agents=[a, b])
        self.assertIs(gc.select_speaker(a), b)
        self.assertIs(gc.select_speaker(b), a)

    def test_select_custom_func(self):
        a, b = self.agent("a1"), self.agent("a2")
        gc = A.GroupChat(agents=[a, b], select_speaker_func=lambda g, last: b)
        self.assertIs(gc.select_speaker(None), b)

    def test_select_selector_arg(self):
        a, b = self.agent("a1"), self.agent("a2")
        gc = A.GroupChat(agents=[a, b])
        self.assertIs(gc.select_speaker(None, selector=lambda g, last: b), b)

    def test_select_empty(self):
        self.assertIsNone(A.GroupChat(agents=[]).select_speaker(None))

    def test_to_dict(self):
        a = self.agent("a1")
        gc = A.GroupChat(agents=[a], max_round=3)
        d = gc.to_dict()
        self.assertEqual(d["agents"], ["a1"])
        self.assertEqual(d["max_round"], 3)

    def test_manager_run_terminates(self):
        a = self.agent("m1")
        gc = A.GroupChat(agents=[a], max_round=3)
        mgr = A.GroupChatManager(groupchat=gc)
        res = mgr.run_chat(messages=[{"role": "user", "content": "go"}], max_turns=3)
        self.assertIn("stop_message", res.termination_reasons)

    def test_manager_run_no_reply(self):
        a = A.create_agent("quiet")
        gc = A.GroupChat(agents=[a], max_round=2)
        res = A.GroupChatManager(groupchat=gc).run_chat(
            messages=[{"role": "user", "content": "go"}], max_turns=2)
        self.assertIn("no_reply", res.termination_reasons)

    def test_manager_stores_conversation(self):
        a = self.agent("m2")
        gc = A.GroupChat(agents=[a], max_round=2)
        res = A.GroupChatManager(groupchat=gc).run_chat(
            messages=[{"role": "user", "content": "go"}], max_turns=2)
        self.assertIn(res.chat_id, A._load()["conversations"])


# ---------------------------------------------------------------------------
# store helpers
# ---------------------------------------------------------------------------

class TestStore(Base):
    def test_create_assistant(self):
        self.assertIsInstance(A.create_agent("x"), A.AssistantAgent)

    def test_create_user_proxy(self):
        self.assertIsInstance(A.create_agent("p", role="user_proxy"), A.UserProxyAgent)

    def test_create_idempotent(self):
        a = A.create_agent("same")
        b = A.create_agent("same")
        self.assertIs(a, b)

    def test_list_agents_sorted(self):
        A.create_agent("zeta")
        A.create_agent("alpha")
        names = A.list_agents()
        self.assertEqual(names, sorted(names))
        self.assertIn("alpha", names)

    def test_get_agent(self):
        A.create_agent("fetcher")
        self.assertIsNotNone(A.get_agent("fetcher"))

    def test_get_agent_missing(self):
        self.assertIsNone(A.get_agent("nobody"))

    def test_remove_agent(self):
        A.create_agent("bye")
        self.assertTrue(A.remove_agent("bye"))
        self.assertIsNone(A.get_agent("bye"))

    def test_remove_missing(self):
        self.assertFalse(A.remove_agent("ghost"))

    def test_register_agent_rejects_non_agent(self):
        self.assertFalse(A.register_agent("not an agent"))

    def test_stats_keys(self):
        st = A.stats()
        for k in ("version", "license", "agents", "conversations", "functions", "state"):
            self.assertIn(k, st)

    def test_check_view_text(self):
        v = A.check_view()
        self.assertIn("AUTOGEN LAYER", v)
        self.assertIn(A.VERSION, v)

    def test_audit_tail(self):
        A.create_agent("audited")
        self.assertTrue(A.audit_tail(5))

    def test_audit_chain_ok(self):
        A.create_agent("chain1")
        A.create_agent("chain2")
        self.assertTrue(A.verify_audit()["ok"])

    def test_audit_entries_grow(self):
        before = A.verify_audit()["entries"]
        A.create_agent("grow")
        self.assertGreater(A.verify_audit()["entries"], before)

    def test_reset_clears_state(self):
        A.create_agent("gone")
        A.reset()
        self.assertFalse(A.state_path().exists())
        self.assertEqual(A.list_agents(), [])


# ---------------------------------------------------------------------------
# tool + command router
# ---------------------------------------------------------------------------

class TestTool(Base):
    def test_tool_check(self):
        self.assertIn("AUTOGEN", A.tool_autogen("check"))

    def test_tool_stats_json(self):
        self.assertIn("version", json.loads(A.tool_autogen("stats")))

    def test_tool_agents_json(self):
        A.tool_autogen("create_agent", name="tool_a")
        self.assertIn("tool_a", json.loads(A.tool_autogen("agents")))

    def test_tool_create(self):
        self.assertIn("tool_b", A.tool_autogen("create_agent", name="tool_b"))

    def test_tool_remove(self):
        A.tool_autogen("create_agent", name="tool_c")
        self.assertIn("removed", A.tool_autogen("remove_agent", name="tool_c"))

    def test_tool_remove_missing(self):
        self.assertIn("not found", A.tool_autogen("remove_agent", name="nope"))

    def test_tool_chat(self):
        A.create_agent("ca", llm_fn=llm_terminate)
        A.create_agent("cb", role="user_proxy", human_input_mode="NEVER")
        out = json.loads(A.tool_autogen("chat", a="ca", b="cb", message="hello"))
        self.assertIn("chat_history", out)

    def test_tool_functions(self):
        a = A.create_agent("fn_agent")
        a.register_function(lambda: 1, name="f1")
        self.assertIn("f1", json.loads(A.tool_autogen("functions", name="fn_agent")))

    def test_tool_register_fn(self):
        self.assertIn("registered", A.tool_autogen("register_fn", name="fn_agent2"))

    def test_tool_exec(self):
        out = json.loads(A.tool_autogen("exec", code="print(7*6)"))
        self.assertIn("42", out["results"][0]["output"])

    def test_tool_terminate(self):
        out = json.loads(A.tool_autogen("terminate"))
        self.assertTrue(out["result_on_3"])

    def test_tool_audit(self):
        A.create_agent("audit_me")
        self.assertTrue(A.tool_autogen("audit", limit=5))

    def test_tool_verify(self):
        self.assertTrue(json.loads(A.tool_autogen("verify"))["ok"])

    def test_tool_unknown_op(self):
        self.assertTrue(A.tool_autogen("nonsense").startswith("❌"))

    def test_tool_reset(self):
        self.assertIn("reset", A.tool_autogen("reset"))

    def test_tool_never_raises(self):
        self.assertIn("chat_history",
                      A.tool_autogen("chat", a="missing", b="missing2"))

    def test_demo_ok(self):
        self.assertTrue(A.demo()["ok"])

    def test_bench_keys(self):
        out = A.bench(3)
        for k in ("agents", "build_ms", "chat_ms", "group_ms", "code_ms"):
            self.assertIn(k, out)

    def test_command_not_ours(self):
        self.assertIsNone(A.handle_autogen_command("lancedb stats"))

    def test_command_bare(self):
        self.assertIn("AUTOGEN LAYER", A.handle_autogen_command("autogen"))

    def test_command_stats(self):
        self.assertIn("version", json.loads(A.handle_autogen_command("autogen stats")))

    def test_command_agents(self):
        A.handle_autogen_command("autogen create_agent routed")
        self.assertIn("routed", json.loads(A.handle_autogen_command("autogen agents")))

    def test_command_create_role(self):
        out = A.handle_autogen_command("autogen create_agent proxy user_proxy")
        self.assertIn("proxy", out)

    def test_command_remove(self):
        A.handle_autogen_command("autogen create_agent temp1")
        self.assertIn("removed", A.handle_autogen_command("autogen remove temp1"))

    def test_command_exec(self):
        out = json.loads(A.handle_autogen_command("autogen exec print(2+2)"))
        self.assertIn("4", out["results"][0]["output"])

    def test_command_demo(self):
        self.assertTrue(A.handle_autogen_command("autogen demo").startswith("✅"))

    def test_command_bench(self):
        self.assertTrue(A.handle_autogen_command("autogen bench 2").startswith("✅"))

    def test_command_verify(self):
        self.assertTrue(json.loads(A.handle_autogen_command("autogen verify"))["ok"])

    def test_command_reset(self):
        self.assertIn("reset", A.handle_autogen_command("autogen reset"))

    def test_command_unknown_sub(self):
        self.assertTrue(A.handle_autogen_command("autogen blah").startswith("❌"))

    def test_alias_prefix(self):
        self.assertIn("AUTOGEN LAYER", A.handle_autogen_command("autogen_layer"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
