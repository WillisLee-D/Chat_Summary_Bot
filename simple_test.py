"""最简单的微信测试"""

import itchat
import time

print("=" * 50)
print("最简单的微信测试")
print("=" * 50)

print("步骤：")
print("1. 扫描二维码登录")
print("2. 在手机上点击'登录'")
print("3. 等待登录成功")
print("4. 在微信中发送消息测试")
print("=" * 50)

# 登录
print("\n正在登录...")
itchat.auto_login(
    hotReload=False,
    enableCmdQR=2,
    statusStorageDir='itchat.pkl'
)

print("\n登录成功！")

# 简单的消息处理器
@itchat.msg_register(itchat.content.TEXT, isGroupChat=True)
def reply_group(msg):
    print(f"\n[群消息] 来自: {msg.get('ActualNickName', '未知')}")
    print(f"        内容: {msg.get('Text', '')}")
    print(f"        是否@我: {msg.get('isAt', False)}")

    if msg.get('isAt'):
        reply = f"@{msg.get('ActualNickName', '用户')} 收到消息"
        itchat.send(reply, toUserName=msg.get('FromUserName'))
        print(f"        已回复: {reply}")

@itchat.msg_register(itchat.content.TEXT, isGroupChat=False)
def reply_private(msg):
    print(f"\n[私聊] 来自: {msg.get('User', {}).get('NickName', '未知')}")
    print(f"      内容: {msg.get('Text', '')}")

    reply = "收到消息"
    itchat.send(reply, toUserName=msg.get('FromUserName'))
    print(f"      已回复: {reply}")

print("\n开始监听消息...")
print("请尝试：")
print("1. 在微信群中@机器人")
print("2. 给机器人发私聊")
print("3. 观察下面的输出")
print("=" * 50)

# 运行30秒
itchat.run(blockThread=False)

for i in range(30, 0, -1):
    print(f"\r剩余时间: {i}秒", end="", flush=True)
    time.sleep(1)

print("\n\n测试结束")
itchat.logout()