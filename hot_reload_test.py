"""使用热重载测试微信"""

import itchat
import time
import os

print("=" * 60)
print("使用热重载测试微信")
print("=" * 60)

print("这个方法会：")
print("1. 检查是否有保存的登录状态")
print("2. 使用热重载快速登录")
print("3. 获取群组并发送测试消息")
print("4. 监听回复")
print("=" * 60)

# 检查状态文件
status_file = "itchat.pkl"
if os.path.exists(status_file):
    file_size = os.path.getsize(status_file)
    print(f"[INFO] 找到状态文件: {status_file} ({file_size} 字节)")

    if file_size > 100:  # 文件大小合理
        print("[INFO] 状态文件有效，尝试热重载登录")

        try:
            # 使用热重载登录
            itchat.auto_login(
                hotReload=True,
                statusStorageDir='itchat.pkl'
            )

            print("[SUCCESS] 热重载登录成功！")

        except Exception as e:
            print(f"[ERROR] 热重载失败: {e}")
            print("\n需要重新扫描二维码登录...")
            os.remove(status_file)
            print("[INFO] 已删除无效状态文件")

            # 重新登录
            print("\n正在生成二维码...")
            itchat.auto_login(
                hotReload=False,
                enableCmdQR=2,
                statusStorageDir='itchat.pkl'
            )
            print("[SUCCESS] 二维码登录成功！")
    else:
        print("[WARNING] 状态文件太小，可能无效")
        os.remove(status_file)
        print("[INFO] 已删除无效状态文件")

        # 重新登录
        print("\n正在生成二维码...")
        itchat.auto_login(
            hotReload=False,
            enableCmdQR=2,
            statusStorageDir='itchat.pkl'
        )
        print("[SUCCESS] 二维码登录成功！")
else:
    print("[INFO] 状态文件不存在，需要扫描二维码登录")
    print("\n正在生成二维码...")
    itchat.auto_login(
        hotReload=False,
        enableCmdQR=2,
        statusStorageDir='itchat.pkl'
    )
    print("[SUCCESS] 二维码登录成功！")

# 获取群组
print("\n获取群组列表...")
chatrooms = itchat.get_chatrooms(update=True)
groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]

print(f"找到 {len(groups)} 个群组")

if not groups:
    print("[ERROR] 未找到任何群组！")
    print("可能原因：")
    print("1. 机器人账号不在任何群组中")
    print("2. 需要在微信中发送消息激活群组")
    print("3. 群组信息未同步")

    # 尝试更新联系人
    print("\n尝试更新联系人...")
    itchat.get_contact(update=True)
    chatrooms = itchat.get_chatrooms(update=True)
    groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]

    print(f"更新后找到 {len(groups)} 个群组")

    if not groups:
        print("\n[WARNING] 仍然未找到群组")
        print("请手动在微信中：")
        print("1. 确保机器人账号在群组中")
        print("2. 在群组中发送消息")
        print("3. 重新运行测试")

        # 退出
        itchat.logout()
        exit()

# 显示群组
print("\n群组列表：")
for i, group in enumerate(groups[:5]):  # 只显示前5个
    group_name = group.get('NickName', '未知')
    print(f"{i+1}. {group_name}")

# 向所有群组发送测试消息
print("\n向群组发送测试消息...")
for i, group in enumerate(groups[:3]):  # 只向前3个群组发送
    group_name = group.get('NickName', '未知群组')
    group_id = group.get('UserName', '')

    test_message = f"🤖 机器人测试消息 ({i+1})\n\n这是一条自动发送的测试消息。\n发送时间：" + time.strftime("%Y-%m-%d %H:%M:%S")

    try:
        itchat.send(test_message, toUserName=group_id)
        print(f"[SUCCESS] 消息已发送到: {group_name}")
    except Exception as e:
        print(f"[ERROR] 发送到 {group_name} 失败: {e}")

# 注册消息处理器
print("\n注册消息处理器...")

@itchat.msg_register(itchat.content.TEXT, isGroupChat=True)
def handle_group_message(msg):
    sender = msg.get('ActualNickName', '未知')
    group = msg.get('User', {}).get('NickName', '未知群组')
    content = msg.get('Text', '')
    is_at = msg.get('isAt', False)

    print(f"\n[群消息] {time.strftime('%H:%M:%S')}")
    print(f"  群组: {group}")
    print(f"  发送者: {sender}")
    print(f"  内容: {content[:50]}{'...' if len(content) > 50 else ''}")
    print(f"  是否@我: {'是' if is_at else '否'}")

    if is_at:
        reply = f"@{sender} 收到: {content[:30]}..."
        try:
            itchat.send(reply, toUserName=msg.get('FromUserName'))
            print(f"  已回复: {reply}")
        except Exception as e:
            print(f"  回复失败: {e}")

@itchat.msg_register(itchat.content.TEXT, isGroupChat=False)
def handle_private_message(msg):
    sender = msg.get('User', {}).get('NickName', '未知')
    content = msg.get('Text', '')

    print(f"\n[私聊] {time.strftime('%H:%M:%S')}")
    print(f"  发送者: {sender}")
    print(f"  内容: {content[:50]}{'...' if len(content) > 50 else ''}")

    reply = f"收到: {content[:30]}..."
    try:
        itchat.send(reply, toUserName=msg.get('FromUserName'))
        print(f"  已回复: {reply}")
    except Exception as e:
        print(f"  回复失败: {e}")

print("\n开始监听消息...")
print("请尝试：")
print("1. 在微信群中@机器人")
print("2. 给机器人发私聊")
print("3. 观察下面的输出")
print("=" * 60)

# 运行90秒
itchat.run(blockThread=False)

start_time = time.time()
while time.time() - start_time < 90:
    elapsed = int(time.time() - start_time)
    remaining = 90 - elapsed
    print(f"\r已运行: {elapsed}秒，剩余: {remaining}秒", end="", flush=True)
    time.sleep(1)

print("\n\n测试结束")

# 发送结束消息
print("\n发送结束消息...")
for i, group in enumerate(groups[:2]):  # 只向前2个群组发送
    group_name = group.get('NickName', '未知群组')
    group_id = group.get('UserName', '')

    end_message = "🤖 测试结束\n\n机器人测试已完成。"
    try:
        itchat.send(end_message, toUserName=group_id)
        print(f"[INFO] 结束消息已发送到: {group_name}")
    except Exception as e:
        print(f"[INFO] 发送结束消息到 {group_name} 失败: {e}")

itchat.logout()
print("[INFO] 已退出登录")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)

print("\n测试结果：")
print(f"✅ 找到 {len(groups)} 个群组")
print("✅ 消息处理器已注册")
print("✅ 监听消息90秒")
if groups:
    print("✅ 已向群组发送测试消息")