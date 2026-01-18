#!/usr/bin/env python3
"""ITSM微信机器人启动脚本"""

import sys
import os
import logging
import argparse

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import settings

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_streamlit():
    """运行Streamlit管理界面"""
    try:
        import subprocess
        import webbrowser
        import time

        # 启动Streamlit
        cmd = [sys.executable, "-m", "streamlit", "run", "app.py", "--server.port", "8502"]
        process = subprocess.Popen(cmd)

        logger.info("Streamlit管理界面启动中...")
        logger.info(f"访问地址: http://localhost:8502")

        # 等待服务器启动
        time.sleep(3)

        # 尝试打开浏览器
        try:
            webbrowser.open("http://localhost:8502")
        except:
            pass

        # 等待进程结束
        process.wait()

    except Exception as e:
        logger.error(f"启动Streamlit失败: {e}")
        sys.exit(1)


def run_wechat_bot():
    """运行微信机器人"""
    try:
        from src.wechat.client import wechat_client

        logger.info("启动微信机器人...")
        wechat_client.start()

        # 保持运行
        import time
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        logger.info("收到中断信号，停止微信机器人...")
        from src.wechat.client import wechat_client
        wechat_client.stop()
    except Exception as e:
        logger.error(f"运行微信机器人失败: {e}")
        sys.exit(1)


def run_all():
    """同时运行所有组件"""
    try:
        import threading
        import time

        # 启动Streamlit
        streamlit_thread = threading.Thread(target=run_streamlit, daemon=True)
        streamlit_thread.start()

        # 等待Streamlit启动
        time.sleep(5)

        # 启动微信机器人
        run_wechat_bot()

    except KeyboardInterrupt:
        logger.info("收到中断信号，停止所有组件...")
    except Exception as e:
        logger.error(f"运行所有组件失败: {e}")
        sys.exit(1)


def show_status():
    """显示系统状态"""
    try:
        from src.database.db_handler import db_handler
        from src.wechat.client import wechat_client

        print("=" * 50)
        print("ITSM微信机器人系统状态")
        print("=" * 50)

        # 数据库状态
        try:
            db_handler.init_db()
            print("✅ 数据库: 正常")
        except Exception as e:
            print(f"❌ 数据库: 异常 - {e}")

        # 微信客户端状态
        status = wechat_client.get_status()
        print(f"🤖 微信机器人: {'运行中' if status['is_running'] else '已停止'}")
        print(f"📱 登录状态: {'已登录' if status['is_logged_in'] else '未登录'}")

        # AI配置状态
        print(f"🧠 AI服务: {settings.AI_PROVIDER}")
        if settings.AI_PROVIDER == "openai" and settings.OPENAI_API_KEY:
            print("✅ OpenAI API Key: 已配置")
        elif settings.AI_PROVIDER == "claude" and settings.CLAUDE_API_KEY:
            print("✅ Claude API Key: 已配置")
        else:
            print("⚠️  AI API Key: 未配置")

        # ITSM配置状态
        print(f"🎫 ITSM系统: {settings.ITSM_SYSTEM}")
        if settings.ITSM_API_URL:
            print("✅ ITSM API地址: 已配置")
        else:
            print("⚠️  ITSM API地址: 未配置")

        print("=" * 50)

    except Exception as e:
        print(f"获取状态失败: {e}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="ITSM微信机器人管理系统")
    parser.add_argument(
        "command",
        choices=["web", "bot", "all", "status", "init"],
        help="运行命令: web(管理界面), bot(微信机器人), all(全部), status(状态), init(初始化)"
    )

    args = parser.parse_args()

    if args.command == "web":
        run_streamlit()
    elif args.command == "bot":
        run_wechat_bot()
    elif args.command == "all":
        run_all()
    elif args.command == "status":
        show_status()
    elif args.command == "init":
        from src.database.db_handler import db_handler
        db_handler.init_db()
        print("✅ 数据库初始化完成")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()