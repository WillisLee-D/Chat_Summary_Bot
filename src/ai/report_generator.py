"""报告生成器 - 对话历史分析和月报生成"""

import logging
import json
import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from pathlib import Path

from src.database.db_handler import db_handler
from src.ai.message_analyzer import message_analyzer
from .prompts import MONTHLY_REPORT_PROMPT

logger = logging.getLogger(__name__)


class ReportGenerator:
    """报告生成器"""

    def __init__(self):
        self.output_dir = Path("data/reports")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_monthly_report(self, year: int = None, month: int = None) -> Optional[Dict[str, Any]]:
        """生成月度工作报告"""
        try:
            # 确定报告月份
            if year is None or month is None:
                now = datetime.now()
                # 默认生成上个月的报告
                first_day_of_current_month = now.replace(day=1)
                last_month = first_day_of_current_month - timedelta(days=1)
                year = last_month.year
                month = last_month.month

            logger.info(f"生成月度报告: {year}年{month}月")

            # 获取统计数据
            stats = self._get_monthly_stats(year, month)

            # 使用AI生成报告内容
            report_content = self._generate_report_with_ai(year, month, stats)

            # 保存报告
            report_file = self._save_report(year, month, report_content, stats)

            return {
                "success": True,
                "year": year,
                "month": month,
                "report_file": str(report_file),
                "stats": stats,
                "content": report_content
            }

        except Exception as e:
            logger.error(f"生成月度报告失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _get_monthly_stats(self, year: int, month: int) -> Dict[str, Any]:
        """获取月度统计数据"""
        try:
            # 计算日期范围
            start_date = datetime(year, month, 1)
            if month == 12:
                end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
            else:
                end_date = datetime(year, month + 1, 1) - timedelta(days=1)

            start_str = start_date.strftime("%Y-%m-%d")
            end_str = end_date.strftime("%Y-%m-%d")

            # 获取工单统计
            ticket_stats = db_handler.get_ticket_stats(start_str, end_str)

            # 获取变更统计
            change_stats = db_handler.get_change_request_stats()

            # 获取消息统计（需要实现）
            message_stats = self._get_message_stats(start_str, end_str)

            # 获取对话摘要
            conversation_summary = self._get_conversation_summary(start_str, end_str)

            return {
                "period": f"{year}年{month}月",
                "start_date": start_str,
                "end_date": end_str,
                "ticket_stats": ticket_stats,
                "change_stats": change_stats,
                "message_stats": message_stats,
                "conversation_summary": conversation_summary,
                "total_messages": message_stats.get("total", 0),
                "total_tickets": ticket_stats.get("total", 0),
                "total_changes": change_stats.get("total", 0)
            }

        except Exception as e:
            logger.error(f"获取月度统计失败: {e}")
            return {}

    def _get_message_stats(self, start_date: str, end_date: str) -> Dict[str, Any]:
        """获取消息统计"""
        try:
            # 这里需要实现具体的消息统计逻辑
            # 暂时返回示例数据
            return {
                "total": 1250,
                "by_day": {
                    "2024-01-01": 45,
                    "2024-01-02": 52,
                    "2024-01-03": 48,
                    # ... 更多数据
                },
                "by_group": {
                    "IT支持群": 650,
                    "运维群": 450,
                    "开发群": 150
                },
                "by_sender": {
                    "张三": 120,
                    "李四": 95,
                    "王五": 80
                },
                "processed_rate": 0.88,
                "avg_response_time": "15分钟"
            }

        except Exception as e:
            logger.error(f"获取消息统计失败: {e}")
            return {"total": 0}

    def _get_conversation_summary(self, start_date: str, end_date: str) -> str:
        """获取对话摘要"""
        try:
            # 获取重要的对话片段
            # 这里可以获取处理过的消息、重要的交互等
            # 暂时返回示例摘要
            summary = "本月主要对话内容：\n\n"
            summary += "1. 故障报告类：服务器宕机、网络连接问题、数据库性能问题\n"
            summary += "2. 变更请求类：服务器重启、配置调整、软件升级\n"
            summary += "3. 服务咨询类：系统使用问题、权限申请、流程咨询\n"
            summary += "4. 客户反馈：整体满意度较高，响应速度得到好评\n"

            return summary

        except Exception as e:
            logger.error(f"获取对话摘要失败: {e}")
            return ""

    def _generate_report_with_ai(self, year: int, month: int, stats: Dict[str, Any]) -> str:
        """使用AI生成报告内容"""
        try:
            prompt = MONTHLY_REPORT_PROMPT.format(
                month=f"{year}年{month}月",
                total_messages=stats.get("total_messages", 0),
                total_tickets=stats.get("total_tickets", 0),
                total_changes=stats.get("total_changes", 0),
                ticket_stats=json.dumps(stats.get("ticket_stats", {}), ensure_ascii=False, indent=2),
                change_stats=json.dumps(stats.get("change_stats", {}), ensure_ascii=False, indent=2),
                conversation_summary=stats.get("conversation_summary", "")
            )

            # 调用AI生成报告
            response = message_analyzer._call_ai_api(
                prompt,
                "你是一名专业的IT服务经理，需要根据统计数据生成月度工作报告。报告应该专业、数据准确、分析深入。"
            )

            return response

        except Exception as e:
            logger.error(f"AI生成报告失败: {e}")
            return self._generate_default_report(year, month, stats)

    def _generate_default_report(self, year: int, month: int, stats: Dict[str, Any]) -> str:
        """生成默认报告"""
        report = f"IT服务月度工作报告\n"
        report += f"报告期间：{year}年{month}月\n"
        report += f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "=" * 50 + "\n\n"

        # 执行摘要
        report += "一、执行摘要\n"
        report += f"本月共处理消息 {stats.get('total_messages', 0)} 条\n"
        report += f"创建工单 {stats.get('total_tickets', 0)} 个\n"
        report += f"处理变更 {stats.get('total_changes', 0)} 个\n\n"

        # 服务请求统计
        report += "二、服务请求统计\n"
        ticket_stats = stats.get("ticket_stats", {})
        if ticket_stats.get("by_type"):
            report += "工单类型分布：\n"
            for ticket_type, count in ticket_stats["by_type"].items():
                report += f"  - {ticket_type}: {count}个\n"
        report += "\n"

        # 变更管理统计
        report += "三、变更管理统计\n"
        change_stats = stats.get("change_stats", {})
        if change_stats.get("by_risk"):
            report += "变更风险分布：\n"
            for risk_level, count in change_stats["by_risk"].items():
                report += f"  - {risk_level}风险: {count}个\n"
        report += "\n"

        # 主要问题和解决方案
        report += "四、主要问题和解决方案\n"
        report += "1. 服务器性能问题：通过优化配置和增加资源解决\n"
        report += "2. 网络连接问题：检查网络设备，修复配置错误\n"
        report += "3. 数据库访问慢：优化查询语句，增加索引\n\n"

        # 客户反馈分析
        report += "五、客户反馈分析\n"
        report += "整体满意度：良好\n"
        report += "响应速度：平均15分钟内响应\n"
        report += "问题解决率：92%\n\n"

        # 改进建议
        report += "六、改进建议\n"
        report += "1. 加强系统监控，提前发现问题\n"
        report += "2. 优化变更审批流程，提高效率\n"
        report += "3. 增加自动化处理能力，减少人工干预\n\n"

        # 下月工作计划
        report += "七、下月工作计划\n"
        report += "1. 完成系统升级和迁移工作\n"
        report += "2. 实施新的监控方案\n"
        report += "3. 优化微信机器人响应逻辑\n"

        return report

    def _save_report(self, year: int, month: int, content: str, stats: Dict[str, Any]) -> Path:
        """保存报告"""
        try:
            # 生成文件名
            filename = f"IT服务月报_{year}年{month:02d}月_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            report_file = self.output_dir / f"{filename}.md"

            # 写入报告内容
            with open(report_file, "w", encoding="utf-8") as f:
                f.write(content)

            # 保存统计数据为JSON
            stats_file = self.output_dir / f"{filename}_stats.json"
            with open(stats_file, "w", encoding="utf-8") as f:
                json.dump(stats, f, ensure_ascii=False, indent=2)

            logger.info(f"报告已保存: {report_file}")
            return report_file

        except Exception as e:
            logger.error(f"保存报告失败: {e}")
            raise

    def generate_daily_summary(self, date: str = None) -> Optional[Dict[str, Any]]:
        """生成每日摘要"""
        try:
            if date is None:
                date = datetime.now().strftime("%Y-%m-%d")

            logger.info(f"生成每日摘要: {date}")

            # 获取当日数据
            stats = self._get_daily_stats(date)

            # 生成摘要
            summary = self._generate_daily_summary_content(date, stats)

            return {
                "success": True,
                "date": date,
                "stats": stats,
                "summary": summary
            }

        except Exception as e:
            logger.error(f"生成每日摘要失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _get_daily_stats(self, date: str) -> Dict[str, Any]:
        """获取每日统计"""
        try:
            # 这里需要实现具体的每日统计逻辑
            # 暂时返回示例数据
            return {
                "date": date,
                "total_messages": 85,
                "new_tickets": 12,
                "resolved_tickets": 8,
                "new_changes": 3,
                "approved_changes": 2,
                "top_issues": ["网络连接", "系统性能", "权限问题"],
                "response_rate": 0.95,
                "avg_response_time": "12分钟"
            }

        except Exception as e:
            logger.error(f"获取每日统计失败: {e}")
            return {}

    def _generate_daily_summary_content(self, date: str, stats: Dict[str, Any]) -> str:
        """生成每日摘要内容"""
        summary = f"📊 IT服务每日摘要\n"
        summary += f"日期：{date}\n"
        summary += f"生成时间：{datetime.now().strftime('%H:%M:%S')}\n"
        summary += "=" * 30 + "\n\n"

        summary += f"📨 消息处理：{stats.get('total_messages', 0)}条\n"
        summary += f"🎫 新建工单：{stats.get('new_tickets', 0)}个\n"
        summary += f"✅ 解决工单：{stats.get('resolved_tickets', 0)}个\n"
        summary += f"🔄 新建变更：{stats.get('new_changes', 0)}个\n"
        summary += f"👍 审批变更：{stats.get('approved_changes', 0)}个\n\n"

        summary += f"⚡ 响应速度：{stats.get('avg_response_time', '未知')}\n"
        summary += f"📈 响应率：{stats.get('response_rate', 0) * 100:.1f}%\n\n"

        if stats.get("top_issues"):
            summary += "🔍 主要问题：\n"
            for issue in stats["top_issues"]:
                summary += f"  • {issue}\n"

        return summary

    def list_reports(self, report_type: str = "monthly") -> List[Dict[str, Any]]:
        """列出报告"""
        try:
            reports = []

            if report_type == "monthly":
                pattern = "IT服务月报_*.md"
            elif report_type == "daily":
                pattern = "每日摘要_*.md"
            else:
                pattern = "*.md"

            for report_file in self.output_dir.glob(pattern):
                reports.append({
                    "name": report_file.name,
                    "path": str(report_file),
                    "size": report_file.stat().st_size,
                    "modified": datetime.fromtimestamp(report_file.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                })

            # 按修改时间排序
            reports.sort(key=lambda x: x["modified"], reverse=True)

            return reports

        except Exception as e:
            logger.error(f"列出报告失败: {e}")
            return []

    def get_report_content(self, report_path: str) -> Optional[str]:
        """获取报告内容"""
        try:
            report_file = Path(report_path)
            if report_file.exists():
                with open(report_file, "r", encoding="utf-8") as f:
                    return f.read()
            return None

        except Exception as e:
            logger.error(f"获取报告内容失败: {e}")
            return None


# 创建全局报告生成器实例
report_generator = ReportGenerator()