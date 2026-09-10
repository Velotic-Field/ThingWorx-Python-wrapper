"""
Compatibility shim for tooling that still invokes setup.py directly.
All real configuration lives in pyproject.toml (PEP 621).
"""
from setuptools import setup

setup()
