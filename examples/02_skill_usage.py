"""
示例2：使用Skill
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vision_automator import Automator
from vision_automator.skills import get_skill, list_skills, SkillContext


def main():
    print("Skill使用示例")
    print("=" * 50)

    # 列出所有可用的Skill
    print("\n1. 列出所有Skill:")
    skills = list_skills()
    if not skills:
        print("   没有注册的Skill")
    else:
        for s in skills:
            print(f"   - {s['name']}: {s['description']} (v{s['version']})")

    # 获取并使用Skill
    print("\n2. 使用Skill:")
    skill_cls = get_skill("wechat_send")
    if skill_cls:
        print(f"   找到Skill: {skill_cls.name}")

        # 初始化
        bot = Automator(window_title="微信")
        ctx = SkillContext(bot)
        skill = skill_cls(ctx)

        # 执行（注释掉避免实际操作）
        print("   准备执行...")
        # skill.execute(contact="文件传输助手", message="这是测试消息")
    else:
        print("   未找到Skill")


if __name__ == "__main__":
    # 导入示例Skill
    from vision_automator.skills import wechat
    main()
