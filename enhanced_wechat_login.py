"""增强版微信登录测试 - 包含详细日志和状态显示"""

import sys
import os
import logging
import time
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import settings

# 配置详细日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('wechat_login_debug.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

def enhanced_wechat_login():
    """增强版微信登录测试"""
    print("=" * 70)
    print("增强版微信登录测试")
    print("=" * 70)

    print(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"项目路径: {os.path.dirname(os.path.abspath(__file__))}")
    print(f"Python版本: {sys.version}")

    print("\n配置信息:")
    print(f"  微信客户端类型: {settings.WECHAT_CLIENT_TYPE}")
    print(f"  热重载: {settings.WECHAT_HOT_RELOAD}")
    print(f"  状态存储文件: {settings.WECHAT_STATUS_STORAGE}")
    print(f"  自动登录: {settings.WECHAT_AUTO_LOGIN}")

    # 检查状态文件
    status_file = settings.WECHAT_STATUS_STORAGE
    if os.path.exists(status_file):
        file_size = os.path.getsize(status_file)
        file_mtime = datetime.fromtimestamp(os.path.getmtime(status_file))
        print(f"\n状态文件存在:")
        print(f"  文件大小: {file_size} 字节")
        print(f"  修改时间: {file_mtime.strftime('%Y-%m-%d %H:%M:%S')}")

        choice = input("\n是否删除现有状态文件重新登录? (y/n): ")
        if choice.lower() == 'y':
            os.remove(status_file)
            print(f"[INFO] 已删除状态文件: {status_file}")
    else:
        print(f"\n状态文件不存在: {status_file}")

    print("\n" + "=" * 70)
    print("开始微信登录测试")
    print("=" * 70)

    try:
        import itchat
        from itchat.content import TEXT

        print("\n[STEP 1] 导入itchat库成功")
        print(f"  itchat版本: {getattr(itchat, '__version__', '未知')}")

        # 自定义二维码回调，显示更多信息
        def detailed_qr_callback(uuid, status, qrcode):
            """详细的二维码回调函数"""
            print(f"\n[QR CODE] 状态: {status}")

            if status == '0':
                print("  🔄 请使用手机微信扫描二维码登录")
                print("  📱 二维码已生成，请打开手机微信扫描")

                # 显示二维码文件路径
                qr_file = f"qr_{uuid}.png"
                if os.path.exists(qr_file):
                    print(f"  📄 二维码已保存到: {qr_file}")
                    print(f"  💡 提示: 可以打开图片文件扫描")

            elif status == '200':
                print("  ✅ 二维码扫描成功")
                print("  📱 请在手机上点击'登录'确认")

            elif status == '201':
                print("  ⏳ 请在手机上确认登录")
                print("  📱 检查手机微信，点击'登录'按钮")

            elif status == '408':
                print("  ⚠️  二维码已过期")
                print("  🔄 正在刷新二维码...")

            elif status == '400':
                print("  ❌ 二维码获取失败")
                print("  🔍 请检查网络连接")

            else:
                print(f"  ℹ️  未知状态: {status}")

        # 自定义登录回调
        def detailed_login_callback():
            """详细的登录成功回调"""
            print("\n[LOGIN] ✅ 登录成功回调")
            print("  🎉 微信登录成功!")
            print("  📱 现在可以开始使用微信机器人")

        # 自定义退出回调
        def detailed_exit_callback():
            """详细的退出回调"""
            print("\n[EXIT] ⚠️  退出回调")
            print("  👋 微信已退出登录")

        print("\n[STEP 2] 开始登录流程...")
        print("  🔄 正在初始化登录...")

        # 尝试登录
        try:
            print("\n[STEP 3] 调用itchat.auto_login()...")

            # 使用更详细的参数
            itchat.auto_login(
                hotReload=settings.WECHAT_HOT_RELOAD,
                statusStorageDir=settings.WECHAT_STATUS_STORAGE,
                enableCmdQR=2,  # 在终端显示二维码
                qrCallback=detailed_qr_callback,
                loginCallback=detailed_login_callback,
                exitCallback=detailed_exit_callback
            )

            print("\n[STEP 4] auto_login()调用完成")

            # 检查登录状态
            print("\n[STEP 5] 检查登录状态...")
            time.sleep(2)  # 等待一下

            if itchat.check_login():
                print("  ✅ 登录状态验证成功")

                # 获取用户信息
                print("\n[STEP 6] 获取用户信息...")
                user_info = itchat.search_friends()
                if user_info:
                    myself = user_info[0]
                    print(f"  👤 用户名: {myself.get('NickName', '未知')}")
                    print(f"  🆔 UserName: {myself.get('UserName', '未知')}")
                    print(f"  📝 备注名: {myself.get('RemarkName', '无')}")
                else:
                    print("  ⚠️  无法获取用户信息")

                # 获取联系人统计
                print("\n[STEP 7] 获取联系人统计...")
                time.sleep(1)

                # 获取所有聊天室
                chatrooms = itchat.get_chatrooms(update=True)
                print(f"  💬 聊天室总数: {len(chatrooms)}")

                # 分析群组
                groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]
                print(f"  👥 群组数量: {len(groups)}")

                # 分析好友
                friends = itchat.get_friends(update=True)
                print(f"  👤 好友数量: {len(friends)}")

                # 显示前5个群组
                if groups:
                    print("\n  📋 群组列表 (前5个):")
                    for i, group in enumerate(groups[:5]):
                        group_name = group.get('NickName', '未知群组')
                        member_count = group.get('MemberCount', 0)
                        print(f"    {i+1}. {group_name} ({member_count}人)")

                # 显示前5个好友
                if friends:
                    print("\n  👤 好友列表 (前5个):")
                    for i, friend in enumerate(friends[:5]):
                        if i == 0:
                            continue  # 跳过自己
                        friend_name = friend.get('NickName', '未知好友')
                        remark = friend.get('RemarkName', '')
                        if remark:
                            print(f"    {i}. {friend_name} (备注: {remark})")
                        else:
                            print(f"    {i}. {friend_name}")

                print("\n" + "=" * 70)
                print("登录测试完成 - 成功!")
                print("=" * 70)

                # 提供后续操作建议
                print("\n🎯 下一步操作建议:")
                print("  1. 运行完整机器人: python run.py bot")
                print("  2. 启动Web管理界面: python run.py web")
                print("  3. 同时启动所有组件: python run.py all")
                print("  4. 查看系统状态: python run.py status")
                print("\n💡 提示: 按 Ctrl+C 退出当前程序")

                # 保持运行一段时间，让用户查看结果
                print("\n⏳ 程序将在60秒后自动退出...")
                for i in range(60, 0, -1):
                    print(f"\r剩余时间: {i:2d}秒", end="", flush=True)
                    time.sleep(1)
                print()

            else:
                print("  ❌ 登录状态验证失败")
                print("  🔍 可能的原因:")
                print("    - 二维码扫描后未在手机上确认登录")
                print("    - 网络连接问题")
                print("    - 微信账号异常")

        except Exception as login_error:
            print(f"\n[ERROR] 登录过程中出现错误: {login_error}")
            import traceback
            traceback.print_exc()

            print("\n🔧 故障排除建议:")
            print("  1. 检查网络连接")
            print("  2. 确保微信账号正常")
            print("  3. 删除状态文件重新尝试")
            print("  4. 尝试使用其他微信账号")

    except ImportError as e:
        print(f"\n[ERROR] 无法导入itchat库: {e}")
        print("\n🔧 解决方案:")
        print("  1. 安装itchat: pip install itchat")
        print("  2. 检查Python环境: python --version")
        print("  3. 检查依赖: pip list | grep itchat")

    except Exception as e:
        print(f"\n[ERROR] 测试过程中出现未知错误: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # 清理二维码文件
        print("\n[STEP 8] 清理临时文件...")
        for file in os.listdir('.'):
            if file.startswith('qr_') and file.endswith('.png'):
                try:
                    os.remove(file)
                    print(f"  已删除: {file}")
                except:
                    pass

        print("\n" + "=" * 70)
        print("增强版微信登录测试结束")
        print("=" * 70)

        # 提示查看日志文件
        log_file = "wechat_login_debug.log"
        if os.path.exists(log_file):
            print(f"\n📋 详细日志已保存到: {log_file}")
            print(f"  文件大小: {os.path.getsize(log_file)} 字节")
            print("  可以使用以下命令查看日志:")
            print(f"    tail -f {log_file}  # Linux/Mac")
            print(f"    type {log_file}    # Windows")

if __name__ == "__main__":
    enhanced_wechat_login()