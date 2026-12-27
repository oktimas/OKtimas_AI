"""OKTIMAS test package.

Ye file zaroori hai: `site-packages` me ek doosra `tests` package hai
(third-party dependency ka). Bina is `__init__.py` ke local `tests/` sirf
namespace package banta hai, aur regular package us ko shadow kar deta hai —
jis se `verify.py` ke resilience tests load hi nahi hote the
(`ModuleNotFoundError: No module named 'tests.test_core_resilience'`, 2026-12-19).
"""
