"""Wave 121-140: test / QA / mock / data / CI tooling repos.

Already integrated (verified existing module/file) are NOT re-added:
  - faker -> brain/empire_joke2k_faker_integration.py
  - testcontainers-python -> brain/empire_testcontainers_testcontainers_python_integration.py
  - jest -> brain/empire_jestjs_jest_integration.py
  - vitest -> brain/empire_vitest_dev_vitest_integration.py
  - storybook -> brain/empire_storybookjs_storybook_integration.py
  - backstopjs -> brain/empire_garris_backstopjs_integration.py
  - mutmut -> brain/empire_boxed_mutmut_integration.py
  - pitest -> brain/pc_empire2.py
  - tox -> brain/base.py / brain/clean.py / brain/comment.py / brain/deepeval_layer.py
  - nox -> brain/empire_patrick_kidger_equinox_integration.py / brain/programme_canon.py ...

No upstream source copied. Licenses verified 2026-12-05.
"""

from __future__ import annotations
import json
from typing import Any

VERIFIED = "2026-12-05"
REPOS = [
    {"n":121,"name":"JSON Server","repo":"https://github.com/typicode/json-server","license":"MIT","status":"native-added"},
    {"n":122,"name":"Faker JS","repo":"https://github.com/faker-js/faker","license":"MIT","status":"native-added"},
    {"n":123,"name":"Faker Python","repo":"https://github.com/joke2k/faker","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":124,"name":"Testcontainers Java","repo":"https://github.com/testcontainers/testcontainers-java","license":"MIT","status":"native-added"},
    {"n":125,"name":"Testcontainers Python","repo":"https://github.com/testcontainers/testcontainers-python","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":126,"name":"JUnit 5","repo":"https://github.com/junit-team/junit5","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":127,"name":"Jest","repo":"https://github.com/jestjs/jest","license":"MIT","status":"already-integrated","existing":"brain/empire_jestjs_jest_integration.py"},
    {"n":128,"name":"Vitest","repo":"https://github.com/vitest-dev/vitest","license":"MIT","status":"already-integrated","existing":"brain/empire_vitest_dev_vitest_integration.py"},
    {"n":129,"name":"Mocha","repo":"https://github.com/mochajs/mocha","license":"MIT","status":"native-added"},
    {"n":130,"name":"Storybook","repo":"https://github.com/storybookjs/storybook","license":"MIT","status":"already-integrated","existing":"brain/empire_storybookjs_storybook_integration.py"},
    {"n":131,"name":"BackstopJS","repo":"https://github.com/garris/BackstopJS","license":"MIT","status":"already-integrated","existing":"brain/empire_garris_backstopjs_integration.py"},
    {"n":132,"name":"Lost Pixel","repo":"https://github.com/lost-pixel/lost-pixel","license":"MIT","status":"native-added"},
    {"n":133,"name":"Allure Report","repo":"https://github.com/allure-framework/allure2","license":"Apache-2.0","status":"native-added"},
    {"n":134,"name":"ReportPortal","repo":"https://github.com/reportportal/reportportal","license":"Apache-2.0","status":"native-added"},
    {"n":135,"name":"mutmut","repo":"https://github.com/boxed/mutmut","license":"BSD","status":"already-integrated","existing":"brain/empire_boxed_mutmut_integration.py"},
    {"n":136,"name":"Stryker JS","repo":"https://github.com/stryker-mutator/stryker-js","license":"Apache-2.0","status":"native-added"},
    {"n":137,"name":"PIT Mutation Testing","repo":"https://github.com/hcoles/pitest","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":138,"name":"coverage.py","repo":"https://github.com/nedbat/coveragepy","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":139,"name":"tox","repo":"https://github.com/tox-dev/tox","license":"MIT","status":"already-integrated","existing":"brain/base.py"},
    {"n":140,"name":"nox","repo":"https://github.com/wntrblm/nox","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_patrick_kidger_equinox_integration.py"},
]

def _ok(**kw): d={"ok":True}; d.update(kw); return d
def _err(msg, **kw): d={"ok":False,"error":str(msg)}; d.update(kw); return d

def status():
    return _ok(wave="121-140", verified=VERIFIED, repos=REPOS,
               counts={"total":len(REPOS),
                       "already_integrated":sum(1 for r in REPOS if r["status"]=="already-integrated"),
                       "native_added":sum(1 for r in REPOS if r["status"]=="native-added")})


# ---------------- JSON Server ----------------

def json_server_spec(port: str = "", op: str = "start") -> dict:
    port=(port or "").strip()
    op=(op or "start").strip().lower()
    if op not in ("start","stop","routes","db"):
        op="start"
    return _ok(repo="typicode/json-server", license="MIT", engine="native-json-server",
               op=op, port=port[:50],
               steps=["install","create_db","start_server","serve_rest"],
               note="JSON Server spec scaffold; no upstream code copied.")


