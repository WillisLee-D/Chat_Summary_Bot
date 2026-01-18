"""最终微信登录测试 - 解决所有问题"""

import sys
import os
import time
import platform
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def print_header(title):
    """打印标题"""
    print("\n" + "=" * 70)
    print(f"🤖 {title}")
    print("=" * 70)

def check_environment():
    """检查环境"""
    print_header("环境检查")

    checks = []

    # 检查Python版本
    python_version = sys.version_info
    checks.append(("Python版本", f"{python_version.major}.{python_version.minor}.{python_version.micro}",
                  python_version.major >= 3 and python_version.minor >= 7))

    # 检查操作系统
    system = platform.system()
    checks.append(("操作系统", system, True))

    # 检查工作目录
    work_dir = os.getcwd()
    checks.append(("工作目录", work_dir, os.path.exists(work_dir)))

    # 检查itchat
    try:
        import itchat
        version = getattr(itchat, '__version__', '未知')
        checks.append(("itchat库", f"已安装 ({version})", True))
    except ImportError:
        checks.append(("itchat库", "未安装", False))

    # 检查qrcode
    try:
        import qrcode
        checks.append(("qrcode库", "已安装", True))
    except ImportError:
        checks.append(("qrcode库", "未安装", False))

    # 显示检查结果
    all_passed = True
    for check_name, status, passed in checks:
        icon = "✅" if passed else "❌"
        print(f"{icon} {check_name}: {status}")
        if not passed:
            all_passed = False

    return all_passed

def setup_windows_fixes():
    """设置Windows修复"""
    if platform.system() != "Windows":
        return True

    print_header("Windows环境设置")

    print("🔧 正在设置Windows终端...")

    fixes = [
        ("设置UTF-8编码", "chcp 65001", True),
        ("检查终端类型", "检查是否为CMD/PowerShell/Windows Terminal", True),
        ("建议使用Windows Terminal", "从Microsoft Store安装", False),
    ]

    for fix_name, command, run_now in fixes:
        print(f"\n📋 {fix_name}:")
        print(f"   命令: {command}")
        if run_now:
            try:
                if "chcp" in command:
                    os.system(command)
                    print("   ✅ 已执行")
                else:
                    print("   ℹ️  请手动执行")
            except:
                print("   ❌ 执行失败")

    return True

def run_simple_login_test():
    """运行简单登录测试"""
    print_header("简单登录测试")

    print("🚀 启动最简单的itchat登录测试...")
    print("💡 这将测试最基本的itchat功能")

    try:
        import itchat

        # 定义回调函数
        def simple_qr_callback(uuid, status, qrcode):
            if status == '0':
                print("\n📱 二维码已生成")
                print(f"🔗 登录链接: https://login.weixin.qq.com/l/{uuid}")

                # 尝试生成二维码图片
                try:
                    import qrcode
                    qr = qrcode.QRCode()
                    qr.add_data(f'https://login.weixin.qq.com/l/{uuid}')
                    qr.make(fit=True)
                    img = qr.make_image(fill_color="black", back_color="white")
                    qr_file = "simple_test_qr.png"
                    img.save(qr_file)
                    print(f"📄 二维码图片: {qr_file}")

                    # 在Windows上打开图片
                    if platform.system() == "Windows":
                        try:
                            os.startfile(qr_file)
                            print("✅ 已自动打开二维码图片")
                        except:
                            pass
                except:
                    print("⚠️  无法生成二维码图片，请手动复制链接")

            elif status == '200':
                print("✅ 二维码已扫描")
            elif status == '201':
                print("⏳ 请在手机上确认登录")
            elif status == '408':
                print("⚠️  二维码已过期")

        print("\n🔧 登录参数:")
        print("   热重载: False")
        print("   状态文件: simple_test.pkl")
        print("   终端二维码: 禁用（使用图片替代）")

        print("\n⏳ 正在启动登录...")

        # 在单独的线程中运行
        import threading

        def run_login():
            try:
                itchat.auto_login(
                    hotReload=False,
                    enableCmdQR=-1,  # 禁用终端显示
                    qrCallback=simple_qr_callback,
                    statusStorageDir='simple_test.pkl'
                )
                print("\n🎉 登录成功!")
            except Exception as e:
                print(f"\n❌ 登录失败: {e}")

        # 启动登录线程
        login_thread = threading.Thread(target=run_login, daemon=True)
        login_thread.start()

        # 等待用户操作
        print("\n⏳ 等待二维码生成和扫描...")
        print("📱 请使用手机微信扫描二维码")

        # 等待一段时间
        for i in range(30, 0, -1):
            print(f"\r等待时间: {i:2d}秒 (按 Enter 键继续)", end="", flush=True)

            # 检查是否有输入
            try:
                import msvcrt
                if msvcrt.kbhit():
                    key = msvcrt.getch()
                    if key == b'\r':  # Enter键
                        print("\n\n👋 用户中断")
                        break
            except:
                pass

            time.sleep(1)

        print("\n\n🛑 测试结束")

        # 清理
        try:
            itchat.logout()
            print("✅ 已退出登录")
        except:
            pass

        # 删除测试文件
        test_files = ['simple_test.pkl', 'simple_test_qr.png']
        for file in test_files:
            if os.path.exists(file):
                try:
                    os.remove(file)
                    print(f"🗑️  已清理: {file}")
                except:
                    pass

        return True

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_fixed_login():
    """测试修复版登录"""
    print_header("测试修复版登录")

    print("🔧 导入修复版登录模块...")

    try:
        # 动态导入修复版登录
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "fixed_login",
            os.path.join(os.path.dirname(__file__), "fixed_wechat_login.py")
        )
        fixed_module = importlib.util.module_from_spec(spec)
        sys.modules["fixed_login"] = fixed_module
        spec.loader.exec_module(fixed_module)

        # 创建登录实例
        login = fixed_module.FixedWeChatLogin()

        print("✅ 修复版登录模块加载成功")
        print("\n🚀 开始修复版登录测试...")

        # 在单独的线程中运行
        import threading

        def run_fixed_login():
            login.run_login()

        login_thread = threading.Thread(target=run_fixed_login, daemon=True)
        login_thread.start()

        # 等待一段时间
        print("\n⏳ 测试运行中...")
        time.sleep(10)

        print("\n🛑 测试预览结束")
        print("💡 完整测试请直接运行: python fixed_wechat_login.py")

        return True

    except Exception as e:
        print(f"❌ 修复版登录测试失败: {e}")
        return False

