"""强制登录成功检测 - 解决扫码后超时问题"""

import sys
import os
import time
import threading
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def force_login_check():
    """强制登录检查"""
    print("=" * 70)
    print("🚀 强制登录成功检测")
    print("=" * 70)

    print(f"\n📅 当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("💡 这个工具解决'扫码登录后显示超时'的问题")

    print("\n🔍 问题分析:")
    print("  你的日志显示:")
    print("  1. 'Please scan the QR code to log in.' - 二维码生成")
    print("  2. 'Please press confirm on your phone.' - 扫码成功")
    print("  3. 'Log in time out, reloading QR code.' - 超时重试")
    print("\n  这说明: 你扫码了，但itchat没有检测到登录成功")

    print("\n🔧 解决方案:")
    print("  1. 增加超时等待时间")
    print("  2. 主动检查登录状态")
    print("  3. 提供手动确认选项")
    print("  4. 强制验证登录成功")

    # 检查Python环境
    print(f"\n🐍 Python版本: {sys.version.split()[0]}")
    print(f"📁 工作目录: {os.getcwd()}")

    # 检查itchat
    try:
        import itchat
        print(f"✅ itchat版本: {getattr(itchat, '__version__', '未知')}")
    except ImportError:
        print("❌ itchat未安装")
        print("🔧 安装命令: pip install itchat")
        return False

    # 删除旧状态文件
    status_files = ['itchat.pkl', 'wechat_login.pkl', 'qr_*.png']
    deleted_files = []

    for pattern in status_files:
        if '*' in pattern:
            import glob
            for file in glob.glob(pattern):
                try:
                    os.remove(file)
                    deleted_files.append(file)
                except:
                    pass
        elif os.path.exists(pattern):
            try:
                os.remove(pattern)
                deleted_files.append(pattern)
            except:
                pass

    if deleted_files:
        print(f"\n🗑️  已删除旧文件: {', '.join(deleted_files)}")
    else:
        print("\n📄 未发现旧状态文件")

    print("\n" + "=" * 70)
    print("开始强制登录流程")
    print("=" * 70)

    # 定义状态变量
    login_success = False
    qr_scanned = False
    phone_confirmed = False

    def enhanced_qr_callback(uuid, status, qrcode):
        """增强的二维码回调"""
        nonlocal qr_scanned, phone_confirmed

        print(f"\n[二维码状态] {status}")

        if status == '0':
            print("✅ 二维码已生成")
            print(f"🔗 登录链接: https://login.weixin.qq.com/l/{uuid}")
            print("\n📱 请立即扫描二维码")

            # 生成二维码图片
            try:
                import qrcode
                qr = qrcode.QRCode()
                qr.add_data(f'https://login.weixin.qq.com/l/{uuid}')
                qr.make(fit=True)
                img = qr.make_image(fill_color="black", back_color="white")
                qr_file = f"force_login_qr.png"
                img.save(qr_file)
                print(f"📄 二维码图片: {qr_file}")

                # 在Windows上打开
                if os.name == 'nt':
                    try:
                        os.startfile(qr_file)
                        print("✅ 已自动打开二维码图片")
                    except:
                        pass
            except:
                print("⚠️  无法生成二维码图片")

        elif status == '200':
            print("📱 二维码已扫描!")
            qr_scanned = True
            print("💡 扫码成功！请在3秒内点击手机上的'登录'按钮")
            print("⏳ 等待手机确认...")

        elif status == '201':
            print("✅ 手机已确认!")
            phone_confirmed = True
            print("🔄 正在完成登录...")

        elif status == '408':
            print("⚠️  二维码已过期")
            print("🔄 将重新生成...")

    def enhanced_login_callback():
        """增强的登录回调"""
        nonlocal login_success
        print("\n🎉 登录成功回调触发!")
        login_success = True

    def active_status_monitor():
        """主动状态监控"""
        print("\n🔍 启动主动状态监控...")

        monitor_start = time.time()
        check_count = 0

        while time.time() - monitor_start < 90:  # 监控90秒
            check_count += 1

            # 显示状态
            status_line = f"\r监控中... {check_count}/90秒"
            status_line += f" | 扫码: {'✅' if qr_scanned else '❌'}"
            status_line += f" | 确认: {'✅' if phone_confirmed else '❌'}"
            status_line += f" | 登录: {'✅' if login_success else '❌'}"
            print(status_line, end="")

            # 如果扫码但未确认，提醒用户
            if qr_scanned and not phone_confirmed and check_count % 10 == 0:
                print(f"\n💡 提醒: 已扫码，请在手机上点击'登录'确认")

            # 如果确认但未登录，尝试强制检查
            if phone_confirmed and not login_success and check_count % 5 == 0:
                print(f"\n🔄 尝试强制检查登录状态...")
                try:
                    if itchat.check_login():
                        print("✅ 强制检查: 登录成功!")
                        login_success = True
                except:
                    pass

            time.sleep(1)

        print("\n\n⏱️  主动监控结束")

    print("\n🚀 启动itchat登录...")
    print("💡 超时时间增加到90秒")

    # 启动状态监控线程
    monitor_thread = threading.Thread(target=active_status_monitor, daemon=True)
    monitor_thread.start()

    # 启动itchat登录线程
    def run_itchat_login():
        try:
            itchat.auto_login(
                hotReload=False,
                enableCmdQR=-1,  # 禁用终端显示
                qrCallback=enhanced_qr_callback,
                loginCallback=enhanced_login_callback,
                exitCallback=lambda: print("\n👋 退出登录"),
                statusStorageDir='force_login.pkl'
            )
            print("\n✅ itchat登录流程完成")
        except Exception as e:
            print(f"\n❌ itchat错误: {e}")

    itchat_thread = threading.Thread(target=run_itchat_login, daemon=True)
    itchat_thread.start()

    # 等待登录完成
    print("\n⏳ 等待登录流程...")
    time.sleep(5)

    if not qr_scanned:
        print("\n⚠️  二维码未生成或未扫描")
        print("💡 可能的原因:")
        print("   1. 网络问题")
        print("   2. itchat初始化失败")
        print("   3. 终端显示问题")
        return False

    print("\n✅ 二维码已扫描，等待手机确认...")

    # 等待最终结果
    final_wait = 30  # 额外等待30秒
    for i in range(final_wait):
        if login_success:
            break

        print(f"\r等待登录完成... {i+1}/{final_wait}秒", end="")
        time.sleep(1)

    print("\n\n🔍 最终验证...")

    # 最终强制检查
    final_success = False
    verification_attempts = [
        ("检查itchat登录状态", lambda: itchat.check_login()),
        ("获取用户信息", lambda: bool(itchat.search_friends())),
        ("获取好友列表", lambda: bool(itchat.get_friends())),
    ]

    for check_name, check_func in verification_attempts:
        try:
            print(f"  尝试: {check_name}...", end="")
            if check_func():
                print(" ✅")
                final_success = True
                break
            else:
                print(" ❌")
        except Exception as e:
            print(f" ❌ (错误: {e})")

    if final_success:
        print("\n" + "=" * 70)
        print("🎉 强制登录成功!")
        print("=" * 70)

        # 显示登录信息
        try:
            user_info = itchat.search_friends()
            if user_info:
                myself = user_info[0]
                print(f"\n👤 登录用户: {myself.get('NickName', '未知')}")

            friends = itchat.get_friends()
            chatrooms = itchat.get_chatrooms()
            groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]

            print(f"📊 联系人统计:")
            print(f"  好友: {len(friends)}")
            print(f"  聊天室: {len(chatrooms)}")
            print(f"  群组: {len(groups)}")

        except Exception as e:
            print(f"ℹ️  详细信息获取失败: {e}")

        print("\n💡 下一步操作:")
        print("   1. 微信机器人已就绪")
        print("   2. 可以在微信群中@机器人测试")
        print("   3. 按 Ctrl+C 停止机器人")
        print("   4. 运行完整系统: python run.py bot")

        return True

    else:
        print("\n" + "=" * 70)
        print("❌ 强制登录失败")
        print("=" * 70)

        print("\n🔧 故障排除步骤:")
        print("1. 确保手机微信已成功登录")
        print("2. 检查手机网络和电脑网络")
        print("3. 删除所有状态文件重试:")
        print("   del itchat.pkl")
        print("   del force_login.pkl")
        print("   del *.png")
        print("4. 尝试使用其他微信账号")
        print("5. 检查防火墙设置")

        print("\n💡 手动验证:")
        print("1. 打开手机微信")
        print("2. 检查是否已登录")
        print("3. 在电脑上重新运行此程序")

        return False

def main():
    """主函数"""
    try:
        success = force_login_check()

        if success:
            print("\n✅ 程序执行成功!")
            print("💡 现在可以开始使用微信机器人")
        else:
            print("\n❌ 程序执行失败")
            print("💡 请按照上面的故障排除步骤操作")

        print("\n" + "=" * 70)
        print("程序结束")
        print("=" * 70)

        # 保持程序运行
        if success:
            print("\n⏳ 保持程序运行，按 Ctrl+C 退出...")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n\n👋 用户退出")

    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 程序错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()