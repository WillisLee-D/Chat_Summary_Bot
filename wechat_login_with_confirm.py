"""微信登录（带确认提示）"""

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

def wechat_login_with_confirm():
    """微信登录（带确认提示）"""
    print("=" * 70)
    print("微信登录步骤说明")
    print("=" * 70)
    print("重要：请严格按照以下步骤操作：")
    print("1. 扫描二维码")
    print("2. 在手机上点击'登录'或'确认'")
    print("3. 等待登录成功")
    print("=" * 70)

    # 删除旧的状态文件
    status_file = "itchat.pkl"
    if os.path.exists(status_file):
        os.remove(status_file)
        print(f"[INFO] 已删除旧的状态文件: {status_file}")

    try:
        import itchat
        from itchat.content import TEXT

        print("\n正在生成二维码...")
        print("请扫描二维码登录微信：")

        # 设置登录回调
        login_success = False

        def login_callback():
            nonlocal login_success
            login_success = True
            print("\n[SUCCESS] 登录成功回调被调用！")

        def exit_callback():
            print("\n[INFO] 退出回调被调用")

        def qr_callback(uuid, status, qrcode):
            if status == '0':
                print("\n[INFO] 请扫描二维码登录微信")
            elif status == '200':
                print("\n[INFO] 二维码扫描成功")
            elif status == '201':
                print("\n[INFO] 请在手机上确认登录")
                print("重要：扫描二维码后，请在手机上点击'登录'或'确认'按钮！")
            elif status == '408':
                print("\n[WARNING] 二维码已过期，正在刷新...")

        # 登录，设置更长的超时时间
        print("\n开始登录，超时时间设置为120秒...")
        itchat.auto_login(
            hotReload=False,
            enableCmdQR=2,
            statusStorageDir="itchat.pkl",
            loginCallback=login_callback,
            exitCallback=exit_callback,
            qrCallback=qr_callback
        )

        print("\n[SUCCESS] 微信登录成功!")

        # 等待一会儿
        time.sleep(2)

        # 获取群组信息
        print("\n获取群组信息...")
        chatrooms = itchat.get_chatrooms(update=True)
        print(f"找到 {len(chatrooms)} 个聊天室")

        if chatrooms:
            # 过滤出群组
            groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]
            print(f"其中 {len(groups)} 个是群组")

            if groups:
                print("\n群组列表:")
                for i, group in enumerate(groups):
                    group_name = group.get('NickName', '未知')
                    group_id = group.get('UserName', '')[:30]
                    print(f"{i+1}. {group_name} (ID: {group_id}...)")
            else:
                print("\n[WARNING] 未找到任何群组")
                print("可能的原因：")
                print("1. 机器人账号不在任何群组中")
                print("2. 群组信息未同步")
                print("3. 需要发送消息激活群组")
        else:
            print("\n[WARNING] 未找到任何聊天室")

        # 测试消息功能
        print("\n" + "=" * 70)
        print("测试消息功能")
        print("=" * 70)
        print("请尝试：")
        print("1. 在微信群中@机器人发送消息")
        print("2. 给机器人发送私聊消息")
        print("3. 观察下面的日志输出")
        print("=" * 70)

        # 注册消息处理器
        @itchat.msg_register(TEXT, isGroupChat=True)
        def handle_group_msg(msg):
            sender = msg.get('ActualNickName', '未知用户')
            group = msg.get('User', {}).get('NickName', '未知群组')
            content = msg.get('Text', '')
            is_at = msg.get('isAt', False)

            print(f"\n[收到群消息] {time.strftime('%H:%M:%S')}")
            print(f"  群组: {group}")
            print(f"  发送者: {sender}")
            print(f"  内容: {content}")
            print(f"  是否@我: {'是' if is_at else '否'}")

            # 如果@了我，回复
            if is_at:
                reply = f"@{sender} 收到您的消息: {content}"
                try:
                    itchat.send(reply, toUserName=msg.get('FromUserName'))
                    print(f"  已回复: {reply[:50]}...")
                except Exception as e:
                    print(f"  回复失败: {e}")

        @itchat.msg_register(TEXT, isGroupChat=False)
        def handle_private_msg(msg):
            sender = msg.get('User', {}).get('NickName', '未知用户')
            content = msg.get('Text', '')

            print(f"\n[收到私聊消息] {time.strftime('%H:%M:%S')}")
            print(f"  发送者: {sender}")
            print(f"  内容: {content}")

            # 回复
            reply = f"收到: {content}"
            try:
                itchat.send(reply, toUserName=msg.get('FromUserName'))
                print(f"  已回复: {reply[:50]}...")
            except Exception as e:
                print(f"  回复失败: {e}")

        print("\n开始监听消息，按 Ctrl+C 停止...")
        print("监听60秒...")

        # 运行60秒
        itchat.run(blockThread=False)

        start_time = time.time()
        while time.time() - start_time < 60:
            elapsed = int(time.time() - start_time)
            remaining = 60 - elapsed
            print(f"\r已运行: {elapsed}秒, 剩余: {remaining}秒", end="", flush=True)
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

    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70)

if __name__ == "__main__":
    wechat_login_with_confirm()