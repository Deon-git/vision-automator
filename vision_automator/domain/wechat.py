"""
微信领域实现
"""
from .base import DomainBase
from ..actions.base import ActionResult
from ..actions import wechat as wechat_actions


class WechatDomain(DomainBase):
    """微信领域 - 封装所有微信相关操作"""
    name = "wechat"
    window_title = "微信"

    def search_contact(self, keyword: str) -> ActionResult:
        ctx = self.make_context()
        return wechat_actions.search_contact(ctx, keyword)

    def open_chat(self, contact: str) -> ActionResult:
        ctx = self.make_context()
        return wechat_actions.open_chat_with_contact(ctx, contact)

    def send_message(self, contact: str, message: str) -> ActionResult:
        ctx = self.make_context()
        return wechat_actions.send_message(ctx, contact, message)

    def read_messages(self, count: int = 5) -> ActionResult:
        ctx = self.make_context()
        return wechat_actions.read_chat_messages(ctx, count)

    def get_last_message(self) -> ActionResult:
        ctx = self.make_context()
        return wechat_actions.get_last_message(ctx)

    def get_current_contact(self) -> ActionResult:
        ctx = self.make_context()
        return wechat_actions.get_current_contact(ctx)

    def reply(self, message: str) -> ActionResult:
        ctx = self.make_context()
        return wechat_actions.reply(ctx, message)

    def is_chat_open(self, contact: str) -> ActionResult:
        ctx = self.make_context()
        return wechat_actions.is_chat_open(ctx, contact)

    def list_contacts(self) -> ActionResult:
        ctx = self.make_context()
        return wechat_actions.list_visible_contacts(ctx)
