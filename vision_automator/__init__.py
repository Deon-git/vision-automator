"""
Vision Automator - 纯视觉自动化框架
模块化 · 低耦合
"""
from .automator import Automator
from . import core
from . import actions
from . import domain
from . import extension
from . import agents

__version__ = "2.1.0"
__all__ = ["Automator", "core", "actions", "domain", "extension", "agents"]
