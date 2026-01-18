"""修复版微信登录 - 解决二维码显示问题"""

import sys
import os
import logging
import time
import webbrowser
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('fixed_login.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

class FixedWeChatLogin:
    """修复版微信登录"""

    def __init__(self):
        self.qr_code_url = None
        self.qr_code_file = None
        self.login_status = "未开始"
        self.last_update = datetime.now()

    def display_qr_code(self, uuid):
        """显示二维码（修复版）"""
        print("\n" + "=" * 60)
        print("📱 微信登录二维码")
        print("=" * 60)

        # 生成登录URL
        login_url = f"https://login.weixin.qq.com/l/{uuid}"
        self.qr_code_url = login_url

        print(f"\n🔗 登录链接: {login_url}")
        print("💡 可以使用以下方式登录:")

        # 方式1: 生成二维码图片
        try:
            import qrcode
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(login_url)
            qr.make(fit=True)

            # 保存为图片
            self.qr_code_file = f"wechat_login_qr_{datetime.now().strftime('%H%M%S')}.png"
            img = qr.make_image(fill_color="black", back_color="white")
            img.save(self.qr_code_file)

            print(f"\n1. 📄 二维码图片: {self.qr_code_file}")
            print(f"    💡 打开图片文件扫描二维码")
            print(f"    📍 文件路径: {os.path.abspath(self.qr_code_file)}")

            # 尝试在Windows上打开图片
            if os.name == 'nt':  # Windows
                try:
                    os.startfile(self.qr_code_file)
                    print("    ✅ 已自动打开二维码图片")
                except:
                    pass

        except ImportError:
            print("\n⚠️  qrcode库未安装，无法生成二维码图片")
            print("🔧 安装命令: pip install qrcode[pil]")

        # 方式2: 显示终端二维码（如果支持）
        print("\n2. 🖥️  终端二维码:")
        try:
            # 简单的文本二维码
            print("   扫描以下链接二维码:")
            print(f"   {login_url}")
            print("\n   或者复制链接到浏览器打开")
        except:
            pass

        # 方式3: 提供手动输入选项
        print("\n3. 📝 手动登录:")
        print("   a. 打开手机微信")
        print("   b. 点击右上角'+' -> 扫一扫")
        print("   c. 扫描上面的二维码图片")
        print("   d. 在手机上点击'登录'确认")

        print("\n" + "=" * 60)
        print("⏳ 等待扫描和确认...")

    def qr_callback(self, uuid, status, qrcode):
        """二维码回调函数（修复版）"""
        self.last_update = datetime.now()

        status_map = {
            '0': "二维码已生成",
            '200': "二维码已扫描",
            '201': "请在手机上确认登录",
            '202': "正在登录...",
            '400': "二维码获取失败",
            '408': "二维码已过期",
            '500': "服务器错误",
            '501': "登录环境异常",
            '502': "账号异常",
            '503': "操作频繁",
            '504': "登录超时"
        }

        message = status_map.get(status, f"未知状态: {status}")
        print(f"\n[状态更新] {message}")

        if status == '0':
            self.login_status = "等待扫描"
            self.display_qr_code(uuid)

        elif status == '200':
            self.login_status = "已扫描，等待确认"
            print("✅ 二维码已扫描")
            print("📱 请在手机上点击'登录'按钮")

        elif status == '201':
            self.login_status = "等待手机确认"
            print("⏳ 等待手机确认...")
            print("📱 检查手机微信，点击'登录'确认")

        elif status == '202':
            self.login_status = "正在登录"
            print("🔄 正在登录中...")

        elif status == '408':
            self.login_status = "二维码过期"
            print("⚠️  二维码已过期")
            print("🔄 将生成新的二维码...")

            # 清理旧二维码文件
            if self.qr_code_file and os.path.exists(self.qr_code_file):
                try:
                    os.remove(self.qr_code_file)
                    print(f"🗑️  已删除过期二维码: {self.qr_code_file}")
                except:
                    pass

    def login_callback(self):
        """登录成功回调"""
        self.login_status = "登录成功"
        self.last_update = datetime.now()

        print("\n" + "=" * 60)
        print("🎉 微信登录成功!")
        print("=" * 60)

        try:
            import itchat

            # 获取用户信息
            user_info = itchat.search_friends()
            if user_info:
                myself = user_info[0]
                print(f"👤 用户名: {myself.get('NickName', '未知')}")
                print(f"🆔 UserName: {myself.get('UserName', '未知')[:20]}...")

            # 获取联系人统计
            friends = itchat.get_friends(update=True)
            chatrooms = itchat.get_chatrooms(update=True)
            groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]

            print(f"\n📊 联系人统计:")
            print(f"  好友: {len(friends)}")
            print(f"  聊天室: {len(chatrooms)}")
            print(f"  群组: {len(groups)}")

            if groups:
                print(f"\n📋 群组列表 (前5个):")
                for i, group in enumerate(groups[:5]):
                    group_name = group.get('NickName', '未知群组')
                    print(f"  {i+1}. {group_name}")

        except Exception as e:
            print(f"ℹ️  详细信息获取失败: {e}")

        print("\n💡 下一步操作:")
        print("   1. 机器人会自动开始监听消息")
        print("   2. 可以在微信群中@机器人测试")
        print("   3. 按 Ctrl+C 停止机器人")

        print("\n" + "=" * 60)

        # 清理二维码文件
        self.cleanup_qr_files()

    def exit_callback(self):
        """退出回调"""
        self.login_status = "已退出"
        print("\n👋 微信已退出登录")
        self.cleanup_qr_files()

    def cleanup_qr_files(self):
        """清理二维码文件"""
        if self.qr_code_file and os.path.exists(self.qr_code_file):
            try:
                os.remove(self.qr_code_file)
                logger.info(f"已清理二维码文件: {self.qr_code_file}")
            except:
                pass

    def run_login(self):
        """运行登录"""
        print("=" * 60)
        print("🤖 修复版微信登录")
        print("=" * 60)

        print(f"\n📅 开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📁 工作目录: {os.getcwd()}")
        print(f"🐍 Python版本: {sys.version[:50]}...")

        try:
            import itchat

            # 检查状态文件
            status_file = "itchat.pkl"
            if os.path.exists(status_file):
                file_size = os.path.getsize(status_file)
                file_age = (datetime.now() - datetime.fromtimestamp(os.path.getmtime(status_file))).days
                print(f"\n📄 发现状态文件: {status_file}")
                print(f"   大小: {file_size} 字节")
                print(f"   年龄: {file_age} 天")

                choice = input("\n是否删除状态文件重新登录? (y/n): ").strip().lower()
                if choice == 'y':
                    os.remove(status_file)
                    print("✅ 已删除状态文件")
                else:
                    print("ℹ️  保留状态文件，尝试热重载")

            print("\n🚀 开始登录流程...")

            # 设置登录参数
            login_params = {
                'hotReload': True,  # 先尝试热重载
                'statusStorageDir': 'itchat.pkl',
                'enableCmdQR': -1,  # 禁用itchat的终端二维码显示
                'qrCallback': self.qr_callback,
                'loginCallback': self.login_callback,
                'exitCallback': self.exit_callback
            }

            print("\n🔧 登录参数:")
            print(f"   热重载: {login_params['hotReload']}")
            print(f"   状态文件: {login_params['statusStorageDir']}")
            print(f"   终端二维码: 禁用（使用图片文件替代）")

            print("\n" + "=" * 60)
            print("⏳ 正在初始化登录...")

            # 运行登录
            itchat.auto_login(**login_params)

            print("\n✅ 登录流程完成")
            print("🤖 微信机器人已就绪")

            # 保持运行
            print("\n⏳ 保持运行，按 Ctrl+C 退出...")
            itchat.run()

        except ImportError as e:
            print(f"\n❌ 无法导入itchat: {e}")
            print("🔧 安装命令: pip install itchat")
            return False

        except KeyboardInterrupt:
            print("\n\n👋 用户中断")
            return True

        except Exception as e:
            print(f"\n❌ 登录失败: {e}")
            import traceback
            traceback.print_exc()
            return False

        finally:
            self.cleanup_qr_files()
            print("\n" + "=" * 60)
            print("登录会话结束")
            print("=" * 60)