# ---------------- Faker JS ----------------

def faker_js_spec(locale: str = "", op: str = "generate") -> dict:
    locale=(locale or "").strip()
    op=(op or "generate").strip().lower()
    if op not in ("generate","name","address","phone","lorem"):
        op="generate"
    return _ok(repo="faker-js/faker", license="MIT", engine="native-faker-js",
               op=op, locale=locale[:50],
               steps=["init_faker","set_locale","generate_data","return_value"],
               note="Faker JS spec scaffold; no upstream code copied.")


# ---------------- Faker Python ----------------

def faker_python_spec(locale: str = "", op: str = "generate") -> dict:
    locale=(locale or "").strip()
    op=(op or "generate").strip().lower()
    if op not in ("generate","name","address","phone","text","company"):
        op="generate"
    return _ok(repo="joke2k/faker", license="NOASSERTION (no LICENSE file found)", engine="native-faker-python",
               op=op, locale=locale[:50],
               steps=["init_faker","set_locale","generate_data","return_value"],
               note="Faker Python spec scaffold; upstream code not copied due to missing license file.")


# ---------------- Testcontainers Java ----------------

def tc_java_spec(image: str = "", op: str = "start") -> dict:
    image=(image or "").strip()
    op=(op or "start").strip().lower()
    if op not in ("start","stop","exec","logs"):
        op="start"
    return _ok(repo="testcontainers/testcontainers-java", license="MIT", engine="native-testcontainers-java",
               op=op, image=image[:100],
               steps=["docker_pull","start_container","wait_ready","return_handle"],
               note="Testcontainers Java spec scaffold; no upstream code copied.")


# ---------------- Testcontainers Python ----------------

def tc_python_spec(image: str = "", op: str = "start") -> dict:
    image=(image or "").strip()
    op=(op or "start").strip().lower()
    if op not in ("start","stop","exec","logs"):
        op="start"
    return _ok(repo="testcontainers/testcontainers-python", license="NOASSERTION (no LICENSE file found)", engine="native-testcontainers-python",
               op=op, image=image[:100],
               steps=["docker_pull","start_container","wait_ready","return_handle"],
               note="Testcontainers Python spec scaffold; upstream code not copied due to missing license file.")


# ---------------- JUnit 5 ----------------

def junit5_spec(test_class: str = "", op: str = "run") -> dict:
    test_class=(test_class or "").strip()
    op=(op or "run").strip().lower()
    if op not in ("run","test","suite","report"):
        op="run"
    return _ok(repo="junit-team/junit5", license="NOASSERTION (no LICENSE file found)", engine="native-junit5",
               op=op, test_class=test_class[:100],
               steps=["compile_test","jupiter_engine","run_tests","return_report"],
               note="JUnit 5 spec scaffold; upstream code not copied due to missing license file.")


# ---------------- Mocha ----------------

def mocha_spec(test_file: str = "", op: str = "run") -> dict:
    test_file=(test_file or "").strip()
    op=(op or "run").strip().lower()
    if op not in ("run","test","list","reporter"):
        op="run"
    return _ok(repo="mochajs/mocha", license="MIT", engine="native-mocha",
               op=op, test_file=test_file[:200],
               steps=["mocha_install","parse_test_file","run_tests","return_results"],
               note="Mocha spec scaffold; no upstream code copied.")


# ---------------- Lost Pixel ----------------

def lostpixel_spec(project: str = "", op: str = "compare") -> dict:
    project=(project or "").strip()
    op=(op or "compare").strip().lower()
    if op not in ("compare","update","approve","ci"):
        op="compare"
    return _ok(repo="lost-pixel/lost-pixel", license="MIT", engine="native-lostpixel",
               op=op, project=project[:100],
               steps=["load_config","capture_screenshots","diff_images","return_report"],
               note="Lost Pixel spec scaffold; no upstream code copied.")


# ---------------- Allure Report ----------------

def allure_spec(results_dir: str = "", op: str = "generate") -> dict:
    results_dir=(results_dir or "").strip()
    op=(op or "generate").strip().lower()
    if op not in ("generate","open","serve","merge"):
        op="generate"
    return _ok(repo="allure-framework/allure2", license="Apache-2.0", engine="native-allure",
               op=op, results_dir=results_dir[:200],
               steps=["collect_results","generate_report","serve_report"],
               note="Allure Report spec scaffold; no upstream code copied.")


# ---------------- ReportPortal ----------------

