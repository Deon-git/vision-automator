"""
Skill注册器 - 管理所有可用的Skill
"""
from typing import Dict, Type, Optional, List
from .base import Skill


_skills: Dict[str, Type[Skill]] = {}


def register_skill(name: Optional[str] = None):
    """
    装饰器：注册一个Skill

    用法:
        @register_skill("my_skill")
        class MySkill(Skill):
            ...
    """
    def decorator(cls: Type[Skill]) -> Type[Skill]:
        skill_name = name or cls.name or cls.__name__
        _skills[skill_name.lower()] = cls
        return cls
    return decorator


def get_skill(name: str) -> Optional[Type[Skill]]:
    """获取指定的Skill类"""
    return _skills.get(name.lower())


def list_skills() -> List[Dict[str, str]]:
    """列出所有已注册的Skill"""
    return [
        {
            "name": name,
            "description": getattr(skill, "description", ""),
            "version": getattr(skill, "version", "1.0.0")
        }
        for name, skill in _skills.items()
    ]
