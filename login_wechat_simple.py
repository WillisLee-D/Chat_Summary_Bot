"""简单微信登录"""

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

def login_wechat_simple():
    """简单微信登录"""
    print("=" * 60)
    print("简单微信登录")
    print("=" * 60)

    # 1. 删除旧的状态文件
    status_file = "itchat.pkl"
    if os.path.exists(status_file):
        os.remove(status_file)
        print(f"[INFO] 已删除旧的状态文件: {status_file}")
    else:
        print(f"[INFO] 状态文件不存在: {status_file}")

    print("\n重要：请按照以下步骤操作：")
    print("1. 扫描二维码")
    print("2. 在手机上点击'登录'")
    print("3. 等待登录成功")
    print("=" * 60)

    try:
        import itchat

        print("\n正在生成二维码...")
        print("请使用手机微信扫描二维码登录：")

        # 简单登录
        itchat.auto_login(
            hotReload=False,
            enableCmdQR=2,  # 在终端显示二维码
            statusStorageDir="itchat.pkl"
        )

        print("\n[SUCCESS] 微信登录成功!")

        # 等待一会儿
        time.sleep(2)

        # 检查登录状态
        if itchat.check_login():
            print("[SUCCESS] 登录状态验证成功")

            # 获取群组
            print("\n获取群组信息...")
            chatrooms = itchat.get_chatrooms(update=True)
            print(f"找到 {len(chatrooms)} 个聊天室")

            if chatrooms:
                # 过滤群组
                groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]
                print(f"其中 {len(groups)} 个是群组")

                if groups:
                    print("\n群组列表:")
                    for i, group in enumerate(groups[:10]):  # 只显示前10个
                        group_name = group.get('NickName', '未知')
                        print(f"  {i+1}. {group_name}")
                else:
                    print("\n[WARNING] 未找到群组")
            else:
                print("\n[WARNING] 未找到聊天室")

            print("\n[INFO] 登录成功！现在可以：")
            print("1. 运行机器人: python run.py bot")
            print("2. 在微信中@机器人测试")
        else:
            print("[ERROR] 登录状态验证失败")

    except KeyboardInterrupt:
        print("\n\n[INFO] 用户中断")
    except Exception as e:
        print(f"\n[ERROR] 登录失败: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)
    print("登录完成")
    print("=" * 60)

if __name__ == "__main__":
    login_wechat_simple()