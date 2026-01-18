"""变更申请处理服务"""

import logging
import uuid
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

from src.database.db_handler import db_handler
from src.ai.message_analyzer import message_analyzer
from src.wechat.message_handler import message_handler

logger = logging.getLogger(__name__)


class ChangeRequestService:
    """变更申请处理服务"""

    def __init__(self):
        self.message_analyzer = message_analyzer

    def create_change_request(self, message_info: Dict[str, Any], change_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """创建变更申请"""
        try:
            logger.info(f"创建变更申请: {change_data.get('target', '未知')}")

            # 生成变更编号
            change_number = self._generate_change_number()

            # 完善变更数据
            full_change_data = {
                "change_number": change_number,
                "change_type": self._determine_change_type(change_data),
                "status": "draft",
                "risk_level": change_data.get("risk_level", "medium"),
                "target": change_data.get("target", ""),
                "action": change_data.get("action", ""),
                "timing": change_data.get("timing", "立即"),
                "reason": change_data.get("reason", ""),
                "impact": change_data.get("impact", ""),
                "rollback_plan": change_data.get("rollback_plan", ""),
                "requester": message_info.get("sender_name", "未知用户"),
                "approver": "",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }

            # 设置计划时间
            scheduled_time = self._parse_scheduled_time(change_data.get("timing"))
            if scheduled_time:
                full_change_data["scheduled_start"] = scheduled_time
                full_change_data["scheduled_end"] = scheduled_time + timedelta(hours=2)  # 默认2小时

            # 保存到数据库
            change_request = db_handler.create_change_request(full_change_data)

            if not change_request:
                logger.error("创建变更申请失败")
                return None

            logger.info(f"变更申请创建成功: {change_number}")

            # 创建关联的工单
            ticket_data = self._create_change_ticket_data(change_request, message_info)
            ticket = db_handler.create_ticket(ticket_data)

            if ticket:
                logger.info(f"变更工单创建成功: {ticket.ticket_number}")

            # 发送通知
            self._send_change_notification(change_request, message_info)

            return {
                "success": True,
                "change_number": change_number,
                "change_request": change_request,
                "ticket": ticket
            }

        except Exception as e:
            logger.error(f"创建变更申请失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _generate_change_number(self) -> str:
        """生成变更编号"""
        timestamp = datetime.now().strftime("%Y%m%d")
        random_part = str(uuid.uuid4())[:8].upper()
        return f"CHG-{timestamp}-{random_part}"

    def _determine_change_type(self, change_data: Dict[str, Any]) -> str:
        """确定变更类型"""
        action = change_data.get("action", "").lower()
        risk_level = change_data.get("risk_level", "medium").lower()

        # 高风险操作通常是紧急变更
        if risk_level == "high":
            return "emergency"

        # 根据操作内容判断
        emergency_keywords = ["紧急", "立即", "马上", "立刻", "urgent", "immediate"]
        for keyword in emergency_keywords:
            if keyword in action:
                return "emergency"

        standard_keywords = ["重启", "配置", "调整", "restart", "configure"]
        for keyword in standard_keywords:
            if keyword in action:
                return "standard"

        return "normal"

    def _parse_scheduled_time(self, timing: str) -> Optional[datetime]:
        """解析计划时间"""
        try:
            if not timing or timing in ["立即", "马上", "现在", "立即执行", "immediately", "now"]:
                return datetime.utcnow() + timedelta(minutes=30)  # 30分钟后

            # 尝试解析日期时间字符串
            # 这里可以添加更复杂的时间解析逻辑
            # 暂时返回None，表示需要人工指定
            return None

        except Exception as e:
            logger.error(f"解析计划时间失败: {e}")
            return None

    def _create_change_ticket_data(self, change_request, message_info: Dict[str, Any]) -> Dict[str, Any]:
        """创建变更工单数据"""
        ticket_number = f"CHG-{change_request.change_number.split('-')[-1]}"

        return {
            "ticket_id": str(uuid.uuid4()),
            "ticket_number": ticket_number,
            "ticket_type": "change",
            "status": "new",
            "priority": self._determine_priority(change_request.risk_level),
            "title": f"变更申请: {change_request.target} - {change_request.action}",
            "description": self._generate_ticket_description(change_request),
            "requester": message_info.get("sender_name", "未知用户"),
            "assignee": "",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "change_request_id": change_request.id,
            "chat_message_id": None  # 可以关联到原始消息
        }

    def _determine_priority(self, risk_level: str) -> str:
        """根据风险等级确定优先级"""
        risk_map = {
            "high": "high",
            "medium": "medium",
            "low": "low"
        }
        return risk_map.get(risk_level.lower(), "medium")

    def _generate_ticket_description(self, change_request) -> str:
        """生成工单描述"""
        description = f"变更申请详情：\n\n"
        description += f"变更编号：{change_request.change_number}\n"
        description += f"变更对象：{change_request.target}\n"
        description += f"变更内容：{change_request.action}\n"
        description += f"变更时间：{change_request.timing}\n"
        description += f"风险等级：{change_request.risk_level}\n"
        description += f"变更原因：{change_request.reason}\n"

        if change_request.impact:
            description += f"影响分析：{change_request.impact}\n"

        if change_request.rollback_plan:
            description += f"回滚计划：{change_request.rollback_plan}\n"

        return description

    def _send_change_notification(self, change_request, message_info: Dict[str, Any]):
        """发送变更通知"""
        try:
            notification_data = {
                "change_number": change_request.change_number,
                "title": f"{change_request.target} - {change_request.action}",
                "risk_level": change_request.risk_level,
                "requester": change_request.requester,
                "timing": change_request.timing
            }

            # 发送到原始群组
            group_name = message_info.get("group_name", "")
            if group_name:
                message_handler.send_notification(group_name, "ticket_created", {
                    "ticket_number": change_request.change_number,
                    "title": notification_data["title"],
                    "status": "新建"
                })

            logger.info(f"变更通知已发送: {change_request.change_number}")

        except Exception as e:
            logger.error(f"发送变更通知失败: {e}")

    def update_change_status(self, change_number: str, status: str, notes: str = "") -> bool:
        """更新变更状态"""
        try:
            # 这里需要实现更新数据库的逻辑
            # 暂时记录日志
            logger.info(f"更新变更状态: {change_number} -> {status}")
            logger.info(f"备注: {notes}")

            # 发送状态更新通知
            self._send_status_update_notification(change_number, status, notes)

            return True

        except Exception as e:
            logger.error(f"更新变更状态失败: {e}")
            return False

    def _send_status_update_notification(self, change_number: str, status: str, notes: str):
        """发送状态更新通知"""
        try:
            # 这里需要实现通知逻辑
            logger.info(f"发送状态更新通知: {change_number} - {status}")
        except Exception as e:
            logger.error(f"发送状态更新通知失败: {e}")

    def get_change_request(self, change_number: str) -> Optional[Dict[str, Any]]:
        """获取变更申请详情"""
        try:
            # 这里需要实现数据库查询逻辑
            # 暂时返回示例数据
            return {
                "change_number": change_number,
                "status": "approved",
                "risk_level": "medium",
                "target": "生产服务器",
                "action": "重启应用服务",
                "timing": "2024-01-16 22:00",
                "requester": "张三",
                "approver": "李四",
                "created_at": "2024-01-15 10:30",
                "scheduled_start": "2024-01-16 22:00",
                "scheduled_end": "2024-01-16 23:00"
            }

        except Exception as e:
            logger.error(f"获取变更申请失败: {e}")
            return None

    def list_change_requests(self, filters: Dict[str, Any] = None) -> list:
        """列出变更申请"""
        try:
            # 这里需要实现数据库查询逻辑
            # 暂时返回示例数据
            changes = [
                {
                    "change_number": "CHG-20240115-ABC123",
                    "status": "approved",
                    "risk_level": "medium",
                    "target": "生产服务器",
                    "action": "重启应用服务",
                    "requester": "张三",
                    "created_at": "2024-01-15 10:30"
                },
                {
                    "change_number": "CHG-20240114-DEF456",
                    "status": "pending",
                    "risk_level": "high",
                    "target": "数据库服务器",
                    "action": "数据库迁移",
                    "requester": "李四",
                    "created_at": "2024-01-14 14:20"
                }
            ]

            # 应用过滤器
            if filters:
                filtered_changes = []
                for change in changes:
                    match = True
                    for key, value in filters.items():
                        if key in change and change[key] != value:
                            match = False
                            break
                    if match:
                        filtered_changes.append(change)
                return filtered_changes

            return changes

        except Exception as e:
            logger.error(f"列出变更申请失败: {e}")
            return []

    def approve_change_request(self, change_number: str, approver: str, comments: str = "") -> bool:
        """审批变更申请"""
        try:
            logger.info(f"审批变更申请: {change_number} by {approver}")

            # 这里需要实现审批逻辑
            # 暂时记录日志
            logger.info(f"审批意见: {comments}")

            # 发送审批通知
            self._send_approval_notification(change_number, approver, comments)

            return True

        except Exception as e:
            logger.error(f"审批变更申请失败: {e}")
            return False

    def _send_approval_notification(self, change_number: str, approver: str, comments: str):
        """发送审批通知"""
        try:
            # 这里需要实现通知逻辑
            logger.info(f"发送审批通知: {change_number} - {approver}")
        except Exception as e:
            logger.error(f"发送审批通知失败: {e}")

    def execute_change_request(self, change_number: str, executor: str, execution_notes: str = "") -> Dict[str, Any]:
        """执行变更申请"""
        try:
            logger.info(f"执行变更申请: {change_number} by {executor}")

            # 这里需要实现执行逻辑
            # 暂时返回示例结果
            result = {
                "success": True,
                "change_number": change_number,
                "executor": executor,
                "execution_time": datetime.utcnow().isoformat(),
                "status": "completed",
                "notes": execution_notes
            }

            # 发送执行完成通知
            self._send_execution_notification(change_number, executor, result)

            return result

        except Exception as e:
            logger.error(f"执行变更申请失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _send_execution_notification(self, change_number: str, executor: str, result: Dict[str, Any]):
        """发送执行完成通知"""
        try:
            # 这里需要实现通知逻辑
            logger.info(f"发送执行完成通知: {change_number} - {executor}")
        except Exception as e:
            logger.error(f"发送执行完成通知失败: {e}")


# 创建全局变更申请服务实例
change_request_service = ChangeRequestService()