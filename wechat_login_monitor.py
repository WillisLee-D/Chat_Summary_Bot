"""微信登录状态监控界面 - 可视化显示登录进度和数据"""

import sys
import os
import time
import threading
from datetime import datetime
import json

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    import streamlit as st
    STREAMLIT_AVAILABLE = True
except ImportError:
    STREAMLIT_AVAILABLE = False
    print("Streamlit未安装，将使用命令行界面")
    print("安装命令: pip install streamlit")

class WeChatLoginMonitor:
    """微信登录状态监控器"""

    def __init__(self):
        self.login_status = {
            "start_time": datetime.now(),
            "current_step": "初始化",
            "qr_status": "等待生成",
            "login_status": "未开始",
            "user_info": None,
            "contacts_count": {"friends": 0, "groups": 0, "chatrooms": 0},
            "error_message": None,
            "last_update": datetime.now()
        }
        self.running = False
        self.monitor_thread = None

    def update_status(self, step, status, data=None):
        """更新状态"""
        self.login_status["current_step"] = step
        self.login_status[step.lower() + "_status"] = status
        if data:
            if step == "用户信息":
                self.login_status["user_info"] = data
            elif step == "联系人统计":
                self.login_status["contacts_count"] = data
        self.login_status["last_update"] = datetime.now()

    def set_error(self, error_message):
        """设置错误信息"""
        self.login_status["error_message"] = error_message
        self.login_status["login_status"] = "失败"

    def start_monitoring(self):
        """开始监控"""
        self.running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()

    def stop_monitoring(self):
        """停止监控"""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)

    def _monitor_loop(self):
        """监控循环"""
        while self.running:
            time.sleep(1)
            # 这里可以添加自动状态检查逻辑

    def get_status_display(self):
        """获取状态显示文本"""
        status = self.login_status
        elapsed = datetime.now() - status["start_time"]

        display = f"""
╔══════════════════════════════════════════════════════════╗
║                 🤖 微信登录状态监控                      ║
╠══════════════════════════════════════════════════════════╣
║ 启动时间: {status["start_time"].strftime('%Y-%m-%d %H:%M:%S')}
║ 运行时长: {elapsed.seconds // 60}分{elapsed.seconds % 60}秒
║ 最后更新: {status["last_update"].strftime('%H:%M:%S')}
╠══════════════════════════════════════════════════════════╣
║ 📋 当前步骤: {status["current_step"]}
║ 🔄 二维码状态: {status.get("qr_status", "未知")}
║ 🔐 登录状态: {status.get("login_status", "未知")}
╠══════════════════════════════════════════════════════════╣"""

        if status["user_info"]:
            display += f"""
║ 👤 用户信息:
║   用户名: {status["user_info"].get("nickname", "未知")}
║   备注名: {status["user_info"].get("remark", "无")}
║"""

        display += f"""
║ 📊 联系人统计:
║   好友: {status["contacts_count"]["friends"]}
║   群组: {status["contacts_count"]["groups"]}
║   聊天室: {status["contacts_count"]["chatrooms"]}
╠══════════════════════════════════════════════════════════╣"""

        if status["error_message"]:
            display += f"""
║ ❌ 错误信息:
║   {status["error_message"]}
╠══════════════════════════════════════════════════════════╣"""

        display += """
║ 💡 操作提示:
║   1. 扫描二维码登录
║   2. 在手机上确认登录
║   3. 等待登录完成
║   按 Ctrl+C 退出监控
╚══════════════════════════════════════════════════════════╝
"""
        return display

def run_command_line_monitor():
    """运行命令行监控界面"""
    monitor = WeChatLoginMonitor()
    monitor.start_monitoring()

    print("启动微信登录状态监控...")
    print("按 Ctrl+C 退出监控")

    try:
        # 模拟登录过程
        steps = [
            ("初始化", "正在检查环境...", 2),
            ("二维码", "生成二维码...", 3),
            ("二维码", "等待扫描...", 5),
            ("二维码", "已扫描，等待确认...", 3),
            ("登录", "正在登录...", 2),
            ("用户信息", "获取用户信息...", 2),
            ("联系人统计", "获取联系人...", 3),
            ("完成", "登录成功!", 1)
        ]

        for step, status, duration in steps:
            monitor.update_status(step, status)
            print("\n" * 3)
            print(monitor.get_status_display())

            # 模拟进度
            for i in range(duration):
                time.sleep(1)
                # 更新运行时长显示
                print("\033[F" * 30)  # 光标上移
                print(monitor.get_status_display())

        print("\n✅ 登录流程模拟完成!")
        print("💡 实际登录时，状态会自动更新")

    except KeyboardInterrupt:
        print("\n\n👋 用户中断监控")
    finally:
        monitor.stop_monitoring()

