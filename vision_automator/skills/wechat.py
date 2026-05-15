"""
示例：微信Skill
"""
from .base import Skill, register_skill
from ..core.utils import human_delay


@register_skill("wechat_send")
class WechatSendSkill(Skill):
    """发送微信消息"""
    name = "wechat_send"
    description = "给指定联系人发送消息"
    version = "1.0.0"

    def execute(self, contact: str, message: str) -> bool:
        """
        执行发送消息

        参数:
            contact: 联系人名称
            message: 消息内容
        """
        print(f"给 {contact} 发送: {message}")

        # 点击搜索框 - 需要模板或OCR
        if self.bot.ocr:
            self.bot.click_text("搜索")
        human_delay(0.5, 1.0)

        # 输入联系人
        self.bot.type_text(contact)
        human_delay(0.5, 1.0)

        # 点击联系人
        if self.bot.ocr:
            self.bot.click_text(contact)
        human_delay(0.5, 1.0)

        # 输入消息
        self.bot.type_text(message)
        human_delay(0.3, 0.5)

        # 发送
        self.bot.press_key("enter")

        return True
