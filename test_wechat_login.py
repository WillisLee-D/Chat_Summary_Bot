"""测试微信登录功能"""

import sys
import os
import logging

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import settings
from src.wechat.client import wechat_client

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_wechat_login():
    """测试微信登录"""
    print("=" * 50)
    print("测试微信登录功能")
    print("=" * 50)

    print(f"微信客户端类型: {settings.WECHAT_CLIENT_TYPE}")
    print(f"热重载: {settings.WECHAT_HOT_RELOAD}")
    print(f"状态存储: {settings.WECHAT_STATUS_STORAGE}")

    try:
        # 尝试登录
        print("\n尝试登录微信...")
        success = wechat_client.login()

        if success:
            print("[SUCCESS] 微信登录成功!")

            # 获取状态
            status = wechat_client.get_status()
            print(f"\n微信客户端状态:")
            print(f"  运行状态: {'运行中' if status['is_running'] else '已停止'}")
            print(f"  登录状态: {'已登录' if status['is_logged_in'] else '未登录'}")
            print(f"  处理器数量: {status['handler_count']}")
            print(f"  客户端类型: {status['client_type']}")

            # 测试获取群组列表
            print("\n测试获取群组列表...")
            groups = wechat_client.get_group_list()
            print(f"找到 {len(groups)} 个群组")
            for group in groups[:5]:  # 只显示前5个
                print(f"  - {group['name']}")
            if len(groups) > 5:
                print(f"  ... 还有 {len(groups) - 5} 个群组")

            # 退出登录
            print("\n退出登录...")
            wechat_client.logout()
            print("[SUCCESS] 退出登录成功")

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
    test_wechat_login()