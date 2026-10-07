"""Zoth WebGen foundry: compile a site spec into a search-ready project."""

from foundry.audit import audit_project
from foundry.compile import STACKS, compile_project
from foundry.spec import THEMES, SiteSpec

__all__ = [
    "STACKS",
    "THEMES",
    "SiteSpec",
    "audit_project",
    "compile_project",
]
