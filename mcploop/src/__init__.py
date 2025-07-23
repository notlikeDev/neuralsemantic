"""MCPLoop - Claude Code CLI automation with Neural Semantic optimization"""

__version__ = "1.0.0"
__author__ = "MCPLoop Team"

from .context_manager import ContextManager
from .session import SessionManager
from .git_analyzer import GitAnalyzer

__all__ = ["ContextManager", "SessionManager", "GitAnalyzer"]