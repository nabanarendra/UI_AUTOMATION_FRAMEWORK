"""
Core package initializer.

This module exposes the core framework components so they can be
imported cleanly throughout the automation framework.
"""

from .driver_factory import DriverFactory
from .excel_reader import ExcelReader
from .keyword_engine import KeywordEngine

__all__ = [
    "DriverFactory",
    "ExcelReader",
    "KeywordEngine"
]

