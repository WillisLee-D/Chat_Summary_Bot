"""测试消息接收"""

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

def test_message_receive():
    """测试消息接收"""
    print("=" * 60)
    print("测试消息接收")
    print("=" * 60)

    print("这个测试会：")
    print("1. 登录微信")
    print("2. 注册简单的消息处理器")
    print("3. 运行60秒等待消息")
    print("4. 显示收到的消息")
    print("=" * 60)

    try:
        import itchat
        from itchat.content import TEXT

        # 先退出登录
        try:
            itchat.logout()
            print("[INFO] 已退出登录")
        except:
            pass

        # 删除状态文件
        status_file = "itchat.pkl"
        if os.path.exists(status_file):
            os.remove(status_file)
            print(f"[INFO] 已删除状态文件: {status_file}")

        print("\n正在登录微信...")
        print("请扫描二维码登录：")

        # 登录
        itchat.auto_login(
            hotReload=False,
            enableCmdQR=2,
            statusStorageDir="itchat.pkl"
        )

        print("\n[SUCCESS] 登录成功!")

        # 更新联系人
        print("\n更新联系人列表...")
        itchat.get_contact(update=True)

        # 获取群组
        print("获取群组列表...")
        chatrooms = itchat.get_chatrooms(update=True)
        groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]

        print(f"找到 {len(groups)} 个群组")
        if groups:
            for i, group in enumerate(groups[:5]):
                print(f"  {i+1}. {group.get('NickName', '未知')}")
        else:
            print("  [WARNING] 未找到群组")

        # 注册消息处理器
        print("\n注册消息处理器...")

        @itchat.msg_register(TEXT, isGroupChat=True)
        def handle_group_msg(msg):
            sender = msg.get('ActualNickName', '未知')
            group = msg.get('User', {}).get('NickName', '未知')
            content = msg.get('Text', '')
            is_at = msg.get('isAt', False)

            print(f"\n[收到群消息] {time.strftime('%H:%M:%S')}")
            print(f"  群组: {group}")
            print(f"  发送者: {sender}")
            print(f"  内容: {content[:50]}...")
            print(f"  是否@我: {'是' if is_at else '否'}")

            if is_at:
                reply = f"@{sender} 收到: {content}"
                try:
                    itchat.send(reply, toUserName=msg.get('FromUserName'))
                    print(f"  已回复: {reply[:50]}...")
                except Exception as e:
                    print(f"  回复失败: {e}")

        @itchat.msg_register(TEXT, isGroupChat=False)
        def handle_private_msg(msg):
            sender = msg.get('User', {}).get('NickName', '未知')
            content = msg.get('Text', '')

            print(f"\n[收到私聊消息] {time.strftime('%H:%M:%S')}")
            print(f"  发送者: {sender}")
            print(f"  内容: {content[:50]}...")

            reply = f"收到: {content}"
            try:
                itchat.send(reply, toUserName=msg.get('FromUserName'))
                print(f"  已回复: {reply[:50]}...")
            except Exception as e:
                print(f"  回复失败: {e}")

        print("\n开始监听消息...")
        print("请尝试：")
        print("1. 在微信群中@机器人发送消息")
        print("2. 给机器人发送私聊消息")
        print("3. 观察下面的输出")
        print("=" * 60)

        # 运行60秒
        itchat.run(blockThread=False)

        for i in range(60, 0, -1):
            print(f"\r剩余时间: {i:2d}秒", end="", flush=True)
            time.sleep(1)

        print("\n\n测试结束")

    except KeyboardInterrupt:
        print("\n\n[INFO] 用户中断")
    except Exception as e:
        print(f"\n[ERROR] 错误: {e}")
        import traceback
        traceback.print_exc()

    # 退出
    try:
        itchat.logout()
        print("[INFO] 已退出登录")
    except:
        pass

    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    test_message_receive()