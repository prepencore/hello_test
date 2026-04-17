"""Data models for rules and results."""

from .rule import Rule
from .result import Finding, ValidationReport

__all__ = ["Rule", "Finding", "ValidationReport"]
