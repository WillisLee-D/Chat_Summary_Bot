"""完整系统测试"""

import sys
import os
import logging
import time
import threading

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import settings
from src.wechat.client import wechat_client
from src.wechat.message_handler import message_handler

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_full_system():
    """测试完整系统"""
    print("=" * 60)
    print("ITSM微信机器人完整系统测试")
    print("=" * 60)

    print(f"微信客户端类型: {settings.WECHAT_CLIENT_TYPE}")
    print(f"AI服务提供商: {settings.AI_PROVIDER}")
    print(f"ITSM系统: {settings.ITSM_SYSTEM}")

    try:
        # 1. 测试微信客户端启动
        print("\n" + "-" * 40)
        print("1. 测试微信客户端启动")
        print("-" * 40)

        # 获取初始状态
        status = wechat_client.get_status()
        print(f"初始状态:")
        print(f"  运行状态: {'运行中' if status['is_running'] else '已停止'}")
        print(f"  登录状态: {'已登录' if status['is_logged_in'] else '未登录'}")
        print(f"  处理器数量: {status['handler_count']}")

        # 启动微信客户端
        print("\n启动微信客户端...")
        success = wechat_client.start()

        if success:
            print("[SUCCESS] 微信客户端启动成功!")

            # 等待一会儿让线程启动
            time.sleep(2)

            # 获取启动后状态
            status = wechat_client.get_status()
            print(f"\n启动后状态:")
            print(f"  运行状态: {'运行中' if status['is_running'] else '已停止'}")
            print(f"  登录状态: {'已登录' if status['is_logged_in'] else '未登录'}")
            print(f"  处理器数量: {status['handler_count']}")

            # 2. 测试消息处理器
            print("\n" + "-" * 40)
            print("2. 测试消息处理器")
            print("-" * 40)

            print(f"消息处理器实例: {message_handler}")
            print(f"微信客户端消息处理器数量: {len(wechat_client.message_handlers)}")

            if wechat_client.message_handlers:
                print("注册的消息处理器:")
                for name, handler in wechat_client.message_handlers.items():
                    print(f"  - {name}: {handler.__name__ if hasattr(handler, '__name__') else type(handler).__name__}")
            else:
                print("[WARNING] 没有注册的消息处理器!")

            # 3. 测试发送消息功能
            print("\n" + "-" * 40)
            print("3. 测试发送消息功能")
            print("-" * 40)

            # 获取群组列表
            print("获取群组列表...")
            groups = wechat_client.get_group_list()
            print(f"找到 {len(groups)} 个群组")

            if groups:
                # 显示前3个群组
                for i, group in enumerate(groups[:3]):
                    print(f"  {i+1}. {group['name']} (ID: {group['id'][:20]}...)")

                # 测试发送消息到第一个群组
                test_group = groups[0]
                print(f"\n测试发送消息到群组: {test_group['name']}")

                test_message = "🤖 ITSM微信机器人测试消息\n\n这是一条测试消息，用于验证机器人是否正常工作。\n发送时间: " + time.strftime("%Y-%m-%d %H:%M:%S")

                # 注意：实际发送可能需要谨慎，这里先注释掉
                # success = wechat_client.send_message(test_group['id'], test_message, is_group=True)
                # if success:
                #     print("[SUCCESS] 测试消息发送成功!")
                # else:
                #     print("[ERROR] 测试消息发送失败")

                print("[INFO] 消息发送功能已准备好，实际发送已注释")

            else:
                print("[INFO] 未找到群组，可能需要在微信中创建或加入群组")

            # 4. 测试运行一段时间
            print("\n" + "-" * 40)
            print("4. 测试持续运行")
            print("-" * 40)

            print("机器人将持续运行30秒，请尝试在微信中@机器人发送消息...")
            print("测试消息示例:")
            print("  - @机器人 服务器宕机了")
            print("  - @机器人 申请重启数据库")
            print("  - @机器人 网络连接有问题")

            for i in range(30, 0, -1):
                print(f"\r剩余运行时间: {i}秒", end="", flush=True)
                time.sleep(1)

            print("\n[INFO] 运行测试完成")

            # 5. 停止机器人
            print("\n" + "-" * 40)
            print("5. 停止机器人")
            print("-" * 40)

            print("停止微信客户端...")
            wechat_client.stop()
            print("[SUCCESS] 微信客户端已停止")

            # 获取最终状态
            status = wechat_client.get_status()
            print(f"\n最终状态:")
            print(f"  运行状态: {'运行中' if status['is_running'] else '已停止'}")
            print(f"  登录状态: {'已登录' if status['is_logged_in'] else '未登录'}")

        else:
            print("[ERROR] 微信客户端启动失败")

    except KeyboardInterrupt:
        print("\n\n[INFO] 用户中断测试")
        wechat_client.stop()
        print("[INFO] 微信客户端已停止")

    except Exception as e:
        print(f"\n[ERROR] 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

        # 确保停止客户端
        try:
            wechat_client.stop()
        except:
            pass

    print("\n" + "=" * 60)
    print("完整系统测试完成")
    print("=" * 60)

    # 提供使用建议
    print("\n" + "=" * 60)
    print("使用建议:")
    print("=" * 60)
    print("1. 确保微信已登录并保持在线")
    print("2. 检查配置文件 (.env):")
    print("   - WECHAT_HOT_RELOAD=True (启用热重载)")
    print("   - WECHAT_STATUS_STORAGE='itchat.pkl' (状态存储文件)")
    print("3. 运行命令:")
    print("   python run.py bot    # 只运行微信机器人")
    print("   python run.py all    # 运行所有组件")
    print("4. 在微信中@机器人发送消息测试")
    print("5. 查看日志文件了解运行状态")

if __name__ == "__main__":
    test_full_system()