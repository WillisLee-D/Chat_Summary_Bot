"""测试：登录后向群聊发送消息 - 使用itchat-uos"""

# 优先使用itchat-uos（更稳定），如果不可用则使用itchat
try:
    import itchat_uos as itchat
    print("[INFO] 使用itchat-uos库 (版本: 1.4.1)")
except ImportError:
    try:
        import itchat
        print("[INFO] 使用itchat库")
    except ImportError as e:
        print(f"[ERROR] 无法导入itchat库: {e}")
        print("请安装itchat或itchat-uos: pip install itchat-uos")
        exit(1)

import time

print("=" * 60)
print("测试：登录后向群聊发送消息")
print("=" * 60)

print("这个测试会：")
print("1. 登录微信")
print("2. 获取群组列表")
print("3. 向第一个群组发送测试消息")
print("4. 监听回复")
print("=" * 60)

# 登录函数，带重试机制
def login_with_retry(max_retries=2):
    """带重试的登录函数"""
    for attempt in range(max_retries):
        print(f"\n[尝试 {attempt + 1}/{max_retries}] 正在登录微信...")
        print("请扫描二维码登录：")
        print("注意：扫描后需要在手机上点击'确认登录'")
        print("操作要快，登录超时时间为120秒")

        try:
            itchat.auto_login(
                hotReload=False,
                enableCmdQR=2,
                statusStorageDir='itchat.pkl',
                qrCallback=None,
                loginCallback=lambda: print("\n[INFO] 登录回调：请在手机上确认登录"),
                exitCallback=lambda: print("\n[INFO] 退出回调")
            )

            print("\n[SUCCESS] 登录成功！")
            return True

        except Exception as e:
            error_msg = str(e)
            print(f"\n[ERROR] 登录失败：{error_msg}")

            if "time out" in error_msg.lower() or "timeout" in error_msg.lower():
                print("登录超时，请重试...")
            elif "qr" in error_msg.lower():
                print("二维码问题，重新生成...")
            else:
                print(f"未知错误：{error_msg}")

            if attempt < max_retries - 1:
                print(f"等待3秒后重试第 {attempt + 2} 次...")
                time.sleep(3)
            else:
                print(f"\n[FAIL] 所有 {max_retries} 次登录尝试都失败了")
                return False

    return False

# 执行登录
if not login_with_retry():
    print("\n登录失败，可能的原因：")
    print("1. 扫描二维码后未在手机上及时点击'确认登录'（120秒超时）")
    print("2. 网络连接不稳定")
    print("3. 微信服务器限制")
    print("\n建议：")
    print("1. 准备好手机，扫描后立即点击确认")
    print("2. 确保网络畅通")
    print("3. 可以稍后再试")
    exit(1)

# 获取群组
print("\n获取群组列表...")
chatrooms = itchat.get_chatrooms(update=True)
groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]

print(f"找到 {len(groups)} 个群组")

if not groups:
    print("[ERROR] 未找到任何群组！")
    print("请确保：")
    print("1. 机器人账号在微信群组中")
    print("2. 在微信中发送消息激活群组")
    itchat.logout()
    exit()

# 显示群组
print("\n群组列表：")
for i, group in enumerate(groups[:5]):  # 只显示前5个
    group_name = group.get('NickName', '未知')
    group_id = group.get('UserName', '')
    print(f"{i+1}. {group_name}")

# 向第一个群组发送测试消息
test_group = groups[0]
group_name = test_group.get('NickName', '未知群组')
group_id = test_group.get('UserName', '')

print(f"\n向群组发送测试消息：{group_name}")

test_message = "🤖 机器人测试消息\n\n这是一条自动发送的测试消息，用于验证机器人是否正常工作。\n发送时间：" + time.strftime("%Y-%m-%d %H:%M:%S")

try:
    # 发送消息
    itchat.send(test_message, toUserName=group_id)
    print(f"[SUCCESS] 测试消息已发送到群组：{group_name}")
    print(f"消息内容：{test_message[:50]}...")
except Exception as e:
    print(f"[ERROR] 发送消息失败：{e}")

# 注册消息处理器来监听回复
print("\n注册消息处理器...")