def run_streamlit_monitor():
    """运行Streamlit监控界面"""
    st.set_page_config(
        page_title="微信登录状态监控",
        page_icon="🤖",
        layout="wide"
    )

    st.title("🤖 微信登录状态监控")
    st.markdown("---")

    # 初始化状态
    if 'monitor' not in st.session_state:
        st.session_state.monitor = WeChatLoginMonitor()
        st.session_state.monitor.start_monitoring()

    monitor = st.session_state.monitor
    status = monitor.login_status

    # 创建两列布局
    col1, col2 = st.columns([2, 1])

    with col1:
        # 状态概览
        st.subheader("📊 登录状态概览")

        # 进度条
        progress_steps = ["初始化", "二维码", "登录", "用户信息", "联系人统计", "完成"]
        current_step_index = progress_steps.index(status["current_step"]) if status["current_step"] in progress_steps else 0
        progress = (current_step_index + 1) / len(progress_steps)

        st.progress(progress)
        st.caption(f"当前步骤: {status['current_step']} ({int(progress * 100)}%)")

        # 状态卡片
        cols = st.columns(3)
        with cols[0]:
            st.metric("二维码状态", status.get("qr_status", "未知"))
        with cols[1]:
            st.metric("登录状态", status.get("login_status", "未知"))
        with cols[2]:
            elapsed = datetime.now() - status["start_time"]
            st.metric("运行时长", f"{elapsed.seconds // 60}:{elapsed.seconds % 60:02d}")

        # 详细信息
        st.subheader("📋 详细信息")
        details_expander = st.expander("查看详细状态", expanded=True)
        with details_expander:
            st.json(status, expanded=False)

    with col2:
        # 联系人统计
        st.subheader("👥 联系人统计")
        contacts = status["contacts_count"]

        if contacts["friends"] > 0 or contacts["groups"] > 0:
            st.metric("好友数量", contacts["friends"])
            st.metric("群组数量", contacts["groups"])
            st.metric("聊天室数量", contacts["chatrooms"])

            # 饼图
            if contacts["friends"] + contacts["groups"] > 0:
                import plotly.graph_objects as go
                fig = go.Figure(data=[go.Pie(
                    labels=['好友', '群组'],
                    values=[contacts["friends"], contacts["groups"]],
                    hole=.3
                )])
                fig.update_layout(title="联系人分布")
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("尚未获取联系人信息")

        # 用户信息
        if status["user_info"]:
            st.subheader("👤 用户信息")
            user = status["user_info"]
            st.write(f"**用户名**: {user.get('nickname', '未知')}")
            if user.get('remark'):
                st.write(f"**备注名**: {user.get('remark')}")

    # 错误信息显示
    if status["error_message"]:
        st.error(f"❌ 错误: {status['error_message']}")

    # 操作按钮
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🔄 刷新状态", use_container_width=True):
            st.rerun()
    with col2:
        if st.button("📋 导出日志", use_container_width=True):
            log_data = {
                "export_time": datetime.now().isoformat(),
                "login_status": status
            }
            st.download_button(
                label="下载JSON",
                data=json.dumps(log_data, indent=2, ensure_ascii=False),
                file_name=f"wechat_login_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    with col3:
        if st.button("🚪 退出监控", use_container_width=True):
            monitor.stop_monitoring()
            st.success("监控已停止")
            st.stop()

    # 自动刷新
    time.sleep(2)
    st.rerun()

def main():
    """主函数"""
    print("微信登录状态监控工具")
    print("=" * 50)
    print("1. 命令行监控界面")
    print("2. Web可视化界面 (需要Streamlit)")
    print("=" * 50)

    choice = input("请选择界面类型 (1/2): ").strip()

    if choice == "1":
        run_command_line_monitor()
    elif choice == "2" and STREAMLIT_AVAILABLE:
        print("启动Web监控界面...")
        print("访问 http://localhost:8501 查看")
        os.system(f"{sys.executable} -m streamlit run {__file__}")
    elif choice == "2" and not STREAMLIT_AVAILABLE:
        print("❌ Streamlit未安装，使用命令行界面")
        print("💡 安装命令: pip install streamlit")
        run_command_line_monitor()
    else:
        print("❌ 无效选择，使用命令行界面")
        run_command_line_monitor()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "web" and STREAMLIT_AVAILABLE:
        run_streamlit_monitor()
    else:
        main()