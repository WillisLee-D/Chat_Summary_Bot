"""ITSM API客户端"""

import logging
import json
import requests
from typing import Dict, Any, Optional, List
from datetime import datetime

from config import settings

logger = logging.getLogger(__name__)


class ITSMAPIClient:
    """ITSM API客户端"""

    def __init__(self):
        self.base_url = settings.ITSM_API_URL
        self.api_key = settings.ITSM_API_KEY
        self.username = settings.ITSM_USERNAME
        self.password = settings.ITSM_PASSWORD
        self.system = settings.ITSM_SYSTEM

        # 根据ITSM系统类型初始化
        if self.system == "servicenow":
            self.client = ServiceNowClient(self.base_url, self.api_key, self.username, self.password)
        elif self.system == "jira":
            self.client = JiraClient(self.base_url, self.api_key, self.username, self.password)
        elif self.system == "custom":
            self.client = CustomITSMClient(self.base_url, self.api_key, self.username, self.password)
        else:
            logger.warning(f"未配置ITSM系统，使用模拟客户端")
            self.client = MockITSMClient()

    def create_incident(self, incident_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """创建故障工单"""
        try:
            return self.client.create_incident(incident_data)
        except Exception as e:
            logger.error(f"创建故障工单失败: {e}")
            return None

    def create_change_request(self, change_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """创建变更申请"""
        try:
            return self.client.create_change_request(change_data)
        except Exception as e:
            logger.error(f"创建变更申请失败: {e}")
            return None

    def get_ticket(self, ticket_number: str) -> Optional[Dict[str, Any]]:
        """获取工单详情"""
        try:
            return self.client.get_ticket(ticket_number)
        except Exception as e:
            logger.error(f"获取工单详情失败: {e}")
            return None

    def update_ticket_status(self, ticket_number: str, status: str, notes: str = "") -> bool:
        """更新工单状态"""
        try:
            return self.client.update_ticket_status(ticket_number, status, notes)
        except Exception as e:
            logger.error(f"更新工单状态失败: {e}")
            return False

    def add_ticket_comment(self, ticket_number: str, comment: str, author: str) -> bool:
        """添加工单评论"""
        try:
            return self.client.add_ticket_comment(ticket_number, comment, author)
        except Exception as e:
            logger.error(f"添加工单评论失败: {e}")
            return False

    def search_tickets(self, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """搜索工单"""
        try:
            return self.client.search_tickets(filters)
        except Exception as e:
            logger.error(f"搜索工单失败: {e}")
            return []


class ServiceNowClient:
    """ServiceNow客户端"""

    def __init__(self, base_url: str, api_key: str = None, username: str = None, password: str = None):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.username = username
        self.password = password
        self.session = requests.Session()

        # 设置认证
        if api_key:
            self.session.headers.update({
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            })
        elif username and password:
            self.session.auth = (username, password)
            self.session.headers.update({
                "Content-Type": "application/json",
                "Accept": "application/json"
            })

    def create_incident(self, incident_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """创建故障工单"""
        try:
            # 映射数据到ServiceNow字段
            snow_data = {
                "short_description": incident_data.get("title", ""),
                "description": incident_data.get("description", ""),
                "urgency": self._map_urgency(incident_data.get("urgency", "medium")),
                "impact": self._map_impact(incident_data.get("impact", "")),
                "category": incident_data.get("category", ""),
                "subcategory": "",
                "caller_id": incident_data.get("requester", ""),
                "assignment_group": self._get_assignment_group(incident_data.get("category"))
            }

            url = f"{self.base_url}/api/now/table/incident"
            response = self.session.post(url, json=snow_data)

            if response.status_code == 201:
                result = response.json()
                logger.info(f"ServiceNow工单创建成功: {result.get('result', {}).get('number')}")
                return {
                    "success": True,
                    "ticket_number": result.get("result", {}).get("number"),
                    "sys_id": result.get("result", {}).get("sys_id"),
                    "data": result
                }
            else:
                logger.error(f"ServiceNow工单创建失败: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            logger.error(f"ServiceNow工单创建异常: {e}")
            return None

    def create_change_request(self, change_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """创建变更申请"""
        try:
            # 映射数据到ServiceNow字段
            snow_data = {
                "short_description": f"{change_data.get('target', '')} - {change_data.get('action', '')}",
                "description": change_data.get("description", ""),
                "risk": self._map_risk(change_data.get("risk_level", "medium")),
                "impact": self._map_impact(change_data.get("impact", "")),
                "urgency": self._map_urgency(change_data.get("urgency", "medium")),
                "category": "变更管理",
                "type": self._map_change_type(change_data.get("change_type", "normal")),
                "requested_by": change_data.get("requester", ""),
                "assignment_group": "变更管理组"
            }

            url = f"{self.base_url}/api/now/table/change_request"
            response = self.session.post(url, json=snow_data)

            if response.status_code == 201:
                result = response.json()
                logger.info(f"ServiceNow变更创建成功: {result.get('result', {}).get('number')}")
                return {
                    "success": True,
                    "change_number": result.get("result", {}).get("number"),
                    "sys_id": result.get("result", {}).get("sys_id"),
                    "data": result
                }
            else:
                logger.error(f"ServiceNow变更创建失败: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            logger.error(f"ServiceNow变更创建异常: {e}")
            return None

    def _map_urgency(self, urgency: str) -> str:
        """映射紧急程度"""
        urgency_map = {
            "critical": "1",
            "high": "2",
            "medium": "3",
            "low": "4"
        }
        return urgency_map.get(urgency.lower(), "3")

    def _map_impact(self, impact: str) -> str:
        """映射影响范围"""
        if "所有用户" in impact or "生产环境" in impact:
            return "1"  # 高
        elif "部分用户" in impact:
            return "2"  # 中
        else:
            return "3"  # 低

    def _map_risk(self, risk_level: str) -> str:
        """映射风险等级"""
        risk_map = {
            "high": "高风险",
            "medium": "中风险",
            "low": "低风险"
        }
        return risk_map.get(risk_level.lower(), "中风险")

    def _map_change_type(self, change_type: str) -> str:
        """映射变更类型"""
        type_map = {
            "emergency": "紧急变更",
            "standard": "标准变更",
            "normal": "普通变更"
        }
        return type_map.get(change_type.lower(), "普通变更")

    def _get_assignment_group(self, category: str) -> str:
        """获取分配组"""
        group_map = {
            "server": "服务器运维组",
            "network": "网络运维组",
            "database": "数据库组",
            "application": "应用支持组",
            "storage": "存储运维组",
            "security": "安全运维组"
        }
        return group_map.get(category, "IT支持组")

    def get_ticket(self, ticket_number: str) -> Optional[Dict[str, Any]]:
        """获取工单详情"""
        try:
            url = f"{self.base_url}/api/now/table/incident"
            params = {
                "sysparm_query": f"number={ticket_number}",
                "sysparm_limit": 1
            }
            response = self.session.get(url, params=params)

            if response.status_code == 200:
                result = response.json()
                if result.get("result"):
                    ticket = result["result"][0]
                    return {
                        "ticket_number": ticket.get("number"),
                        "status": ticket.get("state"),
                        "priority": ticket.get("priority"),
                        "title": ticket.get("short_description"),
                        "description": ticket.get("description"),
                        "requester": ticket.get("caller_id"),
                        "assignee": ticket.get("assigned_to"),
                        "created_at": ticket.get("sys_created_on"),
                        "updated_at": ticket.get("sys_updated_on")
                    }
            return None

        except Exception as e:
            logger.error(f"获取ServiceNow工单失败: {e}")
            return None

    def update_ticket_status(self, ticket_number: str, status: str, notes: str = "") -> bool:
        """更新工单状态"""
        try:
            # 先获取工单sys_id
            ticket = self.get_ticket(ticket_number)
            if not ticket:
                return False

            # 映射状态
            snow_status = self._map_status(status)

            # 更新工单
            url = f"{self.base_url}/api/now/table/incident/{ticket.get('sys_id')}"
            data = {
                "state": snow_status,
                "work_notes": notes
            }
            response = self.session.patch(url, json=data)

            return response.status_code == 200

        except Exception as e:
            logger.error(f"更新ServiceNow工单状态失败: {e}")
            return False

    def _map_status(self, status: str) -> str:
        """映射状态"""
        status_map = {
            "new": "1",  # 新建
            "in_progress": "2",  # 处理中
            "on_hold": "3",  # 挂起
            "resolved": "6",  # 已解决
            "closed": "7",  # 已关闭
            "cancelled": "8"  # 已取消
        }
        return status_map.get(status.lower(), "1")


class JiraClient:
    """Jira客户端"""

    def __init__(self, base_url: str, api_key: str = None, username: str = None, password: str = None):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.username = username
        self.password = password
        self.session = requests.Session()

        if api_key:
            self.session.headers.update({
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            })
        elif username and password:
            import base64
            auth_str = f"{username}:{password}"
            auth_bytes = base64.b64encode(auth_str.encode()).decode()
            self.session.headers.update({
                "Authorization": f"Basic {auth_bytes}",
                "Content-Type": "application/json"
            })

    def create_incident(self, incident_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """创建故障工单"""
        try:
            # Jira Issue数据
            issue_data = {
                "fields": {
                    "project": {"key": "ITSM"},
                    "summary": incident_data.get("title", ""),
                    "description": incident_data.get("description", ""),
                    "issuetype": {"name": "故障"},
                    "priority": {"name": self._map_priority(incident_data.get("priority", "medium"))},
                    "labels": [incident_data.get("category", "其他")],
                    "reporter": {"name": incident_data.get("requester", "")}
                }
            }

            url = f"{self.base_url}/rest/api/2/issue"
            response = self.session.post(url, json=issue_data)

            if response.status_code == 201:
                result = response.json()
                logger.info(f"Jira工单创建成功: {result.get('key')}")
                return {
                    "success": True,
                    "ticket_number": result.get("key"),
                    "data": result
                }
            else:
                logger.error(f"Jira工单创建失败: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            logger.error(f"Jira工单创建异常: {e}")
            return None

    def _map_priority(self, priority: str) -> str:
        """映射优先级"""
        priority_map = {
            "critical": "最高",
            "high": "高",
            "medium": "中",
            "low": "低"
        }
        return priority_map.get(priority.lower(), "中")


class CustomITSMClient:
    """自定义ITSM客户端"""

    def __init__(self, base_url: str, api_key: str = None, username: str = None, password: str = None):
        self.base_url = base_url
        self.api_key = api_key
        self.username = username
        self.password = password
        self.session = requests.Session()

        if api_key:
            self.session.headers.update({
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            })

    def create_incident(self, incident_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """创建故障工单"""
        try:
            # 自定义API调用
            url = f"{self.base_url}/incidents"
            response = self.session.post(url, json=incident_data)

            if response.status_code == 201:
                result = response.json()
                return {
                    "success": True,
                    "ticket_number": result.get("ticket_number"),
                    "data": result
                }
            else:
                logger.error(f"自定义ITSM工单创建失败: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            logger.error(f"自定义ITSM工单创建异常: {e}")
            return None


class MockITSMClient:
    """模拟ITSM客户端（用于开发和测试）"""

    def __init__(self):
        self.tickets = {}
        self.change_requests = {}
        self.ticket_counter = 1000
        self.change_counter = 100

    def create_incident(self, incident_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """创建故障工单（模拟）"""
        try:
            self.ticket_counter += 1
            ticket_number = f"INC-{self.ticket_counter}"

            ticket = {
                "ticket_number": ticket_number,
                "status": "new",
                "priority": incident_data.get("priority", "medium"),
                "title": incident_data.get("title", ""),
                "description": incident_data.get("description", ""),
                "requester": incident_data.get("requester", ""),
                "created_at": datetime.now().isoformat(),
                "sys_id": f"mock_{ticket_number}"
            }

            self.tickets[ticket_number] = ticket

            logger.info(f"模拟工单创建成功: {ticket_number}")
            return {
                "success": True,
                "ticket_number": ticket_number,
                "sys_id": ticket["sys_id"],
                "data": ticket
            }

        except Exception as e:
            logger.error(f"模拟工单创建失败: {e}")
            return None

    def create_change_request(self, change_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """创建变更申请（模拟）"""
        try:
            self.change_counter += 1
            change_number = f"CHG-{self.change_counter}"

            change = {
                "change_number": change_number,
                "status": "draft",
                "risk_level": change_data.get("risk_level", "medium"),
                "target": change_data.get("target", ""),
                "action": change_data.get("action", ""),
                "requester": change_data.get("requester", ""),
                "created_at": datetime.now().isoformat(),
                "sys_id": f"mock_{change_number}"
            }

            self.change_requests[change_number] = change

            logger.info(f"模拟变更创建成功: {change_number}")
            return {
                "success": True,
                "change_number": change_number,
                "sys_id": change["sys_id"],
                "data": change
            }

        except Exception as e:
            logger.error(f"模拟变更创建失败: {e}")
            return None

    def get_ticket(self, ticket_number: str) -> Optional[Dict[str, Any]]:
        """获取工单详情（模拟）"""
        return self.tickets.get(ticket_number)

    def update_ticket_status(self, ticket_number: str, status: str, notes: str = "") -> bool:
        """更新工单状态（模拟）"""
        if ticket_number in self.tickets:
            self.tickets[ticket_number]["status"] = status
            self.tickets[ticket_number]["updated_at"] = datetime.now().isoformat()
            logger.info(f"模拟工单状态更新: {ticket_number} -> {status}")
            return True
        return False


# 创建全局ITSM API客户端实例
itsm_client = ITSMAPIClient()