"""测试消息处理器注册"""

import sys
import os
import logging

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

def test_message_handler():
    """测试消息处理器"""
    print("=" * 50)
    print("测试消息处理器注册")
    print("=" * 50)

    print(f"微信客户端类型: {settings.WECHAT_CLIENT_TYPE}")

    try:
        # 获取初始状态
        status = wechat_client.get_status()
        print(f"\n初始状态:")
        print(f"  运行状态: {'运行中' if status['is_running'] else '已停止'}")
        print(f"  登录状态: {'已登录' if status['is_logged_in'] else '未登录'}")
        print(f"  处理器数量: {status['handler_count']}")

        # 尝试登录
        print("\n尝试登录微信...")
        success = wechat_client.login()

        if success:
            print("[SUCCESS] 微信登录成功!")

            # 获取登录后状态
            status = wechat_client.get_status()
            print(f"\n登录后状态:")
            print(f"  运行状态: {'运行中' if status['is_running'] else '已停止'}")
            print(f"  登录状态: {'已登录' if status['is_logged_in'] else '未登录'}")
            print(f"  处理器数量: {status['handler_count']}")

            # 检查消息处理器实例
            print(f"\n消息处理器实例: {message_handler}")
            print(f"消息处理器类型: {type(message_handler)}")

            # 检查微信客户端的消息处理器字典
            print(f"\n微信客户端消息处理器: {wechat_client.message_handlers}")
            print(f"消息处理器数量: {len(wechat_client.message_handlers)}")

            if wechat_client.message_handlers:
                print("注册的消息处理器:")
                for name, handler in wechat_client.message_handlers.items():
                    print(f"  - {name}: {handler}")
            else:
                print("[WARNING] 没有注册的消息处理器!")

        else:
            print("[ERROR] 微信登录失败")

    except Exception as e:
        print(f"[ERROR] 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)

if __name__ == "__main__":
    test_message_handler()