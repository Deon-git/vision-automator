"""
领域模块 - 各软件领域的注册和访问
"""
from .base import DomainBase
from .wechat import WechatDomain

# 领域注册表
_domains = {}
_instances = {}


def register_domain(domain_cls):
    """注册一个领域类"""
    _domains[domain_cls.name] = domain_cls


def get_domain(name: str, automator=None):
    """获取领域实例"""
    if name in _instances:
        return _instances[name]
    if name in _domains:
        if automator:
            inst = _domains[name](automator)
            _instances[name] = inst
            return inst
        return None
    return None


def list_domains() -> list:
    """列出所有已注册领域"""
    return sorted(_domains.keys())


# 注册内置领域
register_domain(WechatDomain)

__all__ = ["DomainBase", "WechatDomain", "get_domain", "list_domains", "register_domain"]