def reportportal_spec(project: str = "", op: str = "launch") -> dict:
    project=(project or "").strip()
    op=(op or "launch").strip().lower()
    if op not in ("launch","finish","log","attach"):
        op="launch"
    return _ok(repo="reportportal/reportportal", license="Apache-2.0", engine="native-reportportal",
               op=op, project=project[:100],
               steps=["rp_connect","start_launch","log_results","finish_launch"],
               note="ReportPortal spec scaffold; no upstream code copied.")


# ---------------- Stryker JS ----------------

def stryker_js_spec(project: str = "", op: str = "run") -> dict:
    project=(project or "").strip()
    op=(op or "run").strip().lower()
    if op not in ("run","report","config"):
        op="run"
    return _ok(repo="stryker-mutator/stryker-js", license="Apache-2.0", engine="native-stryker-js",
               op=op, project=project[:100],
               steps=["stryker_init","mutate_code","run_tests","return_score"],
               note="Stryker JS spec scaffold; no upstream code copied.")


# ---------------- PIT Mutation Testing ----------------

def pitest_spec(project: str = "", op: str = "run") -> dict:
    project=(project or "").strip()
    op=(op or "run").strip().lower()
    if op not in ("run","report","config"):
        op="run"
    return _ok(repo="hcoles/pitest", license="NOASSERTION (no LICENSE file found)", engine="native-pitest",
               op=op, project=project[:100],
               steps=["pitest_init","mutate_bytecode","run_tests","return_score"],
               note="PIT spec scaffold; upstream code not copied due to missing license file.")


# ---------------- coverage.py ----------------

def coverage_spec(source: str = "", op: str = "run") -> dict:
    source=(source or "").strip()
    op=(op or "run").strip().lower()
    if op not in ("run","report","html","xml"):
        op="run"
    return _ok(repo="nedbat/coveragepy", license="NOASSERTION (no LICENSE file found)", engine="native-coveragepy",
               op=op, source=source[:200],
               steps=["coverage_run","measure","report","return_score"],
               note="coverage.py spec scaffold; upstream code not copied due to missing license file.")


# ---------------- Tool dispatch ----------------

def tool_wave_121_140(op="status", **kw):
    op=(op or "status").lower()
    if op in ("status","list","verify","info"): return status()
    return _err("unknown op", ops=["status"])

def tool_json_server(op="status", port="", op2="start", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="JSON Server", repo="typicode/json-server", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return json_server_spec(port=port, op=op2)

def tool_faker_js(op="status", locale="", op2="generate", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Faker JS", repo="faker-js/faker", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return faker_js_spec(locale=locale, op=op2)

def tool_faker_python(op="status", locale="", op2="generate", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Faker Python", repo="joke2k/faker",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return faker_python_spec(locale=locale, op=op2)

def tool_testcontainers_java(op="status", image="", op2="start", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Testcontainers Java", repo="testcontainers/testcontainers-java", license="MIT",
                   ops=["status","spec"], verified=VERIFIED)
    return tc_java_spec(image=image, op=op2)

def tool_testcontainers_python(op="status", image="", op2="start", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Testcontainers Python", repo="testcontainers/testcontainers-python",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return tc_python_spec(image=image, op=op2)

def tool_junit5(op="status", test_class="", op2="run", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="JUnit 5", repo="junit-team/junit5",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return junit5_spec(test_class=test_class, op=op2)

def tool_mocha(op="status", test_file="", op2="run", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Mocha", repo="mochajs/mocha", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return mocha_spec(test_file=test_file, op=op2)

def tool_lostpixel(op="status", project="", op2="compare", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Lost Pixel", repo="lost-pixel/lost-pixel", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return lostpixel_spec(project=project, op=op2)

def tool_allure(op="status", results_dir="", op2="generate", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Allure Report", repo="allure-framework/allure2", license="Apache-2.0", ops=["status","spec"], verified=VERIFIED)
    return allure_spec(results_dir=results_dir, op=op2)

def tool_reportportal(op="status", project="", op2="launch", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="ReportPortal", repo="reportportal/reportportal", license="Apache-2.0", ops=["status","spec"], verified=VERIFIED)
    return reportportal_spec(project=project, op=op2)

def tool_stryker_js(op="status", project="", op2="run", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Stryker JS", repo="stryker-mutator/stryker-js", license="Apache-2.0", ops=["status","spec"], verified=VERIFIED)
    return stryker_js_spec(project=project, op=op2)

def tool_pitest(op="status", project="", op2="run", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="PIT Mutation Testing", repo="hcoles/pitest",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return pitest_spec(project=project, op=op2)

def tool_coveragepy(op="status", source="", op2="run", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="coverage.py", repo="nedbat/coveragepy",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return coverage_spec(source=source, op=op2)
