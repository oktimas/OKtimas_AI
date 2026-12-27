# -*- coding: utf-8 -*-
"""Artemis — Batch 14, repo #599 (ls1intum/Artemis).

Upstream: https://github.com/ls1intum/Artemis  ·  License: **MIT**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `config/openapi/openapi.yaml` (inside the clone) —
247 endpoints me se 24 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **none**
Base URL: spec ke `servers` se -> `http://localhost:8080`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/ls1intum/Artemis"
LICENSE = "MIT"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\ls1intum__artemis"
SPEC_EVIDENCE = "config/openapi/openapi.yaml"

SERVICE = {
    "name": "artemis",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "none",
    "base_url": "http://localhost:8080",
    "endpoints": {
        "get_api_tutorialgroup_courses_courseid_tutorial_": {"method": "GET", "path": "/api/tutorialgroup/courses/{courseId}/tutorial-groups/{tutorialGroupId}"},
        "get_api_tutorialgroup_courses_courseid_tutorial__2": {"method": "GET", "path": "/api/tutorialgroup/courses/{courseId}/tutorial-groups-configurations/{tutorialGroupsConfigurationId}/tutorial-free-periods/{tutorialFreePeriodId}"},
        "get_api_quiz_leaderboard_settings": {"method": "GET", "path": "/api/quiz/leaderboard-settings"},
        "get_api_lecture_lectures": {"method": "GET", "path": "/api/lecture/lectures"},
        "get_api_lecture_lectures_lectureid_attachment_vi": {"method": "GET", "path": "/api/lecture/lectures/{lectureId}/attachment-video-units/{attachmentVideoUnitId}"},
        "get_api_hyperion_courses_courseid_quiz_question_": {"method": "GET", "path": "/api/hyperion/courses/{courseId}/quiz-question-pool/settings"},
        "get_api_assessment_courses_courseid_grading_scal": {"method": "GET", "path": "/api/assessment/courses/{courseId}/grading-scale"},
        "get_api_assessment_courses_courseid_exams_examid": {"method": "GET", "path": "/api/assessment/courses/{courseId}/exams/{examId}/grading-scale"},
        "get_api_tutorialgroup_courses_courseid_tutorial__3": {"method": "GET", "path": "/api/tutorialgroup/courses/{courseId}/tutorial-groups"},
        "get_api_tutorialgroup_courses_courseid_tutorial__4": {"method": "GET", "path": "/api/tutorialgroup/courses/{courseId}/tutorial-groups-configurations"},
        "get_api_quiz_courses_courseid_quiz_exercises": {"method": "GET", "path": "/api/quiz/courses/{courseId}/quiz-exercises"},
        "get_api_lecture_lectures_lectureid_exercise_unit": {"method": "GET", "path": "/api/lecture/lectures/{lectureId}/exercise-units"},
        "get_api_lecture_lecture_units_lectureunitid_tuml": {"method": "GET", "path": "/api/lecture/lecture-units/{lectureUnitId}/tumlive-upload"},
        "get_api_lecture_courses_courseid_lectures": {"method": "GET", "path": "/api/lecture/courses/{courseId}/lectures"},
        "get_api_assessment_courses_courseid_presentation": {"method": "GET", "path": "/api/assessment/courses/{courseId}/presentation-assessments"},
        "get_api_assessment_courses_courseid_exams_examid_2": {"method": "GET", "path": "/api/assessment/courses/{courseId}/exams/{examId}/bonuses"},
        "get_api_assessment_complaints": {"method": "GET", "path": "/api/assessment/complaints"},
        "get_api_tutorialgroup_tutorial_groups_tutorialgr": {"method": "GET", "path": "/api/tutorialgroup/tutorial-groups/{tutorialGroupId}/title"},
        "put_api_tutorialgroup_courses_courseid_tutorial_": {"method": "PUT", "path": "/api/tutorialgroup/courses/{courseId}/tutorial-groups/{tutorialGroupId}", "write": True},
        "delete_api_tutorialgroup_courses_courseid_tutori": {"method": "DELETE", "path": "/api/tutorialgroup/courses/{courseId}/tutorial-groups/{tutorialGroupId}", "write": True},
        "put_api_tutorialgroup_courses_courseid_tutorial__2": {"method": "PUT", "path": "/api/tutorialgroup/courses/{courseId}/tutorial-groups/{tutorialGroupId}/sessions/{sessionId}", "write": True},
        "delete_api_tutorialgroup_courses_courseid_tutori_2": {"method": "DELETE", "path": "/api/tutorialgroup/courses/{courseId}/tutorial-groups/{tutorialGroupId}/sessions/{sessionId}", "write": True},
        "put_api_tutorialgroup_courses_courseid_tutorial__3": {"method": "PUT", "path": "/api/tutorialgroup/courses/{courseId}/tutorial-groups-configurations/{tutorialGroupsConfigurationId}/tutorial-free-periods/{tutorialFreePeriodId}", "write": True},
        "delete_api_tutorialgroup_courses_courseid_tutori_3": {"method": "DELETE", "path": "/api/tutorialgroup/courses/{courseId}/tutorial-groups-configurations/{tutorialGroupsConfigurationId}/tutorial-free-periods/{tutorialFreePeriodId}", "write": True},
    },
}


def info():
    return {"number": 599, "name": "Artemis", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "rest",
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": DOCS, "spec_evidence": SPEC_EVIDENCE,
            "endpoints_from_spec": 24,
            "generated_from": "repo's own OpenAPI spec (2026-12-10)",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("artemis", SERVICE, info=info)
