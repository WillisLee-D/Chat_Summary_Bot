"""微信消息处理器"""

import logging
import json
from typing import Dict, Any, Optional
from datetime import datetime

from src.database.db_handler import db_handler
from src.ai.message_analyzer import message_analyzer
from src.wechat.client import wechat_client
from src.itsm.incident_service import incident_service
from src.itsm.api_client import itsm_client

logger = logging.getLogger(__name__)


class WeChatMessageHandler:
    """微信消息处理器"""

    def __init__(self):
        self.message_analyzer = message_analyzer
        self.wechat_client = wechat_client
        self.incident_service = incident_service
        self.itsm_client = itsm_client
        self._change_request_service = None
        self._register_handlers()

    @property
    def change_request_service(self):
        """延迟加载变更申请服务"""
        if self._change_request_service is None:
            from src.itsm.change_request import change_request_service
            self._change_request_service = change_request_service
        return self._change_request_service

    def _register_handlers(self):
        """注册消息处理器"""
        self.wechat_client.register_message_handler("main_handler", self.handle_message)

    def handle_message(self, message_info: Dict[str, Any]):
        """处理微信消息"""
        try:
            logger.info(f"处理消息: {message_info['sender_name']} - {message_info['content'][:50]}...")

            # 获取对话上下文
            context = self._get_conversation_context(message_info)

            # 使用AI分析消息
            analysis_result = self.message_analyzer.process_message(
                message_info["content"],
                context
            )

            # 更新消息处理结果到数据库
            self._update_message_analysis(message_info["message_id"], analysis_result)

            # 根据分析结果处理消息
            response = self._process_analysis_result(analysis_result, message_info)

            # 发送回复
            if response:
                self._send_response(response, message_info)

            logger.info(f"消息处理完成: {message_info['message_id']}")

        except Exception as e:
            logger.error(f"处理消息失败: {e}")
            self._send_error_response(message_info, str(e))

    def _get_conversation_context(self, message_info: Dict[str, Any]) -> str:
        """获取对话上下文"""
        try:
            # 获取最近5条消息作为上下文
            recent_messages = db_handler.get_recent_messages(
                message_info["group_id"],
                limit=5
            )

            # 构建上下文字符串
            context_lines = []
            for msg in reversed(recent_messages):  # 从旧到新
                if msg.message_id == message_info["message_id"]:
                    continue  # 跳过当前消息
                context_lines.append(f"{msg.sender_name}: {msg.content}")

            return "\n".join(context_lines)

        except Exception as e:
            logger.error(f"获取对话上下文失败: {e}")
            return ""

    def _update_message_analysis(self, message_id: str, analysis_result: Dict[str, Any]):
        """更新消息分析结果到数据库"""
        try:
            # 这里需要实现更新数据库的逻辑
            # 暂时记录日志
            logger.info(f"消息分析结果: {json.dumps(analysis_result, ensure_ascii=False, indent=2)}")
        except Exception as e:
            logger.error(f"更新消息分析结果失败: {e}")

    def _process_analysis_result(self, analysis_result: Dict[str, Any], message_info: Dict[str, Any]) -> Optional[str]:
        """处理分析结果并生成响应"""
        try:
            if analysis_result.get("error"):
                return analysis_result.get("response", "抱歉，处理您的消息时出现错误。")

            intent = analysis_result["intent"]["intent"]

            if intent == "变更请求":
                return self._handle_change_request(analysis_result, message_info)
            elif intent == "故障报告":
                return self._handle_incident_report(analysis_result, message_info)
            elif intent == "服务咨询":
                return analysis_result.get("response", "您好，请问有什么可以帮您？")
            elif intent == "状态查询":
                return analysis_result.get("response", "请提供工单编号或变更编号，我将为您查询状态。")
            else:
                return analysis_result.get("response", "您好，我主要处理故障报告和变更请求。如果您有相关问题，请详细描述。")

        except Exception as e:
            logger.error(f"处理分析结果失败: {e}")
            return f"抱歉，处理您的请求时出现错误：{str(e)}"

    def _handle_change_request(self, analysis_result: Dict[str, Any], message_info: Dict[str, Any]) -> str:
        """处理变更请求"""
        try:
            change_request = analysis_result.get("change_request", {})

            if change_request.get("error"):
                return change_request.get("follow_up_message", "抱歉，无法处理您的变更请求。")

            if change_request.get("needs_follow_up"):
                # 需要追问缺失信息
                return change_request.get("follow_up_message", "请提供更详细的信息。")

            # 检查用户是否确认变更
            if not self._is_change_confirmed(message_info):
                # 生成确认消息
                confirmation_message = analysis_result.get("confirmation_message")
                if confirmation_message:
                    return confirmation_message

                # 默认确认消息
                target = change_request.get("target", "未知")
                action = change_request.get("action", "未知")
                timing = change_request.get("timing", "未知")
                risk_level = change_request.get("risk_level", "中")

                return f"已收到您的变更请求：\n\n变更对象：{target}\n变更内容：{action}\n变更时间：{timing}\n风险等级：{risk_level}\n\n请回复'确认'以创建正式变更申请。"

            # 用户已确认，创建变更申请
            result = self.change_request_service.create_change_request(message_info, change_request)

            if result and result.get("success"):
                change_number = result.get("change_number", "未知")
                return f"✅ 变更申请已创建成功！\n\n变更编号：{change_number}\n\n您可以在ITSM系统中跟踪处理进度。"
            else:
                error_msg = result.get("error", "未知错误") if result else "创建失败"
                return f"❌ 创建变更申请失败：{error_msg}\n\n请稍后重试或联系管理员。"

        except Exception as e:
            logger.error(f"处理变更请求失败: {e}")
            return "抱歉，处理变更请求时出现错误。"

    def _is_change_confirmed(self, message_info: Dict[str, Any]) -> bool:
        """检查变更是否已确认"""
        # 这里可以检查对话历史，判断用户是否已经确认
        # 暂时简单处理：如果消息包含"确认"关键词，则认为已确认
        content = message_info.get("content", "").lower()
        confirm_keywords = ["确认", "同意", "是的", "可以", "ok", "yes", "confirm"]
        return any(keyword in content for keyword in confirm_keywords)

    def _handle_incident_report(self, analysis_result: Dict[str, Any], message_info: Dict[str, Any]) -> str:
        """处理故障报告"""
        try:
            incident = analysis_result.get("incident", {})

            if incident.get("error"):
                return incident.get("follow_up_message", "抱歉，无法处理您的故障报告。")

            if incident.get("needs_follow_up"):
                # 需要追问缺失信息
                return incident.get("follow_up_message", "请提供更详细的故障信息。")

            # 创建故障工单
            result = self.incident_service.create_incident(message_info, incident)

            if result and result.get("success"):
                ticket_number = result.get("ticket_number", "未知")
                assignee = result.get("assignee", "待分配")

                response = f"✅ 故障工单已创建成功！\n\n"
                response += f"工单编号：{ticket_number}\n"
                response += f"处理人：{assignee}\n\n"
                response += "技术支持团队将尽快处理，请保持通讯畅通。"

                # 同时创建ITSM系统工单
                itsm_result = self.itsm_client.create_incident({
                    "title": incident.get("system", "未知系统") + " - " + incident.get("symptom", "故障"),
                    "description": self._generate_incident_description(incident),
                    "urgency": incident.get("urgency", "medium"),
                    "impact": incident.get("impact", ""),
                    "category": self.incident_service._determine_incident_category(incident),
                    "requester": message_info.get("sender_name", "未知用户")
                })

                if itsm_result:
                    response += f"\n\nITSM系统工单已同步创建。"

                return response
            else:
                error_msg = result.get("error", "未知错误") if result else "创建失败"
                return f"❌ 创建故障工单失败：{error_msg}\n\n请稍后重试或联系管理员。"

        except Exception as e:
            logger.error(f"处理故障报告失败: {e}")
            return "抱歉，处理故障报告时出现错误。"

    def _generate_incident_description(self, incident_data: Dict[str, Any]) -> str:
        """生成故障描述"""
        description = f"故障报告详情：\n\n"
        description += f"故障系统：{incident_data.get('system', '未知')}\n"
        description += f"故障现象：{incident_data.get('symptom', '未知')}\n"
        description += f"影响范围：{incident_data.get('impact', '未知')}\n"
        description += f"紧急程度：{incident_data.get('urgency', '中')}\n"

        occurrence_time = incident_data.get("occurrence_time")
        if occurrence_time:
            description += f"发生时间：{occurrence_time}\n"

        description += f"报告时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        return description

    def _send_response(self, response: str, message_info: Dict[str, Any]):
        """发送回复"""
        try:
            # 添加@发送者
            sender_name = message_info["sender_name"]
            full_response = f"@{sender_name} {response}"

            # 发送回复
            success = self.wechat_client.send_message(
                message_info["group_id"],
                full_response,
                is_group=True
            )

            if success:
                logger.info(f"回复发送成功: {message_info['group_name']}")
            else:
                logger.error(f"回复发送失败: {message_info['group_name']}")

        except Exception as e:
            logger.error(f"发送回复失败: {e}")

    def _send_error_response(self, message_info: Dict[str, Any], error_msg: str):
        """发送错误响应"""
        try:
            error_response = f"@{message_info['sender_name']} 抱歉，处理您的消息时出现错误：{error_msg}。请稍后重试或联系管理员。"

            self.wechat_client.send_message(
                message_info["group_id"],
                error_response,
                is_group=True
            )

            logger.error(f"发送错误响应: {error_msg}")

        except Exception as e:
            logger.error(f"发送错误响应失败: {e}")

    def send_notification(self, group_name: str, notification_type: str, data: Dict[str, Any]) -> bool:
        """发送通知"""
        try:
            # 根据通知类型生成消息
            message = self._generate_notification_message(notification_type, data)

            if not message:
                logger.error(f"无法生成通知消息: {notification_type}")
                return False

            # 发送到指定群组
            return self.wechat_client.send_to_group(group_name, message)

        except Exception as e:
            logger.error(f"发送通知失败: {e}")
            return False

    def _generate_notification_message(self, notification_type: str, data: Dict[str, Any]) -> Optional[str]:
        """生成通知消息"""
        try:
            if notification_type == "ticket_created":
                ticket_number = data.get("ticket_number", "未知")
                title = data.get("title", "未知")
                status = data.get("status", "新建")

                return f"📋 工单创建通知\n\n工单编号：{ticket_number}\n标题：{title}\n状态：{status}\n\n请及时处理。"

            elif notification_type == "ticket_updated":
                ticket_number = data.get("ticket_number", "未知")
                old_status = data.get("old_status", "未知")
                new_status = data.get("new_status", "未知")
                assignee = data.get("assignee", "未分配")

                return f"🔄 工单状态更新\n\n工单编号：{ticket_number}\n原状态：{old_status}\n新状态：{new_status}\n处理人：{assignee}"

            elif notification_type == "change_approved":
                change_number = data.get("change_number", "未知")
                title = data.get("title", "未知")
                scheduled_time = data.get("scheduled_time", "未安排")

                return f"✅ 变更审批通过\n\n变更编号：{change_number}\n标题：{title}\n计划时间：{scheduled_time}\n\n请按计划执行。"

            elif notification_type == "fault_resolved":
                ticket_number = data.get("ticket_number", "未知")
                system = data.get("system", "未知系统")
                resolution = data.get("resolution", "已解决")

                return f"🎉 故障已解决\n\n工单编号：{ticket_number}\n故障系统：{system}\n解决方案：{resolution}\n\n感谢您的耐心等待。"

            else:
                logger.warning(f"未知的通知类型: {notification_type}")
                return None

        except Exception as e:
            logger.error(f"生成通知消息失败: {e}")
            return None

    def broadcast_message(self, message: str, target_groups: list = None) -> Dict[str, bool]:
        """广播消息到多个群组"""
        try:
            results = {}

            if target_groups is None:
                # 获取所有群组
                groups = self.wechat_client.get_group_list()
                target_groups = [group["name"] for group in groups]

            for group_name in target_groups:
                success = self.wechat_client.send_to_group(group_name, message)
                results[group_name] = success

                if success:
                    logger.info(f"广播消息成功: {group_name}")
                else:
                    logger.error(f"广播消息失败: {group_name}")

            return results

        except Exception as e:
            logger.error(f"广播消息失败: {e}")
            return {}

    def get_message_stats(self, start_date: str = None, end_date: str = None) -> Dict[str, Any]:
        """获取消息统计"""
        try:
            # 这里需要实现具体的统计逻辑
            # 暂时返回示例数据
            return {
                "total_messages": 150,
                "messages_today": 25,
                "messages_processed": 120,
                "success_rate": 0.85,
                "by_intent": {
                    "变更请求": 45,
                    "故障报告": 65,
                    "服务咨询": 25,
                    "其他": 15
                }
            }

        except Exception as e:
            logger.error(f"获取消息统计失败: {e}")
            return {}


# 创建全局消息处理器实例
message_handler = WeChatMessageHandler()