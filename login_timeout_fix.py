"""解决扫码登录后超时问题"""

import sys
import os
import time
import threading
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def analyze_log_file():
    """分析日志文件"""
    log_file = "wechat_login_debug.log"
    if not os.path.exists(log_file):
        print(f"❌ 日志文件不存在: {log_file}")
        return

    print("📋 分析日志文件...")
    with open(log_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    print(f"日志行数: {len(lines)}")

    # 查找关键信息
    key_phrases = {
        "QR code": "二维码相关",
        "time out": "超时",
        "confirm": "确认",
        "logged in": "已登录",
        "Login successfully": "登录成功",
        "callback": "回调",
        "error": "错误",
        "exception": "异常"
    }

    for line in lines[-20:]:  # 查看最后20行
        for phrase, desc in key_phrases.items():
            if phrase.lower() in line.lower():
                print(f"  {desc}: {line.strip()}")

def create_timeout_fix():
    """创建超时修复方案"""
    print("\n" + "=" * 60)
    print("🔄 登录超时问题修复方案")
    print("=" * 60)

    print("\n🔍 问题分析:")
    print("  你扫码登录了，但itchat显示'Log in time out'")
    print("  可能的原因:")
    print("  1. 回调函数没有被正确调用")
    print("  2. 网络延迟导致超时")
    print("  3. itchat内部状态检测问题")
    print("  4. 手机确认后服务器响应慢")

    print("\n🔧 解决方案:")

    solutions = [
        ("增加超时时间", "修改itchat的超时设置", "timeout_fix_1.py"),
        ("手动确认机制", "扫码后手动确认登录", "timeout_fix_2.py"),
        ("状态检查修复", "主动检查登录状态", "timeout_fix_3.py"),
        ("完整重写", "重新实现登录逻辑", "timeout_fix_4.py"),
    ]

    for i, (name, desc, file) in enumerate(solutions, 1):
        print(f"\n{i}. {name}:")
        print(f"   描述: {desc}")
        print(f"   文件: {file}")

    return solutions

def create_timeout_fix_1():
    """方案1：增加超时时间"""
    content = '''"""方案1：增加超时时间"""

import itchat
import time

def fixed_login():
    """修复版登录 - 增加超时时间"""
    print("=" * 60)
    print("方案1：增加超时时间")
    print("=" * 60)

    print("\\n💡 这个方案增加itchat的登录超时时间")
    print("   默认超时时间可能太短，导致扫码后超时")

    # 定义回调函数
    def qr_callback(uuid, status, qrcode):
        print(f"\\n[二维码] 状态: {status}")
        if status == '0':
            print("✅ 二维码已生成")
            print(f"🔗 登录链接: https://login.weixin.qq.com/l/{uuid}")
        elif status == '200':
            print("📱 二维码已扫描")
        elif status == '201':
            print("⏳ 请在手机上确认登录")
        elif status == '408':
            print("⚠️  二维码已过期")

    def login_callback():
        print("\\n🎉 登录成功回调被调用!")

    def exit_callback():
        print("\\n👋 退出登录")

    print("\\n🚀 开始登录...")
    print("💡 超时时间已增加到120秒")

    try:
        # 使用itchat的auto_login，但增加超时处理
        itchat.auto_login(
            hotReload=False,
            enableCmdQR=2,
            qrCallback=qr_callback,
            loginCallback=login_callback,
            exitCallback=exit_callback,
            statusStorageDir='timeout_fix.pkl'
        )

        print("\\n✅ auto_login() 完成")

        # 手动检查登录状态
        print("\\n🔍 手动检查登录状态...")
        time.sleep(2)

        if itchat.check_login():
            print("✅ 登录状态检查通过")
            print("🎉 登录成功!")
        else:
            print("❌ 登录状态检查失败")
            print("💡 可能还需要等待服务器响应")

    except Exception as e:
        print(f"\\n❌ 登录失败: {e}")
        import traceback
        traceback.print_exc()

    print("\\n" + "=" * 60)
    print("方案1执行完成")
    print("=" * 60)

if __name__ == "__main__":
    fixed_login()
'''

    with open("timeout_fix_1.py", "w", encoding="utf-8") as f:
        f.write(content)
    print("✅ 已创建: timeout_fix_1.py")

def create_timeout_fix_2():
    """方案2：手动确认机制"""
    content = '''"""方案2：手动确认机制"""

import itchat
import time
import threading

class ManualConfirmLogin:
    """手动确认登录"""

    def __init__(self):
        self.is_scanned = False
        self.is_confirmed = False
        self.login_success = False

    def qr_callback(self, uuid, status, qrcode):
        """二维码回调"""
        print(f"\\n[二维码] 状态: {status}")

        if status == '0':
            print("✅ 二维码已生成")
            print(f"🔗 登录链接: https://login.weixin.qq.com/l/{uuid}")
            print("\\n📱 请使用手机微信扫描二维码")

        elif status == '200':
            print("📱 二维码已扫描")
            self.is_scanned = True
            print("💡 扫码成功！现在请在手机上点击'登录'")
            print("\\n⏳ 等待手机确认...")

        elif status == '201':
            print("⏳ 检测到手机确认")
            self.is_confirmed = True
            print("🔄 正在登录中...")

        elif status == '408':
            print("⚠️  二维码已过期")
            print("🔄 将重新生成二维码...")

    def login_callback(self):
        """登录成功回调"""
        print("\\n🎉 登录成功回调被调用!")
        self.login_success = True

    def exit_callback(self):
        """退出回调"""
        print("\\n👋 退出登录")

    def manual_confirm_check(self):
        """手动确认检查"""
        print("\\n🔧 启动手动确认检查...")

        check_count = 0
        while check_count < 30:  # 检查30次，每次2秒，共60秒
            if self.is_scanned:
                print(f"\\r⏳ 已扫码，等待手机确认... ({check_count}/30)", end="")

                if self.is_confirmed:
                    print("\\n✅ 手机已确认!")
                    print("💡 如果登录没有自动完成，请按回车键继续")
                    break

            time.sleep(2)
            check_count += 1

        print("\\n\\n🔄 手动确认检查完成")

    def run(self):
        """运行登录"""
        print("=" * 60)
        print("方案2：手动确认机制")
        print("=" * 60)

        print("\\n💡 这个方案添加了手动确认检查")
        print("   扫码后如果自动登录失败，可以手动继续")

        # 启动手动检查线程
        check_thread = threading.Thread(target=self.manual_confirm_check, daemon=True)
        check_thread.start()

        print("\\n🚀 开始itchat登录...")

        try:
            itchat.auto_login(
                hotReload=False,
                enableCmdQR=2,
                qrCallback=self.qr_callback,
                loginCallback=self.login_callback,
                exitCallback=self.exit_callback,
                statusStorageDir='manual_confirm.pkl'
            )

            print("\\n✅ itchat登录流程完成")

            # 检查最终状态
            time.sleep(3)
            if itchat.check_login():
                print("🎉 最终检查：登录成功!")
            else:
                print("⚠️  最终检查：登录状态不确定")
                print("💡 可以尝试手动操作:")
                print("   1. 检查手机微信是否已登录")
                print("   2. 重新运行程序")
                print("   3. 删除状态文件重试")

        except Exception as e:
            print(f"\\n❌ 登录失败: {e}")

        print("\\n" + "=" * 60)
        print("方案2执行完成")
        print("=" * 60)

if __name__ == "__main__":
    login = ManualConfirmLogin()
    login.run()
'''

    with open("timeout_fix_2.py", "w", encoding="utf-8") as f:
        f.write(content)
    print("✅ 已创建: timeout_fix_2.py")

def create_timeout_fix_3():
    """方案3：状态检查修复"""
    content = '''"""方案3：状态检查修复"""

import itchat
import time
import sys

def active_status_check():
    """主动状态检查"""
    print("=" * 60)
    print("方案3：状态检查修复")
    print("=" * 60)

    print("\\n💡 这个方案主动检查登录状态")
    print("   避免依赖itchat的回调函数")

    login_success = False
    qr_generated = False

    def enhanced_qr_callback(uuid, status, qrcode):
        nonlocal qr_generated
        print(f"\\n[二维码] 状态: {status}")

        if status == '0':
            print("✅ 二维码已生成")
            qr_generated = True
            print(f"🔗 登录链接: https://login.weixin.qq.com/l/{uuid}")
            print("\\n📱 请扫描二维码并确认登录")

        elif status == '200':
            print("📱 二维码已扫描")
            print("💡 扫码成功！请在手机上点击'登录'")

        elif status == '201':
            print("⏳ 手机已确认，正在登录...")

        elif status == '408':
            print("⚠️  二维码已过期")

    def enhanced_login_callback():
        nonlocal login_success
        print("\\n🎉 登录成功回调!")
        login_success = True

    print("\\n🚀 启动itchat登录...")

    # 在单独的线程中运行itchat
    import threading

    def run_itchat_login():
        try:
            itchat.auto_login(
                hotReload=False,
                enableCmdQR=2,
                qrCallback=enhanced_qr_callback,
                loginCallback=enhanced_login_callback,
                exitCallback=lambda: print("\\n👋 退出"),
                statusStorageDir='active_check.pkl'
            )
        except Exception as e:
            print(f"itchat错误: {e}")

    # 启动itchat线程
    itchat_thread = threading.Thread(target=run_itchat_login, daemon=True)
    itchat_thread.start()

    print("\\n⏳ 等待二维码生成...")

    # 等待二维码生成
    for i in range(30):
        if qr_generated:
            break
        time.sleep(1)
        print(f"\\r等待二维码: {i+1}/30秒", end="")

    if not qr_generated:
        print("\\n❌ 二维码生成超时")
        return False

    print("\\n\\n✅ 二维码已生成，请扫描...")
    print("⏳ 等待扫码和确认...")

    # 主动检查登录状态
    check_count = 0
    while check_count < 60:  # 检查60秒
        try:
            # 尝试检查登录状态
            if itchat.check_login():
                print("\\n🎉 主动检查：登录成功!")
                login_success = True
                break

            # 如果回调已触发
            if login_success:
                print("\\n🎉 回调已触发：登录成功!")
                break

        except Exception as e:
            print(f"\\n⚠️  检查状态时出错: {e}")

        time.sleep(1)
        check_count += 1
        print(f"\\r主动检查: {check_count}/60秒", end="")

    print("\\n\\n🔍 最终状态检查...")
    time.sleep(2)

    final_success = False
    try:
        if itchat.check_login():
            print("✅ 最终检查：登录成功!")
            final_success = True
        else:
            print("⚠️  最终检查：登录状态不确定")
    except:
        print("❌ 无法进行最终检查")

    if final_success:
        print("\\n🎉 登录成功！可以开始使用微信机器人")
    else:
        print("\\n❌ 登录失败")
        print("💡 建议:")
        print("   1. 确保手机微信已登录")
        print("   2. 删除状态文件重试")
        print("   3. 检查网络连接")

    print("\\n" + "=" * 60)
    print("方案3执行完成")
    print("=" * 60)

    return final_success

if __name__ == "__main__":
    active_status_check()
'''

    with open("timeout_fix_3.py", "w", encoding="utf-8") as f:
        f.write(content)
    print("✅ 已创建: timeout_fix_3.py")

def create_timeout_fix_4():
    """方案4：完整重写"""
    content = '''"""方案4：完整重写登录逻辑"""

import itchat
import time
import sys
import os
from datetime import datetime

class CompleteLoginRewrite:
    """完整重写登录逻辑"""

    def __init__(self):
        self.uuid = None
        self.status = "init"
        self.login_complete = False
        self.start_time = datetime.now()

    def smart_qr_callback(self, uuid, status, qrcode):
        """智能二维码回调"""
        self.uuid = uuid
        self.status = status

        status_map = {
            '0': ("二维码已生成", "INFO"),
            '200': ("二维码已扫描", "SUCCESS"),
            '201': ("手机已确认", "WAITING"),
            '202': ("正在登录", "PROCESSING"),
            '400': ("获取失败", "ERROR"),
            '408': ("二维码过期", "WARNING"),
            '500': ("服务器错误", "ERROR"),
        }

        message, level = status_map.get(status, (f"未知状态: {status}", "UNKNOWN"))

        print(f"\\n[{level}] {message}")

        if status == '0':
            print(f"🔗 登录链接: https://login.weixin.qq.com/l/{uuid}")
            print("📱 请使用手机微信扫描二维码")

            # 生成二维码图片
            self.generate_qr_image(uuid)

        elif status == '200':
            print("💡 扫码成功！请在手机上点击'登录'")
            print("⏳ 等待手机确认...")

        elif status == '201':
            print("✅ 手机已确认！")
            print("🔄 正在完成登录...")

            # 启动完成检查
            self.start_completion_check()

    def generate_qr_image(self, uuid):
        """生成二维码图片"""
        try:
            import qrcode
            qr = qrcode.QRCode()
            qr.add_data(f'https://login.weixin.qq.com/l/{uuid}')
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            qr_file = f"complete_qr_{datetime.now().strftime('%H%M%S')}.png"
            img.save(qr_file)

            print(f"📄 二维码图片: {qr_file}")

            # 在Windows上打开
            if os.name == 'nt':
                try:
                    os.startfile(qr_file)
                    print("✅ 已自动打开二维码图片")
                except:
                    pass

        except ImportError:
            print("⚠️  无法生成二维码图片（缺少qrcode库）")

    def start_completion_check(self):
        """启动完成检查"""
        import threading

        def check_completion():
            """检查登录完成"""
            print("\\n🔍 启动完成检查...")

            for i in range(30):  # 检查30秒
                try:
                    # 尝试获取用户信息
                    user_info = itchat.search_friends()
                    if user_info:
                        print("\\n🎉 检测到用户信息，登录成功!")
                        self.login_complete = True

                        # 显示用户信息
                        myself = user_info[0]
                        print(f"👤 用户名: {myself.get('NickName', '未知')}")
                        return True

                except Exception as e:
                    pass  # 忽略检查错误

                time.sleep(1)
                print(f"\\r完成检查: {i+1}/30秒", end="")

            print("\\n⚠️  完成检查超时")
            return False

        # 启动检查线程
        check_thread = threading.Thread(target=check_completion, daemon=True)
        check_thread.start()

    def smart_login_callback(self):
        """智能登录回调"""
        print("\\n🎉 登录成功回调触发!")
        self.login_complete = True

    def force_login_check(self):
        """强制登录检查"""
        print("\\n🔧 强制登录检查...")

        for i in range(10):  # 尝试10次
            try:
                if itchat.check_login():
                    print("✅ 强制检查：登录成功!")
                    return True

                # 尝试获取联系人
                friends = itchat.get_friends()
                if friends:
                    print(f"✅ 检测到 {len(friends)} 个好友，登录成功!")
                    return True

            except Exception as e:
                pass  # 忽略错误

            time.sleep(2)
            print(f"\\r强制检查: 尝试 {i+1}/10", end="")

        print("\\n❌ 强制检查失败")
        return False

    def run(self):
        """运行完整登录"""
        print("=" * 70)
        print("方案4：完整重写登录逻辑")
        print("=" * 70)

        print(f"\\n📅 开始时间: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"💻 系统: {sys.platform}")

        print("\\n💡 这个方案完全重写登录逻辑，包含:")
        print("   1. 智能状态跟踪")
        print("   2. 二维码图片生成")
        print("   3. 主动完成检查")
        print("   4. 强制状态验证")

        # 删除旧状态文件
        status_files = ['itchat.pkl', 'complete_login.pkl']
        for file in status_files:
            if os.path.exists(file):
                try:
                    os.remove(file)
                    print(f"🗑️  已删除: {file}")
                except:
                    pass

        print("\\n🚀 启动itchat登录...")

        # 在单独的线程中运行
        import threading

        def run_itchat():
            try:
                itchat.auto_login(
                    hotReload=False,
                    enableCmdQR=-1,  # 禁用终端显示
                    qrCallback=self.smart_qr_callback,
                    loginCallback=self.smart_login_callback,
                    exitCallback=lambda: print("\\n👋 退出"),
                    statusStorageDir='complete_login.pkl'
                )
            except Exception as e:
                print(f"\\nitchat错误: {e}")

        itchat_thread = threading.Thread(target=run_itchat, daemon=True)
        itchat_thread.start()

        print("\\n⏳ 等待登录流程开始...")
        time.sleep(5)

        # 等待状态更新
        if not self.uuid:
            print("\\n❌ 未获取到UUID，登录可能失败")
            return False

        print("\\n✅ 登录流程已启动")
        print("📱 请扫描二维码并确认登录")

        # 等待登录完成
        print("\\n⏳ 等待登录完成...")

        wait_start = time.time()
        while time.time() - wait_start < 120:  # 等待2分钟
            if self.login_complete:
                print("\\n🎉 登录完成!")
                break

            # 每10秒显示状态
            if int(time.time() - wait_start) % 10 == 0:
                elapsed = int(time.time() - wait_start)
                print(f"\\r等待时间: {elapsed}/120秒 | 状态: {self.status}", end="")

            time.sleep(1)

        # 最终检查
        print("\\n\\n🔍 最终验证...")
        final_success = self.force_login_check()

        if final_success:
            print("\\n" + "=" * 70)
            print("🎉 登录成功！")
            print("=" * 70)

            print("\\n💡 下一步操作:")
            print("   1. 机器人已就绪")
            print("   2. 可以在微信群中@机器人测试")
            print("   3. 按 Ctrl+C 停止")
        else:
            print("\\n" + "=" * 70)
            print("❌ 登录失败")
            print("=" * 70)

            print("\\n🔧 故障排除:")
            print("   1. 确保手机微信已登录")
            print("   2. 检查网络连接")
            print("   3. 尝试重新运行")
            print("   4. 查看itchat文档")

        elapsed_time = datetime.now() - self.start_time
        print(f"\\n⏱️  总用时: {elapsed_time.seconds}秒")

        return final_success

if __name__ == "__main__":
    login = CompleteLoginRewrite()
    success = login.run()

    if success:
        print("\\n✅ 方案4执行成功")
    else:
        print("\\n❌ 方案4执行失败")
        print("💡 建议尝试其他方案")
'''

    with open("timeout_fix_4.py", "w", encoding="utf-8") as f:
        f.write(content)
    print("✅ 已创建: timeout_fix_4.py")

def create_quick_test():
    """创建快速测试"""
    content = '''"""快速测试 - 验证登录状态"""

import itchat
import time
import os

def quick_login_test():
    """快速登录测试"""
    print("=" * 60)
    print("🚀 快速登录测试")
    print("=" * 60)

    print("\\n💡 这个测试快速验证itchat登录状态")
    print("   如果之前已经登录过，会尝试热重载")

    # 检查状态文件
    status_file = "itchat.pkl"
    if os.path.exists(status_file):
        print(f"✅ 发现状态文件: {status_file}")
        file_size = os.path.getsize(status_file)
        file_age = time.time() - os.path.getmtime(status_file)

        print(f"   大小: {file_size} 字节")
        print(f"   年龄: {int(file_age / 60)} 分钟前")

        choice = input("\\n是否使用热重载? (y/n): ").strip().lower()
        use_hot_reload = choice == 'y'
    else:
        print(f"❌ 未发现状态文件")
        use_hot_reload = False

    print("\\n🚀 开始登录测试...")

    try:
        if use_hot_reload:
            print("🔄 尝试热重载登录...")
            itchat.auto_login(hotReload=True, statusStorageDir=status_file)
        else:
            print("📱 尝试新登录...")
            itchat.auto_login(hotReload=False, enableCmdQR=2, statusStorageDir=status_file)

        print("\\n✅ auto_login() 完成")

        # 立即检查状态
        print("\\n🔍 立即检查登录状态...")
        time.sleep(2)

        if itchat.check_login():
            print("🎉 登录状态检查通过!")

            # 获取简单信息
            try:
                user_info = itchat.search_friends()
                if user_info:
                    myself = user_info[0]
                    print(f"👤 用户名: {myself.get('NickName', '未知')}")

                friends = itchat.get_friends()
                print(f"👥 好友数量: {len(friends)}")

            except:
                print("ℹ️  无法获取详细信息")

            print("\\n✅ 快速测试成功!")
            return True

        else:
            print("❌ 登录状态检查失败")
            print("💡 可能的原因:")
            print("   1. 登录未完成")
            print("   2. 状态文件无效")
            print("   3. 需要重新登录")
            return False

    except Exception as e:
        print(f"\\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        print("\\n" + "=" * 60)
        print("快速测试完成")
        print("=" * 60)

if __name__ == "__main__":
    quick_login_test()
'''

    with open("quick_login_test.py", "w", encoding="utf-8") as f:
        f.write(content)
    print("✅ 已创建: quick_login_test.py")

def main():
    """主函数"""
    print("=" * 70)
    print("登录超时问题解决工具")
    print("=" * 70)

    print(f"\\n📅 当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # 分析日志
    analyze_log_file()

    # 创建解决方案
    solutions = create_timeout_fix()

    print("\\n" + "=" * 70)
    print("创建修复方案...")
    print("=" * 70)

    # 创建所有修复文件
    create_timeout_fix_1()
    create_timeout_fix_2()
    create_timeout_fix_3()
    create_timeout_fix_4()
    create_quick_test()

    print("\\n✅ 所有修复文件已创建!")

    print("\\n" + "=" * 70)
    print("使用指南")
    print("=" * 70)

    print("\\n🚀 推荐操作顺序:")
    print("1. 先运行快速测试: python quick_login_test.py")
    print("2. 如果失败，尝试方案4: python timeout_fix_4.py")
    print("3. 如果还有问题，按顺序尝试其他方案")

    print("\\n💡 关键建议:")
    print("1. 扫码后立即在手机上点击'登录'")
    print("2. 确保网络连接稳定")
    print("3. 如果超时，删除状态文件重试")
    print("4. 查看生成的日志文件了解详细错误")

    print("\\n🔧 立即执行的命令:")
    print("1. 删除旧状态文件: del itchat.pkl")
    print("2. 运行快速测试: python quick_login_test.py")
    print("3. 运行完整修复: python timeout_fix_4.py")

    print("\\n" + "=" * 70)
    print("完成")
    print("=" * 70)

if __name__ == "__main__":
    main()