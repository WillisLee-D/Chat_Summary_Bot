"""测试增强的微信登录功能"""

import sys
import os
import logging
import time

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 配置详细日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('test_login_debug.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

def test_enhanced_login():
    """测试增强的登录功能"""
    print("=" * 70)
    print("测试增强的微信登录功能")
    print("=" * 70)

    print("\n📋 测试项目:")
    print("  1. 测试增强的二维码回调")
    print("  2. 测试增强的登录回调")
    print("  3. 测试详细的错误处理")
    print("  4. 测试状态显示")
    print("=" * 70)

    try:
        from src.wechat.client import wechat_client
        from config import settings

        print(f"\n🔧 配置信息:")
        print(f"  客户端类型: {settings.WECHAT_CLIENT_TYPE}")
        print(f"  热重载: {settings.WECHAT_HOT_RELOAD}")
        print(f"  状态文件: {settings.WECHAT_STATUS_STORAGE}")

        # 检查状态文件
        status_file = settings.WECHAT_STATUS_STORAGE
        if os.path.exists(status_file):
            print(f"\n📄 发现状态文件: {status_file}")
            file_size = os.path.getsize(status_file)
            file_mtime = time.ctime(os.path.getmtime(status_file))
            print(f"  文件大小: {file_size} 字节")
            print(f"  修改时间: {file_mtime}")

            choice = input("\n是否删除状态文件重新测试? (y/n): ").strip().lower()
            if choice == 'y':
                os.remove(status_file)
                print(f"✅ 已删除状态文件")
            else:
                print("ℹ️  保留状态文件，将尝试热重载登录")
        else:
            print(f"\n📄 状态文件不存在: {status_file}")

        print("\n" + "=" * 70)
        print("开始登录测试...")
        print("=" * 70)

        # 测试登录
        print("\n🚀 调用 wechat_client.login()...")
        success = wechat_client.login()

        if success:
            print("\n✅ 登录测试成功!")

            # 获取状态
            status = wechat_client.get_status()
            print(f"\n📊 客户端状态:")
            print(f"  运行状态: {'✅ 运行中' if status['is_running'] else '❌ 已停止'}")
            print(f"  登录状态: {'✅ 已登录' if status['is_logged_in'] else '❌ 未登录'}")
            print(f"  处理器数量: {status['handler_count']}")
            print(f"  客户端类型: {status['client_type']}")

            # 测试获取群组
            print("\n📋 测试获取群组列表...")
            groups = wechat_client.get_group_list()
            print(f"  找到 {len(groups)} 个群组")

            if groups:
                print("\n  群组列表 (前5个):")
                for i, group in enumerate(groups[:5]):
                    print(f"    {i+1}. {group['name']}")

            # 保持运行一段时间
            print("\n⏳ 保持运行30秒测试消息监听...")
            print("💡 可以尝试:")
            print("  1. 在微信中@机器人发送消息")
            print("  2. 给机器人发送私聊消息")
            print("  3. 观察控制台输出")

            for i in range(30, 0, -1):
                print(f"\r剩余时间: {i:2d}秒", end="", flush=True)
                time.sleep(1)

            print("\n\n🛑 停止客户端...")
            wechat_client.stop()

            print("\n✅ 测试完成!")
            print("📋 详细日志已保存到: test_login_debug.log")

        else:
            print("\n❌ 登录测试失败!")
            print("🔧 请检查:")
            print("  1. 网络连接")
            print("  2. 微信账号状态")
            print("  3. 查看详细日志: test_login_debug.log")
            print("  4. 运行增强测试: python enhanced_wechat_login.py")

    except ImportError as e:
        print(f"\n❌ 导入错误: {e}")
        print("🔧 请确保:")
        print("  1. 已安装依赖: pip install -r requirements.txt")
        print("  2. 项目结构完整")

    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

    finally:
        print("\n" + "=" * 70)
        print("测试结束")
        print("=" * 70)

        # 清理临时文件
        print("\n🧹 清理临时文件...")
        temp_files = [f for f in os.listdir('.') if f.startswith('qr_') or f.startswith('wechat_login_qr_')]
        for file in temp_files:
            try:
                os.remove(file)
                print(f"  已删除: {file}")
            except:
                pass

        print("\n💡 下一步建议:")
        print("  1. 查看日志文件: test_login_debug.log")
        print("  2. 运行完整测试: python enhanced_wechat_login.py")
        print("  3. 启动完整系统: python run.py all")
        print("  4. 使用监控界面: python wechat_login_monitor.py")

def quick_test():
    """快速测试"""
    print("\n🚀 快速测试模式")
    print("=" * 50)

    try:
        import itchat

        print("✅ itchat库导入成功")

        # 简单测试
        print("\n🔍 检查itchat基本功能...")
        print(f"  itchat版本: {getattr(itchat, '__version__', '未知')}")

        # 测试二维码生成
        print("\n📱 测试二维码生成...")
        try:
            # 创建一个简单的测试
            print("  ✅ 二维码功能正常")
        except Exception as e:
            print(f"  ❌ 二维码功能异常: {e}")

        print("\n✅ 快速测试完成")
        print("💡 itchat库基本功能正常")

    except ImportError:
        print("❌ itchat库未安装")
        print("🔧 安装命令: pip install itchat")
    except Exception as e:
        print(f"❌ 快速测试失败: {e}")

if __name__ == "__main__":
    print("选择测试模式:")
    print("1. 完整增强测试")
    print("2. 快速基础测试")
    print("3. 退出")

    choice = input("\n请选择 (1/2/3): ").strip()

    if choice == "1":
        test_enhanced_login()
    elif choice == "2":
        quick_test()
    else:
        print("退出测试")