"""诊断二维码显示问题"""

import sys
import os
import time

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_qrcode_display():
    """测试二维码显示"""
    print("=" * 60)
    print("二维码显示问题诊断")
    print("=" * 60)

    print("\n📋 测试步骤:")
    print("1. 测试itchat二维码显示")
    print("2. 测试终端编码支持")
    print("3. 测试替代显示方案")
    print("=" * 60)

    try:
        import itchat
        print("✅ itchat导入成功")

        # 测试1: 检查itchat版本
        print(f"\n📦 itchat版本: {getattr(itchat, '__version__', '未知')}")

        # 测试2: 检查终端编码
        print("\n🔧 检查终端编码...")
        try:
            import locale
            encoding = locale.getpreferredencoding()
            print(f"  终端编码: {encoding}")
            if encoding.lower() not in ['utf-8', 'utf8', 'cp65001']:
                print(f"  ⚠️  建议使用UTF-8编码")
        except:
            print("  ℹ️  无法检测终端编码")

        # 测试3: 检查控制台大小
        print("\n📏 检查控制台大小...")
        try:
            import shutil
            size = shutil.get_terminal_size()
            print(f"  终端大小: {size.columns} x {size.lines}")
            if size.columns < 80 or size.lines < 24:
                print("  ⚠️  终端窗口可能太小，建议调整大小")
        except:
            print("  ℹ️  无法获取终端大小")

        # 测试4: 简单的itchat测试
        print("\n🔍 测试itchat基本功能...")
        try:
            # 创建一个简单的回调函数
            def test_qr_callback(uuid, status, qrcode):
                print(f"\n[测试] 二维码状态: {status}")
                if status == '0':
                    print("  ℹ️  二维码已生成")
                    print(f"  🔗 登录链接: https://login.weixin.qq.com/l/{uuid}")

                    # 尝试不同的二维码显示方式
                    print("\n  🔄 尝试显示二维码...")

                    # 方式1: 使用itchat内置显示
                    print("  方式1: itchat内置显示 (enableCmdQR=2)")

                    # 方式2: 生成图片文件
                    try:
                        import qrcode
                        qr = qrcode.QRCode()
                        qr.add_data(f'https://login.weixin.qq.com/l/{uuid}')
                        qr.make(fit=True)
                        img = qr.make_image(fill_color="black", back_color="white")
                        qr_file = "test_qrcode.png"
                        img.save(qr_file)
                        print(f"  方式2: 二维码图片已保存到: {qr_file}")
                        print(f"      💡 可以打开图片文件扫描")
                    except Exception as e:
                        print(f"  方式2失败: {e}")

                    # 方式3: 显示文本链接
                    print(f"  方式3: 直接访问链接: https://login.weixin.qq.com/l/{uuid}")

                elif status == '200':
                    print("  ✅ 二维码已扫描")
                elif status == '201':
                    print("  ⏳ 请在手机上确认登录")
                elif status == '408':
                    print("  ⚠️  二维码已过期")

            print("\n🚀 开始二维码测试...")
            print("💡 这将生成一个测试二维码")
            print("📱 请准备好手机微信扫描")

            # 使用简短的超时测试
            import threading

            def run_test():
                try:
                    itchat.auto_login(
                        hotReload=False,
                        enableCmdQR=2,  # 尝试终端显示
                        qrCallback=test_qr_callback,
                        exitCallback=lambda: print("\n测试退出")
                    )
                except Exception as e:
                    print(f"测试错误: {e}")

            # 在单独的线程中运行，避免阻塞
            test_thread = threading.Thread(target=run_test, daemon=True)
            test_thread.start()

            # 等待10秒
            print("\n⏳ 等待10秒生成二维码...")
            for i in range(10, 0, -1):
                print(f"\r剩余时间: {i:2d}秒", end="", flush=True)
                time.sleep(1)

            print("\n\n🛑 停止测试...")

        except Exception as e:
            print(f"❌ itchat测试失败: {e}")
            import traceback
            traceback.print_exc()

    except ImportError as e:
        print(f"❌ 无法导入itchat: {e}")
        print("🔧 安装命令: pip install itchat")

    print("\n" + "=" * 60)
    print("诊断完成")
    print("=" * 60)

    print("\n💡 建议解决方案:")
    print("1. 确保终端使用UTF-8编码")
    print("2. 调整终端窗口大小（至少80x24）")
    print("3. 检查itchat版本（推荐最新版）")
    print("4. 尝试使用二维码图片文件")
    print("5. 使用Web界面显示二维码")

def test_terminal_qrcode():
    """测试终端二维码显示"""
    print("\n" + "=" * 60)
    print("终端二维码显示测试")
    print("=" * 60)

    # 测试终端是否支持ANSI转义序列
    print("\n🔧 测试终端ANSI支持...")
    try:
        # 测试颜色
        print("\033[92m✅ 绿色文本\033[0m - 如果看到绿色，终端支持ANSI颜色")
        # 测试光标移动
        print("测试光标移动...", end="")
        time.sleep(1)
        print("\r\033[K光标移动测试完成", end="")
        time.sleep(1)
        print("\n")
    except:
        print("❌ 终端可能不支持ANSI转义序列")

    # 测试二维码库
    print("\n🔍 测试二维码生成库...")
    try:
        import qrcode
        print("✅ qrcode库可用")

        # 生成测试二维码
        test_url = "https://weixin.qq.com/"
        qr = qrcode.QRCode()
        qr.add_data(test_url)
        qr.make(fit=True)

        # 保存为图片
        img = qr.make_image(fill_color="black", back_color="white")
        test_file = "terminal_test_qr.png"
        img.save(test_file)
        print(f"✅ 测试二维码已保存到: {test_file}")

        # 尝试在终端显示
        print("\n🔄 尝试在终端显示二维码...")
        try:
            # 使用qrcode的终端显示功能
            qr.print_ascii(invert=True)
            print("✅ 终端二维码显示成功")
        except Exception as e:
            print(f"❌ 终端显示失败: {e}")
            print("💡 可以查看图片文件: {}".format(test_file))

    except ImportError:
        print("❌ qrcode库未安装")
        print("🔧 安装命令: pip install qrcode[pil]")

def main():
    """主函数"""
    print("选择诊断模式:")
    print("1. 完整诊断（推荐）")
    print("2. 仅测试终端二维码")
    print("3. 退出")

    choice = input("\n请选择 (1/2/3): ").strip()

    if choice == "1":
        test_qrcode_display()
        test_terminal_qrcode()
    elif choice == "2":
        test_terminal_qrcode()
    else:
        print("退出诊断")

if __name__ == "__main__":
    main()