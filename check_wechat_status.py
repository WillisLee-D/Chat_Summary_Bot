"""检查微信状态"""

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

def check_wechat_status():
    """检查微信状态"""
    print("=" * 60)
    print("检查微信状态")
    print("=" * 60)

    print(f"微信客户端类型: {settings.WECHAT_CLIENT_TYPE}")
    print(f"热重载: {settings.WECHAT_HOT_RELOAD}")
    print(f"状态存储: {settings.WECHAT_STATUS_STORAGE}")

    # 检查状态文件是否存在
    status_file = settings.WECHAT_STATUS_STORAGE
    if os.path.exists(status_file):
        print(f"\n状态文件存在: {status_file}")
        file_size = os.path.getsize(status_file)
        print(f"文件大小: {file_size} 字节")
    else:
        print(f"\n状态文件不存在: {status_file}")

    # 获取微信客户端状态
    print("\n获取微信客户端状态...")
    status = wechat_client.get_status()

    print(f"\n微信客户端状态:")
    print(f"  运行状态: {'运行中' if status['is_running'] else '已停止'}")
    print(f"  登录状态: {'已登录' if status['is_logged_in'] else '未登录'}")
    print(f"  处理器数量: {status['handler_count']}")
    print(f"  客户端类型: {status['client_type']}")

    if status['is_logged_in']:
        print("\n[INFO] 微信已登录")
        print("尝试获取群组列表...")

        try:
            groups = wechat_client.get_group_list()
            print(f"找到 {len(groups)} 个群组")

            if groups:
                for i, group in enumerate(groups):
                    print(f"  {i+1}. {group['name']}")
            else:
                print("  [WARNING] 未找到群组")

        except Exception as e:
            print(f"  获取群组列表失败: {e}")
    else:
        print("\n[INFO] 微信未登录")

    print("\n" + "=" * 60)
    print("状态检查完成")
    print("=" * 60)

    # 提供建议
    print("\n下一步建议:")
    if status['is_logged_in']:
        print("1. 微信已登录，可以尝试启动机器人")
        print("2. 运行: python run.py bot")
        print("3. 在微信中@机器人发送消息测试")
    else:
        print("1. 需要登录微信")
        print("2. 删除 itchat.pkl 文件后重新登录")
        print("3. 扫描二维码并在手机上确认登录")

if __name__ == "__main__":
    check_wechat_status()