def test_simple_login():
    """简单测试登录"""
    print("\n" + "=" * 60)
    print("简单微信登录测试")
    print("=" * 60)

    print("\n💡 这个测试使用最简单的itchat登录方式")
    print("📱 如果二维码显示有问题，会提供替代方案")

    try:
        import itchat

        print("\n🚀 开始简单登录...")

        # 最简单的登录方式
        itchat.auto_login(
            hotReload=False,
            enableCmdQR=2,  # 尝试终端显示
            statusStorageDir='simple_test.pkl'
        )

        print("\n✅ 登录成功!")

        # 简单测试
        friends = itchat.get_friends()
        print(f"👥 好友数量: {len(friends)}")

        return True

    except Exception as e:
        print(f"\n❌ 简单登录失败: {e}")
        return False

def main():
    """主函数"""
    print("微信登录修复工具")
    print("=" * 60)
    print("1. 修复版登录（推荐，解决二维码问题）")
    print("2. 简单测试登录（快速测试）")
    print("3. 退出")
    print("=" * 60)

    choice = input("\n请选择 (1/2/3): ").strip()

    if choice == "1":
        login = FixedWeChatLogin()
        login.run_login()
    elif choice == "2":
        test_simple_login()
    else:
        print("退出")

if __name__ == "__main__":
    main()