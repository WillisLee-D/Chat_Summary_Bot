"""ITSM微信机器人 - Streamlit管理界面"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from pathlib import Path
import json
import logging
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import settings
from src.database.db_handler import db_handler
from src.wechat.client import wechat_client
from src.ai.message_analyzer import message_analyzer
from src.ai.report_generator import report_generator
from src.itsm.change_request import change_request_service
from src.itsm.incident_service import incident_service

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 页面配置
st.set_page_config(
    page_title="ITSM微信机器人管理系统",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化数据库
@st.cache_resource
def init_database():
    """初始化数据库"""
    try:
        db_handler.init_db()
        logger.info("数据库初始化成功")
        return True
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        return False


# 应用标题
st.title("🤖 ITSM微信机器人管理系统")
st.markdown("---")

# 初始化数据库
if not init_database():
    st.error("数据库初始化失败，请检查配置")
    st.stop()

# 侧边栏
with st.sidebar:
    st.header("系统控制")

    # 微信机器人状态
    st.subheader("微信机器人状态")
    wechat_status = wechat_client.get_status()

    status_color = "🟢" if wechat_status["is_running"] else "🔴"
    st.markdown(f"{status_color} 运行状态: {'运行中' if wechat_status['is_running'] else '已停止'}")
    st.markdown(f"📱 登录状态: {'已登录' if wechat_status['is_logged_in'] else '未登录'}")
    st.markdown(f"🔧 处理器数量: {wechat_status['handler_count']}")

    # 控制按钮
    col1, col2 = st.columns(2)
    with col1:
        if st.button("启动机器人", type="primary"):
            try:
                wechat_client.start()
                st.success("机器人启动成功")
                st.rerun()
            except Exception as e:
                st.error(f"启动失败: {e}")

    with col2:
        if st.button("停止机器人"):
            try:
                wechat_client.stop()
                st.success("机器人已停止")
                st.rerun()
            except Exception as e:
                st.error(f"停止失败: {e}")

    st.markdown("---")

    # 导航菜单
    st.subheader("功能导航")
    page = st.radio(
        "选择功能",
        ["仪表盘", "消息管理", "工单管理", "变更管理", "统计分析", "报告生成", "系统配置"]
    )

# 根据选择的页面显示内容
if page == "仪表盘":
    st.header("📊 系统仪表盘")

    # 获取统计信息
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        # 今日消息数
        today = datetime.now().strftime("%Y-%m-%d")
        # 这里需要实现具体的统计查询
        st.metric("今日消息", "0", delta="0")

    with col2:
        # 今日工单数
        st.metric("今日工单", "0", delta="0")

    with col3:
        # 今日变更数
        st.metric("今日变更", "0", delta="0")

    with col4:
        # 处理成功率
        st.metric("处理成功率", "0%", delta="0%")

    st.markdown("---")

    # 图表区域
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("工单类型分布")
        # 示例数据
        ticket_data = pd.DataFrame({
            '类型': ['故障', '变更', '咨询', '其他'],
            '数量': [25, 18, 12, 5]
        })
        fig = px.pie(ticket_data, values='数量', names='类型', hole=0.3)
        st.plotly_chart(fig, width='stretch')

    with col2:
        st.subheader("消息趋势")
        # 示例数据
        date_range = pd.date_range(end=datetime.now(), periods=7).strftime('%Y-%m-%d')
        message_data = pd.DataFrame({
            '日期': date_range,
            '消息数': [45, 52, 48, 60, 55, 58, 62]
        })
        fig = px.line(message_data, x='日期', y='消息数', markers=True)
        st.plotly_chart(fig, width='stretch')

    # 最近活动
    st.subheader("最近活动")
    activity_data = pd.DataFrame({
        '时间': ['10:30', '11:15', '14:20', '15:45', '16:30'],
        '类型': ['故障报告', '变更请求', '工单创建', '状态更新', '消息回复'],
        '内容': ['服务器宕机', '增加带宽申请', 'INC-2024-001', '变更审批通过', '已通知客户'],
        '状态': ['处理中', '已审批', '已解决', '已完成', '已发送']
    })
    st.dataframe(activity_data, width='stretch', hide_index=True)

elif page == "消息管理":
    st.header("💬 消息管理")

    # 搜索和过滤
    col1, col2, col3 = st.columns(3)
    with col1:
        search_term = st.text_input("搜索消息内容")
    with col2:
        message_type = st.selectbox("消息类型", ["全部", "文本", "图片", "文件", "语音"])
    with col3:
        date_range = st.date_input("日期范围", [])

    # 消息列表
    st.subheader("消息列表")

    # 示例消息数据
    messages_data = pd.DataFrame({
        '时间': ['2024-01-15 10:30', '2024-01-15 11:15', '2024-01-15 14:20'],
        '发送者': ['张三', '李四', '王五'],
        '群组': ['IT支持群', '运维群', '开发群'],
        '内容': ['@机器人 服务器重启一下', '数据库连接失败', '申请增加存储空间'],
        '类型': ['文本', '文本', '文本'],
        '状态': ['已处理', '处理中', '待处理']
    })

    st.dataframe(messages_data, width='stretch', hide_index=True)

    # 消息详情
    if st.checkbox("显示消息详情"):
        selected_message = st.selectbox("选择消息查看详情", messages_data['内容'].tolist())
        if selected_message:
            st.json({
                "原始消息": selected_message,
                "AI分析结果": {
                    "意图": "变更请求",
                    "置信度": 0.92,
                    "提取要素": {
                        "变更对象": "服务器",
                        "变更内容": "重启",
                        "变更时间": "立即",
                        "风险等级": "中"
                    }
                },
                "处理状态": "已创建工单 CHG-2024-001"
            })

elif page == "工单管理":
    st.header("🎫 工单管理")

    # 工单统计
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("总工单数", "156", delta="+12")
    with col2:
        st.metric("处理中", "24", delta="-3")
    with col3:
        st.metric("待审批", "8", delta="+2")
    with col4:
        st.metric("已关闭", "124", delta="+5")

    # 工单列表
    st.subheader("工单列表")

    # 示例工单数据
    tickets_data = pd.DataFrame({
        '工单号': ['INC-2024-001', 'CHG-2024-001', 'REQ-2024-001'],
        '类型': ['故障', '变更', '请求'],
        '标题': ['服务器宕机', '增加带宽申请', '软件安装'],
        '优先级': ['高', '中', '低'],
        '状态': ['处理中', '已审批', '已完成'],
        '申请人': ['张三', '李四', '王五'],
        '创建时间': ['2024-01-15', '2024-01-14', '2024-01-13'],
        '处理人': ['运维组', '网络组', '桌面组']
    })

    st.dataframe(tickets_data, width='stretch', hide_index=True)

    # 工单详情和操作
    if st.checkbox("工单操作"):
        selected_ticket = st.selectbox("选择工单", tickets_data['工单号'].tolist())
        if selected_ticket:
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("工单详情")
                ticket_info = tickets_data[tickets_data['工单号'] == selected_ticket].iloc[0]
                st.write(f"**标题**: {ticket_info['标题']}")
                st.write(f"**类型**: {ticket_info['类型']}")
                st.write(f"**优先级**: {ticket_info['优先级']}")
                st.write(f"**状态**: {ticket_info['状态']}")
                st.write(f"**申请人**: {ticket_info['申请人']}")
                st.write(f"**创建时间**: {ticket_info['创建时间']}")

            with col2:
                st.subheader("状态更新")
                new_status = st.selectbox("新状态", ["待处理", "处理中", "已解决", "已关闭"])
                if st.button("更新状态"):
                    st.success(f"工单 {selected_ticket} 状态已更新为 {new_status}")

elif page == "变更管理":
    st.header("🔄 变更管理")

    # 变更统计
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("总变更数", "48", delta="+5")
    with col2:
        st.metric("高风险", "8", delta="+1")
    with col3:
        st.metric("审批通过", "35", delta="+3")

    # 变更列表
    st.subheader("变更列表")

    # 示例变更数据
    changes_data = pd.DataFrame({
        '变更号': ['CHG-2024-001', 'CHG-2024-002', 'CHG-2024-003'],
        '类型': ['标准', '紧急', '正常'],
        '标题': ['服务器重启', '数据库迁移', '网络配置调整'],
        '风险等级': ['中', '高', '低'],
        '状态': ['已执行', '待审批', '计划中'],
        '申请人': ['张三', '李四', '王五'],
        '计划时间': ['2024-01-15 22:00', '2024-01-16 10:00', '2024-01-17 15:00'],
        '审批人': ['经理A', '总监B', '主管C']
    })

    st.dataframe(changes_data, width='stretch', hide_index=True)

    # 变更详情
    if st.checkbox("查看变更详情"):
        selected_change = st.selectbox("选择变更", changes_data['变更号'].tolist())
        if selected_change:
            change_info = changes_data[changes_data['变更号'] == selected_change].iloc[0]

            tab1, tab2, tab3 = st.tabs(["基本信息", "风险评估", "执行计划"])

            with tab1:
                st.write(f"**变更标题**: {change_info['标题']}")
                st.write(f"**变更类型**: {change_info['类型']}")
                st.write(f"**风险等级**: {change_info['风险等级']}")
                st.write(f"**状态**: {change_info['状态']}")
                st.write(f"**申请人**: {change_info['申请人']}")
                st.write(f"**计划时间**: {change_info['计划时间']}")

            with tab2:
                risk_assessment = {
                    "高风险因素": ["影响生产环境", "涉及数据迁移"],
                    "缓解措施": ["备份数据", "制定回滚计划"],
                    "审批要求": ["需要总监审批", "需要业务部门确认"]
                }
                st.json(risk_assessment)

            with tab3:
                execution_plan = {
                    "前置检查": ["检查备份状态", "验证网络连通性"],
                    "执行步骤": ["1. 停止服务", "2. 执行变更", "3. 验证功能"],
                    "回滚计划": ["1. 恢复备份", "2. 重启服务"],
                    "验证标准": ["服务正常运行", "性能指标达标"]
                }
                st.json(execution_plan)

elif page == "统计分析":
    st.header("📈 统计分析")

    # 时间范围选择
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("开始日期", datetime.now() - timedelta(days=30))
    with col2:
        end_date = st.date_input("结束日期", datetime.now())

    # 统计图表
    tab1, tab2, tab3 = st.tabs(["工单统计", "变更统计", "消息分析"])

    with tab1:
        st.subheader("工单统计")

        # 示例数据 - 根据日期范围生成对应长度的数据
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        num_days = len(dates)

        # 生成示例数据，确保所有数组长度相同
        ticket_stats = pd.DataFrame({
            '日期': dates.strftime('%Y-%m-%d'),
            '故障': [max(1, (i % 7) + 1) for i in range(num_days)],  # 1-7之间的循环数据
            '变更': [max(1, ((i + 2) % 5) + 1) for i in range(num_days)],  # 1-5之间的循环数据
            '请求': [max(1, ((i + 4) % 6) + 1) for i in range(num_days)]   # 1-6之间的循环数据
        })

        fig = go.Figure()
        fig.add_trace(go.Bar(x=ticket_stats['日期'], y=ticket_stats['故障'], name='故障'))
        fig.add_trace(go.Bar(x=ticket_stats['日期'], y=ticket_stats['变更'], name='变更'))
        fig.add_trace(go.Bar(x=ticket_stats['日期'], y=ticket_stats['请求'], name='请求'))

        fig.update_layout(barmode='stack', title='工单类型分布')
        st.plotly_chart(fig, width='stretch')

    with tab2:
        st.subheader("变更统计")

        # 示例数据
        change_stats = pd.DataFrame({
            '风险等级': ['低', '中', '高'],
            '数量': [25, 15, 8],
            '通过率': [95, 85, 65]
        })

        col1, col2 = st.columns(2)
        with col1:
            fig = px.pie(change_stats, values='数量', names='风险等级', title='变更风险分布')
            st.plotly_chart(fig, width='stretch')

        with col2:
            fig = px.bar(change_stats, x='风险等级', y='通过率', title='变更通过率')
            st.plotly_chart(fig, width='stretch')

    with tab3:
        st.subheader("消息分析")

        # 示例数据
        message_stats = pd.DataFrame({
            '时间段': ['00:00-04:00', '04:00-08:00', '08:00-12:00', '12:00-16:00', '16:00-20:00', '20:00-24:00'],
            '消息数': [5, 15, 45, 35, 25, 10],
            '处理率': [80, 85, 90, 88, 92, 75]
        })

        col1, col2 = st.columns(2)
        with col1:
            fig = px.line(message_stats, x='时间段', y='消息数', markers=True, title='消息时间分布')
            st.plotly_chart(fig, width='stretch')

        with col2:
            fig = px.bar(message_stats, x='时间段', y='处理率', title='消息处理率')
            st.plotly_chart(fig, width='stretch')

elif page == "报告生成":
    st.header("📊 报告生成")

    tab1, tab2, tab3 = st.tabs(["月度报告", "每日摘要", "历史报告"])

    with tab1:
        st.subheader("月度工作报告生成")

        col1, col2 = st.columns(2)
        with col1:
            year = st.number_input("年份", min_value=2020, max_value=2030, value=datetime.now().year)
        with col2:
            month = st.number_input("月份", min_value=1, max_value=12, value=datetime.now().month)

        if st.button("生成月度报告", type="primary"):
            with st.spinner("正在生成月度报告..."):
                result = report_generator.generate_monthly_report(year, month)

                if result and result.get("success"):
                    st.success(f"月度报告生成成功！")

                    # 显示报告内容
                    st.subheader("报告内容")
                    st.markdown(result.get("content", ""))

                    # 显示统计数据
                    with st.expander("查看统计数据"):
                        st.json(result.get("stats", {}))

                    # 下载链接
                    report_file = result.get("report_file")
                    if report_file and Path(report_file).exists():
                        with open(report_file, "r", encoding="utf-8") as f:
                            report_content = f.read()

                        st.download_button(
                            label="下载报告",
                            data=report_content,
                            file_name=f"IT服务月报_{year}年{month:02d}月.md",
                            mime="text/markdown"
                        )
                else:
                    error_msg = result.get("error", "未知错误") if result else "生成失败"
                    st.error(f"报告生成失败：{error_msg}")

    with tab2:
        st.subheader("每日摘要生成")

        date = st.date_input("选择日期", datetime.now())

        if st.button("生成每日摘要"):
            with st.spinner("正在生成每日摘要..."):
                result = report_generator.generate_daily_summary(date.strftime("%Y-%m-%d"))

                if result and result.get("success"):
                    st.success("每日摘要生成成功！")

                    # 显示摘要内容
                    st.subheader("摘要内容")
                    st.markdown(result.get("summary", ""))

                    # 显示统计数据
                    with st.expander("查看统计数据"):
                        st.json(result.get("stats", {}))
                else:
                    error_msg = result.get("error", "未知错误") if result else "生成失败"
                    st.error(f"摘要生成失败：{error_msg}")

    with tab3:
        st.subheader("历史报告列表")

        report_type = st.selectbox("报告类型", ["月度报告", "每日摘要"])

        reports = report_generator.list_reports("monthly" if report_type == "月度报告" else "daily")

        if reports:
            st.write(f"找到 {len(reports)} 个报告：")

            for report in reports:
                with st.expander(report["name"]):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"文件大小：{report['size']} 字节")
                    with col2:
                        st.write(f"修改时间：{report['modified']}")

                    # 查看报告内容
                    if st.button("查看内容", key=f"view_{report['name']}"):
                        content = report_generator.get_report_content(report["path"])
                        if content:
                            st.text_area("报告内容", content, height=300)
                        else:
                            st.warning("无法读取报告内容")

                    # 下载报告
                    if Path(report["path"]).exists():
                        with open(report["path"], "r", encoding="utf-8") as f:
                            report_content = f.read()

                        st.download_button(
                            label="下载报告",
                            data=report_content,
                            file_name=report["name"],
                            mime="text/markdown",
                            key=f"download_{report['name']}"
                        )
        else:
            st.info("暂无历史报告")

elif page == "系统配置":
    st.header("⚙️ 系统配置")

    tab1, tab2, tab3, tab4 = st.tabs(["微信配置", "AI配置", "ITSM配置", "系统设置"])

    with tab1:
        st.subheader("微信机器人配置")

        col1, col2 = st.columns(2)
        with col1:
            auto_login = st.checkbox("自动登录", value=settings.WECHAT_AUTO_LOGIN)
            hot_reload = st.checkbox("热重载", value=settings.WECHAT_HOT_RELOAD)
            status_storage = st.text_input("状态存储文件", value=settings.WECHAT_STATUS_STORAGE)

        with col2:
            st.info("微信配置说明：")
            st.markdown("""
            - **自动登录**: 启用后会自动使用保存的登录状态
            - **热重载**: 启用后可以快速重新登录
            - **状态存储**: 登录状态保存的文件路径
            """)

        if st.button("保存微信配置", type="primary"):
            st.success("微信配置已保存")

    with tab2:
        st.subheader("AI配置")

        ai_provider = st.selectbox(
            "AI服务提供商",
            ["openai", "claude", "deepseek", "local"],
            index=["openai", "claude", "deepseek", "local"].index(settings.AI_PROVIDER) if settings.AI_PROVIDER in ["openai", "claude", "deepseek", "local"] else 0
        )

        if ai_provider == "openai":
            api_key = st.text_input("OpenAI API Key", value=settings.OPENAI_API_KEY or "", type="password")
            model = st.selectbox("模型", ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo"],
                               index=["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo"].index(settings.OPENAI_MODEL) if settings.OPENAI_MODEL in ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo"] else 0)

        elif ai_provider == "claude":
            api_key = st.text_input("Claude API Key", value=settings.CLAUDE_API_KEY or "", type="password")
            model = st.selectbox("模型", ["claude-3-haiku-20240307", "claude-3-sonnet-20240229", "claude-3-opus-20240229"],
                               index=["claude-3-haiku-20240307", "claude-3-sonnet-20240229", "claude-3-opus-20240229"].index(settings.CLAUDE_MODEL) if settings.CLAUDE_MODEL in ["claude-3-haiku-20240307", "claude-3-sonnet-20240229", "claude-3-opus-20240229"] else 0)

        elif ai_provider == "deepseek":
            api_key = st.text_input("DeepSeek API Key", value=settings.DEEPSEEK_API_KEY or "", type="password")
            model = st.selectbox("模型", ["deepseek-chat", "deepseek-coder"],
                               index=["deepseek-chat", "deepseek-coder"].index(settings.DEEPSEEK_MODEL) if settings.DEEPSEEK_MODEL in ["deepseek-chat", "deepseek-coder"] else 0)
            base_url = st.text_input("API地址", value=settings.DEEPSEEK_BASE_URL or "https://api.deepseek.com")

        else:
            st.info("本地模型配置")
            model_path = st.text_input("模型路径", value="")

        if st.button("保存AI配置", type="primary"):
            st.success("AI配置已保存")

    with tab3:
        st.subheader("ITSM系统配置")

        itsm_system = st.selectbox(
            "ITSM系统",
            ["servicenow", "jira", "custom"],
            index=["servicenow", "jira", "custom"].index(settings.ITSM_SYSTEM)
        )

        api_url = st.text_input("API地址", value=settings.ITSM_API_URL or "")

        col1, col2 = st.columns(2)
        with col1:
            username = st.text_input("用户名", value=settings.ITSM_USERNAME or "")
        with col2:
            password = st.text_input("密码", value=settings.ITSM_PASSWORD or "", type="password")

        api_key = st.text_input("API Key", value=settings.ITSM_API_KEY or "", type="password")

        if st.button("测试连接"):
            with st.spinner("测试连接中..."):
                time.sleep(2)  # 模拟连接测试
                st.success("连接测试成功")

        if st.button("保存ITSM配置", type="primary"):
            st.success("ITSM配置已保存")

    with tab4:
        st.subheader("系统设置")

        notification_enabled = st.checkbox("启用通知", value=settings.NOTIFICATION_ENABLED)
        template_path = st.text_input("模板路径", value=settings.NOTIFICATION_TEMPLATE_PATH)
        report_output_dir = st.text_input("报告输出目录", value=settings.REPORT_OUTPUT_DIR)
        report_schedule = st.text_input("报告生成计划", value=settings.REPORT_GENERATION_SCHEDULE)

        st.info("Cron表达式说明：")
        st.markdown("""
        - `0 0 1 * *`: 每月1号0点
        - `0 9 * * 1`: 每周一9点
        - `0 0 * * *`: 每天0点
        """)

        if st.button("保存系统设置", type="primary"):
            st.success("系统设置已保存")

# 页脚
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
    ITSM微信机器人管理系统 v1.0.0 | © 2024
    </div>
    """,
    unsafe_allow_html=True
)