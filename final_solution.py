"""最终解决方案：微信机器人问题修复"""

import sys
import os
import logging
import time

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import settings

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def final_solution():
    """最终解决方案"""
    print("=" * 70)
    print("微信机器人问题最终解决方案")
    print("=" * 70)

    print("\n问题诊断：")
    print("1. 微信未登录或登录状态过期")
    print("2. 需要重新扫描二维码登录")
    print("3. 需要在手机上确认登录")
    print("=" * 70)

    # 步骤1：清理旧状态
    print("\n步骤1：清理旧状态")
    status_file = "itchat.pkl"
    if os.path.exists(status_file):
        os.remove(status_file)
        print(f"[SUCCESS] 已删除旧状态文件: {status_file}")
    else:
        print(f"[INFO] 状态文件不存在: {status_file}")

    # 步骤2：重新登录
    print("\n步骤2：重新登录微信")
    print("重要：请严格按照以下步骤操作：")
    print("1. 扫描二维码")
    print("2. 在手机上点击'登录'")
    print("3. 等待登录成功")
    print("-" * 40)

    try:
        import itchat

        print("正在生成二维码...")
        print("请扫描下面的二维码：")

        # 登录
        itchat.auto_login(
            hotReload=False,
            enableCmdQR=2,
            statusStorageDir="itchat.pkl"
        )

        print("\n[SUCCESS] 微信登录成功!")

        # 步骤3：验证登录
        print("\n步骤3：验证登录状态")
        if itchat.check_login():
            print("[SUCCESS] 登录状态验证成功")

            # 获取群组
            print("\n获取群组信息...")
            chatrooms = itchat.get_chatrooms(update=True)
            print(f"找到 {len(chatrooms)} 个聊天室")

            groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]
            print(f"其中 {len(groups)} 个是群组")

            if groups:
                print("\n[SUCCESS] 群组列表:")
                for i, group in enumerate(groups[:5]):
                    print(f"  {i+1}. {group.get('NickName', '未知')}")
            else:
                print("\n[WARNING] 未找到群组")
                print("可能原因：")
                print("  - 机器人账号不在任何群组中")
                print("  - 需要在微信中发送消息激活群组")

            # 步骤4：启动机器人
            print("\n步骤4：启动机器人")
            print("现在可以启动机器人了：")
            print("  方法1: python run.py bot")
            print("  方法2: python run.py all")

            print("\n测试建议：")
            print("1. 在微信群中@机器人发送消息")
            print("2. 观察控制台是否有日志输出")
            print("3. 检查机器人是否回复")

        else:
            print("[ERROR] 登录状态验证失败")

    except KeyboardInterrupt:
        print("\n\n[INFO] 用户中断")
    except Exception as e:
        print(f"\n[ERROR] 登录失败: {e}")

    print("\n" + "=" * 70)
    print("解决方案执行完成")
    print("=" * 70)

    # 最终建议
    print("\n如果仍然有问题，请尝试：")
    print("1. 确保网络连接正常")
    print("2. 检查微信是否被限制")
    print("3. 重启微信客户端")
    print("4. 使用其他微信账号测试")

if __name__ == "__main__":
    final_solution()