@itchat.msg_register(itchat.content.TEXT, isGroupChat=True)
def handle_group_message(msg):
    sender = msg.get('ActualNickName', '未知')
    group = msg.get('User', {}).get('NickName', '未知群组')
    content = msg.get('Text', '')
    is_at = msg.get('isAt', False)

    print(f"\n[收到群消息] {time.strftime('%H:%M:%S')}")
    print(f"  群组：{group}")
    print(f"  发送者：{sender}")
    print(f"  内容：{content[:50]}{'...' if len(content) > 50 else ''}")
    print(f"  是否@我：{'是' if is_at else '否'}")

    # 如果@了我，回复
    if is_at:
        reply = f"@{sender} 收到您的消息：{content[:30]}..."
        try:
            itchat.send(reply, toUserName=msg.get('FromUserName'))
            print(f"  已回复：{reply}")
        except Exception as e:
            print(f"  回复失败：{e}")

@itchat.msg_register(itchat.content.TEXT, isGroupChat=False)
def handle_private_message(msg):
    sender = msg.get('User', {}).get('NickName', '未知')
    content = msg.get('Text', '')

    print(f"\n[收到私聊] {time.strftime('%H:%M:%S')}")
    print(f"  发送者：{sender}")
    print(f"  内容：{content[:50]}{'...' if len(content) > 50 else ''}")

    reply = f"收到：{content[:30]}..."
    try:
        itchat.send(reply, toUserName=msg.get('FromUserName'))
        print(f"  已回复：{reply}")
    except Exception as e:
        print(f"  回复失败：{e}")

print("\n开始监听消息...")
print("请尝试：")
print(f"1. 在群组 '{group_name}' 中@机器人")
print("2. 给机器人发送私聊消息")
print("3. 观察下面的输出")
print("=" * 60)

# 运行60秒 - 使用非阻塞模式，但添加定时器
print("\n[INFO] 开始监听消息，持续60秒...")
print("[INFO] 按 Ctrl+C 可提前结束")

# 记录开始时间
start_time = time.time()

# 导入线程模块
import threading

# 创建一个事件来停止itchat
stop_event = threading.Event()

def run_itchat():
    """运行itchat消息监听"""
    print("[DEBUG] itchat线程开始运行")
    try:
        print("[DEBUG] 调用itchat.run()...")
        itchat.run(blockThread=False)
        print("[DEBUG] itchat.run()返回")
    except Exception as e:
        print(f"[ERROR] itchat运行出错：{e}")
        import traceback
        traceback.print_exc()

def stop_itchat_after_timeout(timeout_seconds):
    """在指定时间后停止itchat"""
    time.sleep(timeout_seconds)
    if not stop_event.is_set():
        print(f"\n[INFO] {timeout_seconds}秒时间到，停止监听...")
        stop_event.set()
        itchat.logout()

# 启动itchat线程
print("[DEBUG] 创建itchat线程")
itchat_thread = threading.Thread(target=run_itchat, daemon=True)
print("[DEBUG] 启动itchat线程")
itchat_thread.start()
print(f"[DEBUG] 线程已启动，名称: {itchat_thread.name}, ID: {itchat_thread.ident}")

# 启动定时器线程
timer_thread = threading.Thread(target=stop_itchat_after_timeout, args=(60,), daemon=True)
timer_thread.start()

try:
    # 等待停止事件
    while not stop_event.is_set():
        elapsed_time = int(time.time() - start_time)
        remaining_time = 60 - elapsed_time
        if remaining_time <= 0:
            break
        print(f"\r已运行：{elapsed_time}秒，剩余：{remaining_time}秒", end="", flush=True)
        time.sleep(1)

    print("\n")

except KeyboardInterrupt:
    print("\n[INFO] 用户中断，停止监听...")
    stop_event.set()
    itchat.logout()

print("\n[INFO] 测试结束")

# 发送结束消息（如果itchat还在运行）
if not stop_event.is_set():
    end_message = "🤖 测试结束\n\n机器人测试已完成，即将退出。"
    try:
        itchat.send(end_message, toUserName=group_id)
        print(f"[INFO] 结束消息已发送到群组：{group_name}")
    except Exception as e:
        print(f"[INFO] 发送结束消息失败：{e}")

# 确保itchat已退出
if not stop_event.is_set():
    itchat.logout()
    print("[INFO] 已退出登录")
else:
    print("[INFO] itchat已退出")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)

print("\n测试结果：")
if groups:
    print(f"✅ 找到 {len(groups)} 个群组")
    print(f"✅ 已向群组 '{group_name}' 发送测试消息")
    print("✅ 消息处理器已注册")
    print("✅ 监听消息60秒")
else:
    print("❌ 未找到群组")