"""故障处理服务"""

import logging
import uuid
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta

from src.database.db_handler import db_handler

logger = logging.getLogger(__name__)


class IncidentService:
    """故障处理服务"""

    def __init__(self):
        self.incident_categories = {
            "server": ["服务器", "主机", "VM", "虚拟机", "server", "host"],
            "network": ["网络", "连接", "带宽", "VPN", "network", "connectivity"],
            "database": ["数据库", "DB", "SQL", "数据", "database"],
            "application": ["应用", "软件", "系统", "服务", "application", "software"],
            "storage": ["存储", "磁盘", "空间", "备份", "storage", "disk"],
            "security": ["安全", "漏洞", "攻击", "防火墙", "security"]
        }
        self._message_handler = None

    @property
    def message_handler(self):
        """延迟加载消息处理器"""
        if self._message_handler is None:
            from src.wechat.message_handler import message_handler
            self._message_handler = message_handler
        return self._message_handler

    def create_incident(self, message_info: Dict[str, Any], incident_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """创建故障工单"""
        try:
            logger.info(f"创建故障工单: {incident_data.get('system', '未知系统')}")

            # 生成工单编号
            ticket_number = self._generate_incident_number()

            # 确定故障类别
            category = self._determine_incident_category(incident_data)

            # 确定优先级
            priority = self._determine_priority(incident_data)

            # 完善故障数据
            full_incident_data = {
                "ticket_id": str(uuid.uuid4()),
                "ticket_number": ticket_number,
                "ticket_type": "incident",
                "status": "new",
                "priority": priority,
                "title": self._generate_incident_title(incident_data),
                "description": self._generate_incident_description(incident_data),
                "category": category,
                "system": incident_data.get("system", ""),
                "symptom": incident_data.get("symptom", ""),
                "impact": incident_data.get("impact", ""),
                "urgency": incident_data.get("urgency", "medium"),
                "occurrence_time": incident_data.get("occurrence_time") or datetime.utcnow(),
                "requester": message_info.get("sender_name", "未知用户"),
                "assignee": "",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }

            # 保存到数据库
            ticket = db_handler.create_ticket(full_incident_data)

            if not ticket:
                logger.error("创建故障工单失败")
                return None

            logger.info(f"故障工单创建成功: {ticket_number}")

            # 发送通知
            self._send_incident_notification(ticket, message_info)

            # 自动分配处理人（根据类别）
            assignee = self._auto_assign_incident(category)
            if assignee:
                self.update_incident_assignee(ticket_number, assignee)

            return {
                "success": True,
                "ticket_number": ticket_number,
                "ticket": ticket,
                "assignee": assignee
            }

        except Exception as e:
            logger.error(f"创建故障工单失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _generate_incident_number(self) -> str:
        """生成故障工单编号"""
        timestamp = datetime.now().strftime("%Y%m%d")
        random_part = str(uuid.uuid4())[:6].upper()
        return f"INC-{timestamp}-{random_part}"

    def _determine_incident_category(self, incident_data: Dict[str, Any]) -> str:
        """确定故障类别"""
        system = incident_data.get("system", "").lower()
        symptom = incident_data.get("symptom", "").lower()

        for category, keywords in self.incident_categories.items():
            for keyword in keywords:
                if keyword.lower() in system or keyword.lower() in symptom:
                    return category

        return "other"

    def _determine_priority(self, incident_data: Dict[str, Any]) -> str:
        """确定优先级"""
        urgency = incident_data.get("urgency", "medium").lower()
        impact = incident_data.get("impact", "").lower()

        # 根据紧急程度确定优先级
        urgency_map = {
            "critical": "critical",
            "high": "high",
            "紧急": "high",
            "medium": "medium",
            "low": "low"
        }

        priority = urgency_map.get(urgency, "medium")

        # 根据影响范围调整优先级
        critical_keywords = ["所有用户", "生产环境", "核心业务", "all users", "production", "critical"]
        for keyword in critical_keywords:
            if keyword.lower() in impact:
                if priority != "critical":
                    priority = "high"
                break

        return priority

    def _generate_incident_title(self, incident_data: Dict[str, Any]) -> str:
        """生成故障标题"""
        system = incident_data.get("system", "未知系统")
        symptom = incident_data.get("symptom", "故障")

        # 截断过长的描述
        if len(symptom) > 50:
            symptom = symptom[:47] + "..."

        return f"{system} - {symptom}"

    def _generate_incident_description(self, incident_data: Dict[str, Any]) -> str:
        """生成故障描述"""
        description = f"故障报告详情：\n\n"
        description += f"故障系统：{incident_data.get('system', '未知')}\n"
        description += f"故障现象：{incident_data.get('symptom', '未知')}\n"
        description += f"影响范围：{incident_data.get('impact', '未知')}\n"
        description += f"紧急程度：{incident_data.get('urgency', '中')}\n"

        occurrence_time = incident_data.get("occurrence_time")
        if occurrence_time:
            if isinstance(occurrence_time, str):
                description += f"发生时间：{occurrence_time}\n"
            else:
                description += f"发生时间：{occurrence_time.strftime('%Y-%m-%d %H:%M:%S')}\n"

        # 添加报告时间
        description += f"报告时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"

        return description

    def _send_incident_notification(self, ticket, message_info: Dict[str, Any]):
        """发送故障通知"""
        try:
            notification_data = {
                "ticket_number": ticket.ticket_number,
                "title": ticket.title,
                "priority": ticket.priority,
                "system": ticket.system,
                "requester": ticket.requester
            }

            # 发送到原始群组
            group_name = message_info.get("group_name", "")
            if group_name:
                self.message_handler.send_notification(group_name, "ticket_created", notification_data)

            # 发送给相关处理人员
            self._notify_assignment_group(ticket)

            logger.info(f"故障通知已发送: {ticket.ticket_number}")

        except Exception as e:
            logger.error(f"发送故障通知失败: {e}")

    def _notify_assignment_group(self, ticket):
        """通知分配组"""
        try:
            # 根据故障类别确定通知组
            assignment_groups = {
                "server": "服务器运维组",
                "network": "网络运维组",
                "database": "数据库组",
                "application": "应用支持组",
                "storage": "存储运维组",
                "security": "安全运维组"
            }

            group = assignment_groups.get(ticket.category)
            if group:
                # 这里可以添加具体的通知逻辑
                logger.info(f"需要通知 {group}: {ticket.ticket_number}")

        except Exception as e:
            logger.error(f"通知分配组失败: {e}")

    def _auto_assign_incident(self, category: str) -> Optional[str]:
        """自动分配故障"""
        try:
            # 这里可以实现自动分配逻辑
            # 例如：根据类别、值班表等自动分配
            assignment_map = {
                "server": "server_team",
                "network": "network_team",
                "database": "dba_team",
                "application": "app_support",
                "storage": "storage_team",
                "security": "security_team"
            }

            return assignment_map.get(category)

        except Exception as e:
            logger.error(f"自动分配故障失败: {e}")
            return None

    def update_incident_status(self, ticket_number: str, status: str, notes: str = "") -> bool:
        """更新故障状态"""
        try:
            logger.info(f"更新故障状态: {ticket_number} -> {status}")

            # 更新数据库
            success = db_handler.update_ticket_status(ticket_number, status)

            if success:
                # 发送状态更新通知
                self._send_status_update_notification(ticket_number, status, notes)
                logger.info(f"故障状态更新成功: {ticket_number}")
            else:
                logger.error(f"故障状态更新失败: {ticket_number}")

            return success

        except Exception as e:
            logger.error(f"更新故障状态失败: {e}")
            return False

    def update_incident_assignee(self, ticket_number: str, assignee: str) -> bool:
        """更新故障分配人"""
        try:
            logger.info(f"更新故障分配人: {ticket_number} -> {assignee}")

            # 这里需要实现更新数据库的逻辑
            # 暂时记录日志
            logger.info(f"分配故障 {ticket_number} 给 {assignee}")

            # 发送分配通知
            self._send_assignment_notification(ticket_number, assignee)

            return True

        except Exception as e:
            logger.error(f"更新故障分配人失败: {e}")
            return False

    def _send_status_update_notification(self, ticket_number: str, status: str, notes: str):
        """发送状态更新通知"""
        try:
            # 获取工单信息
            ticket_info = self.get_incident(ticket_number)
            if not ticket_info:
                return

            # 发送通知
            notification_data = {
                "ticket_number": ticket_number,
                "old_status": ticket_info.get("status", "未知"),
                "new_status": status,
                "assignee": ticket_info.get("assignee", "未分配"),
                "notes": notes
            }

            # 这里可以添加具体的通知逻辑
            logger.info(f"发送状态更新通知: {notification_data}")

        except Exception as e:
            logger.error(f"发送状态更新通知失败: {e}")

    def _send_assignment_notification(self, ticket_number: str, assignee: str):
        """发送分配通知"""
        try:
            # 这里可以添加具体的通知逻辑
            logger.info(f"发送分配通知: {ticket_number} -> {assignee}")
        except Exception as e:
            logger.error(f"发送分配通知失败: {e}")

    def get_incident(self, ticket_number: str) -> Optional[Dict[str, Any]]:
        """获取故障详情"""
        try:
            # 这里需要实现数据库查询逻辑
            # 暂时返回示例数据
            return {
                "ticket_number": ticket_number,
                "status": "in_progress",
                "priority": "high",
                "title": "生产服务器 - 数据库连接失败",
                "system": "生产数据库服务器",
                "symptom": "应用无法连接数据库",
                "impact": "所有用户无法使用系统",
                "category": "database",
                "requester": "张三",
                "assignee": "dba_team",
                "created_at": "2024-01-15 10:30",
                "updated_at": "2024-01-15 11:15"
            }

        except Exception as e:
            logger.error(f"获取故障详情失败: {e}")
            return None

    def list_incidents(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """列出故障工单"""
        try:
            # 这里需要实现数据库查询逻辑
            # 暂时返回示例数据
            incidents = [
                {
                    "ticket_number": "INC-20240115-ABC123",
                    "status": "in_progress",
                    "priority": "high",
                    "title": "生产服务器 - 数据库连接失败",
                    "system": "生产数据库服务器",
                    "category": "database",
                    "requester": "张三",
                    "assignee": "dba_team",
                    "created_at": "2024-01-15 10:30"
                },
                {
                    "ticket_number": "INC-20240114-DEF456",
                    "status": "resolved",
                    "priority": "medium",
                    "title": "办公网络 - VPN连接问题",
                    "system": "VPN网关",
                    "category": "network",
                    "requester": "李四",
                    "assignee": "network_team",
                    "created_at": "2024-01-14 14:20"
                },
                {
                    "ticket_number": "INC-20240113-GHI789",
                    "status": "new",
                    "priority": "low",
                    "title": "文件服务器 - 存储空间不足",
                    "system": "文件服务器",
                    "category": "storage",
                    "requester": "王五",
                    "assignee": "",
                    "created_at": "2024-01-13 09:15"
                }
            ]

            # 应用过滤器
            if filters:
                filtered_incidents = []
                for incident in incidents:
                    match = True
                    for key, value in filters.items():
                        if key in incident and incident[key] != value:
                            match = False
                            break
                    if match:
                        filtered_incidents.append(incident)
                return filtered_incidents

            return incidents

        except Exception as e:
            logger.error(f"列出故障工单失败: {e}")
            return []

    def add_incident_comment(self, ticket_number: str, comment: str, author: str) -> bool:
        """添加故障评论"""
        try:
            logger.info(f"添加故障评论: {ticket_number} by {author}")

            # 这里需要实现添加评论的逻辑
            # 暂时记录日志
            logger.info(f"评论内容: {comment}")

            return True

        except Exception as e:
            logger.error(f"添加故障评论失败: {e}")
            return False

    def resolve_incident(self, ticket_number: str, resolution: str, resolver: str) -> bool:
        """解决故障"""
        try:
            logger.info(f"解决故障: {ticket_number} by {resolver}")

            # 更新状态为已解决
            success = self.update_incident_status(ticket_number, "resolved", resolution)

            if success:
                # 发送解决通知
                self._send_resolution_notification(ticket_number, resolution, resolver)
                logger.info(f"故障解决成功: {ticket_number}")
            else:
                logger.error(f"故障解决失败: {ticket_number}")

            return success

        except Exception as e:
            logger.error(f"解决故障失败: {e}")
            return False

    def _send_resolution_notification(self, ticket_number: str, resolution: str, resolver: str):
        """发送解决通知"""
        try:
            # 获取工单信息
            ticket_info = self.get_incident(ticket_number)
            if not ticket_info:
                return

            # 发送通知
            notification_data = {
                "ticket_number": ticket_number,
                "system": ticket_info.get("system", "未知系统"),
                "resolution": resolution,
                "resolver": resolver
            }

            # 这里可以添加具体的通知逻辑
            logger.info(f"发送解决通知: {notification_data}")

        except Exception as e:
            logger.error(f"发送解决通知失败: {e}")

    def get_incident_stats(self, start_date: str = None, end_date: str = None) -> Dict[str, Any]:
        """获取故障统计"""
        try:
            # 这里需要实现统计逻辑
            # 暂时返回示例数据
            return {
                "total_incidents": 156,
                "incidents_today": 8,
                "avg_resolution_time": "2.5小时",
                "resolution_rate": 0.92,
                "by_category": {
                    "server": 45,
                    "network": 32,
                    "database": 28,
                    "application": 25,
                    "storage": 18,
                    "security": 8
                },
                "by_priority": {
                    "critical": 12,
                    "high": 45,
                    "medium": 68,
                    "low": 31
                }
            }

        except Exception as e:
            logger.error(f"获取故障统计失败: {e}")
            return {}


# 创建全局故障处理服务实例
incident_service = IncidentService()