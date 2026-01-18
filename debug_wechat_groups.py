"""调试微信群组问题"""

import sys
import os
import logging
import time

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import settings
from src.wechat.client import wechat_client

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,  # 使用DEBUG级别查看更多信息
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def debug_wechat_groups():
    """调试微信群组问题"""
    print("=" * 60)
    print("调试微信群组问题")
    print("=" * 60)

    print(f"微信客户端类型: {settings.WECHAT_CLIENT_TYPE}")
    print(f"热重载: {settings.WECHAT_HOT_RELOAD}")
    print(f"状态存储: {settings.WECHAT_STATUS_STORAGE}")

    try:
        # 1. 先退出登录（清除旧状态）
        print("\n1. 清除旧登录状态...")
        try:
            wechat_client.logout()
            print("[INFO] 已退出登录")
        except:
            print("[INFO] 无需退出登录")

        # 删除状态存储文件
        status_file = settings.WECHAT_STATUS_STORAGE
        if os.path.exists(status_file):
            os.remove(status_file)
            print(f"[INFO] 已删除状态文件: {status_file}")

        # 2. 重新登录
        print("\n2. 重新登录微信...")
        success = wechat_client.login()

        if not success:
            print("[ERROR] 微信登录失败")
            return

        print("[SUCCESS] 微信登录成功!")

        # 3. 启动客户端
        print("\n3. 启动微信客户端...")
        success = wechat_client.start()
        if not success:
            print("[ERROR] 启动微信客户端失败")
            return

        print("[SUCCESS] 微信客户端已启动")

        # 等待一会儿让itchat初始化
        print("\n等待5秒让itchat初始化...")
        time.sleep(5)

        # 4. 测试获取群组列表的多种方法
        print("\n4. 测试获取群组列表...")

        # 方法1: 使用wechat_client.get_group_list()
        print("\n方法1: 使用wechat_client.get_group_list()")
        groups = wechat_client.get_group_list()
        print(f"找到 {len(groups)} 个群组")

        if groups:
            for i, group in enumerate(groups):
                print(f"  {i+1}. {group['name']} (ID: {group['id'][:30]}...)")
        else:
            print("  [WARNING] 未找到群组")

        # 方法2: 直接使用itchat API
        print("\n方法2: 直接使用itchat API")
        try:
            import itchat
            chatrooms = itchat.get_chatrooms()
            print(f"itchat.get_chatrooms() 返回: {len(chatrooms)} 个聊天室")

            if chatrooms:
                for i, room in enumerate(chatrooms[:5]):  # 只显示前5个
                    print(f"  {i+1}. {room.get('NickName', '未知')} (UserName: {room.get('UserName', '未知')[:30]}...)")

                # 显示所有群组的详细信息
                print("\n所有群组详细信息:")
                for i, room in enumerate(chatrooms):
                    print(f"\n群组 {i+1}:")
                    print(f"  昵称: {room.get('NickName', '未知')}")
                    print(f"  用户名: {room.get('UserName', '未知')}")
                    print(f"  备注名: {room.get('RemarkName', '无')}")
                    print(f"  成员数量: {len(room.get('MemberList', []))}")

                    # 检查是否是群组
                    if '@@' in room.get('UserName', ''):
                        print(f"  类型: 群组")
                    else:
                        print(f"  类型: 个人/公众号")
            else:
                print("  [WARNING] itchat未返回任何聊天室")

        except Exception as e:
            print(f"  [ERROR] 使用itchat API失败: {e}")

        # 方法3: 更新群组列表
        print("\n方法3: 更新群组列表...")
        try:
            import itchat
            print("调用itchat.get_chatrooms(update=True)...")
            chatrooms = itchat.get_chatrooms(update=True)
            print(f"更新后找到 {len(chatrooms)} 个聊天室")

            if chatrooms:
                # 过滤出群组（UserName以@@开头）
                group_chatrooms = [r for r in chatrooms if '@@' in r.get('UserName', '')]
                print(f"其中 {len(group_chatrooms)} 个是群组")

                for i, room in enumerate(group_chatrooms[:10]):  # 只显示前10个
                    print(f"  {i+1}. {room.get('NickName', '未知')}")
            else:
                print("  [WARNING] 更新后仍未找到聊天室")

        except Exception as e:
            print(f"  [ERROR] 更新群组列表失败: {e}")

        # 5. 检查微信客户端状态
        print("\n5. 微信客户端状态检查:")
        status = wechat_client.get_status()
        print(f"  运行状态: {'运行中' if status['is_running'] else '已停止'}")
        print(f"  登录状态: {'已登录' if status['is_logged_in'] else '未登录'}")
        print(f"  处理器数量: {status['handler_count']}")

        # 6. 测试消息接收
        print("\n6. 测试消息接收...")
        print("请尝试在微信中做以下操作:")
        print("  1. 在群组中@机器人发送消息")
        print("  2. 给机器人发送私聊消息")
        print("  3. 观察控制台是否有日志输出")

        print("\n等待30秒接收消息...")
        for i in range(30, 0, -1):
            print(f"\r剩余等待时间: {i}秒", end="", flush=True)
            time.sleep(1)

        print("\n\n[INFO] 等待结束")

        # 7. 停止客户端
        print("\n7. 停止微信客户端...")
        wechat_client.stop()
        print("[SUCCESS] 微信客户端已停止")

    except KeyboardInterrupt:
        print("\n\n[INFO] 用户中断调试")
        wechat_client.stop()
        print("[INFO] 微信客户端已停止")

    except Exception as e:
        print(f"\n[ERROR] 调试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

        # 确保停止客户端
        try:
            wechat_client.stop()
        except:
            pass

    print("\n" + "=" * 60)
    print("调试完成")
    print("=" * 60)

    # 提供建议
    print("\n" + "=" * 60)
    print("问题排查建议:")
    print("=" * 60)
    print("1. 确保微信已登录并保持在线")
    print("2. 检查机器人是否在群组中:")
    print("   - 在微信中查看群组成员列表")
    print("   - 确保机器人账号在群组中")
    print("3. 如果仍然找不到群组，尝试:")
    print("   - 删除 itchat.pkl 文件后重新登录")
    print("   - 在微信中发送消息激活群组")
    print("   - 重启微信客户端")
    print("4. 测试消息接收:")
    print("   - 在群组中@机器人发送'测试'")
    print("   - 观察控制台是否有'处理消息'日志")

if __name__ == "__main__":
    debug_wechat_groups()