def provide_solutions():
    """提供解决方案"""
    print_header("解决方案总结")

    print("📋 根据你的问题（二维码没加载出来），以下是解决方案:")

    solutions = [
        ("方案1: 使用修复版登录", "python fixed_wechat_login.py", "最稳定的解决方案，使用二维码图片文件"),
        ("方案2: 设置Windows终端", "运行 windows_qrcode_fix.py", "修复Windows终端显示问题"),
        ("方案3: 简单测试", "python final_login_test.py 并选择简单测试", "快速验证itchat功能"),
        ("方案4: 手动设置编码", "在CMD中运行: chcp 65001", "设置终端为UTF-8编码"),
        ("方案5: 使用其他终端", "安装 Windows Terminal", "推荐使用现代终端"),
    ]

    for i, (name, command, desc) in enumerate(solutions, 1):
        print(f"\n{i}. {name}:")
        print(f"   命令: {command}")
        print(f"   说明: {desc}")

    print("\n🚀 推荐操作顺序:")
    print("1. 运行: chcp 65001")
    print("2. 运行: python fixed_wechat_login.py")
    print("3. 如果还有问题，运行: python windows_qrcode_fix.py")

def main():
    """主函数"""
    print("=" * 70)
    print("最终微信登录问题解决工具")
    print("=" * 70)

    print(f"\n📅 当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"💻 系统: {platform.system()} {platform.version()}")
    print(f"🐍 Python: {sys.version.split()[0]}")

    print("\n选择测试模式:")
    print("1. 完整测试（推荐）")
    print("2. 环境检查")
    print("3. Windows修复设置")
    print("4. 简单登录测试")
    print("5. 修复版登录测试")
    print("6. 查看解决方案")
    print("7. 退出")

    choice = input("\n请选择 (1-7): ").strip()

    if choice == "1":
        # 完整测试
        check_environment()
        if platform.system() == "Windows":
            setup_windows_fixes()
        run_simple_login_test()
        test_fixed_login()
        provide_solutions()

    elif choice == "2":
        check_environment()

    elif choice == "3" and platform.system() == "Windows":
        setup_windows_fixes()

    elif choice == "4":
        run_simple_login_test()

    elif choice == "5":
        test_fixed_login()

    elif choice == "6":
        provide_solutions()

    else:
        print("退出")

    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70)

    print("\n💡 下一步建议:")
    print("1. 如果还有问题，查看生成的日志文件")
    print("2. 运行完整修复: python fixed_wechat_login.py")
    print("3. 检查依赖: pip install itchat qrcode[pil]")
    print("4. 在Windows上使用Windows Terminal")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 程序错误: {e}")
        import traceback
        traceback.print_exc()