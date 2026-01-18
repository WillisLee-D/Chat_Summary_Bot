"""强制刷新微信群组信息"""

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
logger = logging.getLogger(__name__)

def force_refresh_groups():
    """强制刷新微信群组信息"""
    print("=" * 60)
    print("强制刷新微信群组信息")
    print("=" * 60)

    # 1. 删除状态文件
    status_file = settings.WECHAT_STATUS_STORAGE
    if os.path.exists(status_file):
        os.remove(status_file)
        print(f"[INFO] 已删除状态文件: {status_file}")
    else:
        print(f"[INFO] 状态文件不存在: {status_file}")

    # 2. 重新登录并强制获取群组
    print("\n重新登录并强制获取群组信息...")

    try:
        import itchat
        from itchat.content import TEXT

        # 禁用热重载，强制重新登录
        print("禁用热重载，强制重新登录...")
        itchat.auto_login(
            hotReload=False,
            enableCmdQR=2,
            statusStorageDir=settings.WECHAT_STATUS_STORAGE
        )

        print("[SUCCESS] 微信登录成功!")

        # 等待登录完成
        time.sleep(3)

        # 强制更新联系人列表
        print("\n强制更新联系人列表...")
        itchat.get_contact(update=True)

        # 强制更新群组列表
        print("强制更新群组列表...")
        chatrooms = itchat.get_chatrooms(update=True)

        print(f"找到 {len(chatrooms)} 个聊天室")

        if chatrooms:
            # 过滤出群组（UserName以@@开头）
            groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]
            print(f"其中 {len(groups)} 个是群组")

            if groups:
                print("\n群组列表:")
                for i, group in enumerate(groups):
                    print(f"{i+1}. {group.get('NickName', '未知')}")

                    # 显示群组ID（前30个字符）
                    group_id = group.get('UserName', '')
                    print(f"   ID: {group_id[:30]}...")

                    # 显示成员数量
                    members = group.get('MemberList', [])
                    print(f"   成员数: {len(members)}")

                    # 显示前3个成员
                    if members:
                        print(f"   前3个成员:")
                        for j, member in enumerate(members[:3]):
                            print(f"     - {member.get('NickName', '未知')}")
                    print()
            else:
                print("[WARNING] 未找到任何群组")
                print("\n建议:")
                print("1. 确保机器人账号已在微信群组中")
                print("2. 在微信中发送消息激活群组")
                print("3. 重启微信后重试")
        else:
            print("[WARNING] 未找到任何聊天室")

        # 测试消息接收
        print("\n测试消息接收...")
        print("请尝试在微信中:")
        print("1. 在任意群组中@机器人发送消息")
        print("2. 给机器人发送私聊消息")

        # 注册消息处理器
        @itchat.msg_register(TEXT, isGroupChat=True)
        def handle_group_message(msg):
            print(f"\n[收到群消息]")
            print(f"  来自: {msg.get('ActualNickName', '未知')}")
            print(f"  群组: {msg.get('User', {}).get('NickName', '未知')}")
            print(f"  内容: {msg.get('Text', '')}")
            print(f"  是否@我: {'是' if msg.get('isAt') else '否'}")

            # 如果@了我，回复
            if msg.get('isAt'):
                reply = f"@{msg.get('ActualNickName', '用户')} 收到您的消息: {msg.get('Text', '')}"
                itchat.send(reply, toUserName=msg.get('FromUserName'))
                print(f"  已回复: {reply}")

        @itchat.msg_register(TEXT, isGroupChat=False)
        def handle_private_message(msg):
            print(f"\n[收到私聊消息]")
            print(f"  来自: {msg.get('User', {}).get('NickName', '未知')}")
            print(f"  内容: {msg.get('Text', '')}")

            # 回复
            reply = f"收到您的消息: {msg.get('Text', '')}"
            itchat.send(reply, toUserName=msg.get('FromUserName'))
            print(f"  已回复: {reply}")

        print("\n开始监听消息，按 Ctrl+C 停止...")
        print("等待30秒...")

        # 运行30秒
        itchat.run(blockThread=False)

        for i in range(30, 0, -1):
            print(f"\r剩余时间: {i}秒", end="", flush=True)
            time.sleep(1)

        print("\n\n停止监听...")
        itchat.logout()
        print("[SUCCESS] 已退出登录")

    except KeyboardInterrupt:
        print("\n\n[INFO] 用户中断")
        try:
            itchat.logout()
        except:
            pass
        print("[INFO] 已退出登录")

    except Exception as e:
        print(f"\n[ERROR] 出现错误: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)
    print("强制刷新完成")
    print("=" * 60)

if __name__ == "__main__":
    force_refresh_groups()