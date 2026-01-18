"""简单的微信登录测试"""

import sys
import os
import logging
import time

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def simple_wechat_login():
    """简单的微信登录"""
    print("=" * 60)
    print("简单微信登录测试")
    print("=" * 60)

    print("注意：如果二维码显示不清晰，请尝试：")
    print("1. 调整终端窗口大小")
    print("2. 使用手机微信扫描二维码")
    print("3. 登录后请在手机上确认登录")
    print("=" * 60)

    try:
        import itchat
        from itchat.content import TEXT

        # 先删除可能存在的状态文件
        status_file = "itchat.pkl"
        if os.path.exists(status_file):
            os.remove(status_file)
            print(f"[INFO] 已删除状态文件: {status_file}")

        # 使用简单的登录方式
        print("\n正在生成二维码...")
        print("请使用手机微信扫描下面的二维码登录：")

        # 使用enableCmdQR=2显示二维码在终端
        itchat.auto_login(
            hotReload=False,
            enableCmdQR=2,  # 在终端显示二维码
            statusStorageDir="itchat.pkl"
        )

        print("\n[SUCCESS] 微信登录成功!")

        # 获取联系人信息
        print("\n获取联系人信息...")
        time.sleep(2)

        # 获取所有聊天室
        chatrooms = itchat.get_chatrooms(update=True)
        print(f"找到 {len(chatrooms)} 个聊天室")

        if chatrooms:
            # 过滤出群组
            groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]
            print(f"其中 {len(groups)} 个是群组")

            if groups:
                print("\n群组列表:")
                for i, group in enumerate(groups):
                    print(f"{i+1}. {group.get('NickName', '未知')}")
            else:
                print("\n[WARNING] 未找到任何群组")
                print("请确保：")
                print("1. 机器人账号已在微信群组中")
                print("2. 在微信中发送消息激活群组")
        else:
            print("\n[WARNING] 未找到任何聊天室")

        # 测试消息接收
        print("\n" + "=" * 60)
        print("测试消息接收")
        print("=" * 60)
        print("请尝试在微信中：")
        print("1. 在群组中@机器人发送消息")
        print("2. 给机器人发送私聊消息")
        print("3. 观察下面的日志输出")
        print("=" * 60)

        # 注册简单的消息处理器
        @itchat.msg_register(TEXT, isGroupChat=True)
        def handle_group_msg(msg):
            sender = msg.get('ActualNickName', '未知用户')
            group = msg.get('User', {}).get('NickName', '未知群组')
            content = msg.get('Text', '')
            is_at = msg.get('isAt', False)

            print(f"\n[收到群消息]")
            print(f"  群组: {group}")
            print(f"  发送者: {sender}")
            print(f"  内容: {content}")
            print(f"  是否@我: {'是' if is_at else '否'}")

            # 如果@了我，简单回复
            if is_at:
                reply = f"@{sender} 收到: {content}"
                itchat.send(reply, toUserName=msg.get('FromUserName'))
                print(f"  已回复: {reply[:50]}...")

        @itchat.msg_register(TEXT, isGroupChat=False)
        def handle_private_msg(msg):
            sender = msg.get('User', {}).get('NickName', '未知用户')
            content = msg.get('Text', '')

            print(f"\n[收到私聊消息]")
            print(f"  发送者: {sender}")
            print(f"  内容: {content}")

            # 简单回复
            reply = f"收到: {content}"
            itchat.send(reply, toUserName=msg.get('FromUserName'))
            print(f"  已回复: {reply[:50]}...")

        print("\n开始监听消息，按 Ctrl+C 停止...")
        print("等待60秒接收消息...")

        # 运行60秒
        itchat.run(blockThread=False)

        for i in range(60, 0, -1):
            print(f"\r剩余时间: {i:2d}秒", end="", flush=True)
            time.sleep(1)

        print("\n\n停止监听...")

    except KeyboardInterrupt:
        print("\n\n[INFO] 用户中断")
    except Exception as e:
        print(f"\n[ERROR] 出现错误: {e}")
        import traceback
        traceback.print_exc()

    # 退出登录
    try:
        itchat.logout()
        print("[INFO] 已退出登录")
    except:
        pass

    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    simple_wechat_login()