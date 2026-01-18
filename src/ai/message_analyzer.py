"""消息分析器 - 使用AI分析微信消息"""

import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from config import settings
from .prompts import (
    SYSTEM_ROLE,
    INTENT_RECOGNITION_PROMPT,
    CHANGE_EXTRACTION_PROMPT,
    INCIDENT_EXTRACTION_PROMPT,
    RISK_ASSESSMENT_PROMPT,
    FOLLOW_UP_PROMPT,
    CONFIRMATION_PROMPT
)

logger = logging.getLogger(__name__)


class AIMessageAnalyzer:
    """AI消息分析器"""

    def __init__(self):
        self.ai_provider = settings.AI_PROVIDER
        self._init_ai_client()

    def _init_ai_client(self):
        """初始化AI客户端"""
        try:
            if self.ai_provider == "openai":
                from openai import OpenAI
                self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
                self.model = settings.OPENAI_MODEL
            elif self.ai_provider == "claude":
                from anthropic import Anthropic
                self.client = Anthropic(api_key=settings.CLAUDE_API_KEY)
                self.model = settings.CLAUDE_MODEL
            elif self.ai_provider == "deepseek":
                from openai import OpenAI
                self.client = OpenAI(
                    api_key=settings.DEEPSEEK_API_KEY,
                    base_url=settings.DEEPSEEK_BASE_URL
                )
                self.model = settings.DEEPSEEK_MODEL
            else:
                raise ValueError(f"不支持的AI提供商: {self.ai_provider}")

            logger.info(f"AI客户端初始化成功: {self.ai_provider}")
        except Exception as e:
            logger.error(f"AI客户端初始化失败: {e}")
            raise

    def _call_ai_api(self, prompt: str, system_prompt: str = None) -> str:
        """调用AI API"""
        try:
            if self.ai_provider in ["openai", "deepseek"]:
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})

                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.3,
                    max_tokens=1000
                )
                return response.choices[0].message.content

            elif self.ai_provider == "claude":
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})

                response = self.client.messages.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=1000,
                    temperature=0.3
                )
                return response.content[0].text

        except Exception as e:
            logger.error(f"AI API调用失败: {e}")
            raise

    def analyze_intent(self, message: str) -> Dict[str, Any]:
        """分析消息意图"""
        try:
            prompt = INTENT_RECOGNITION_PROMPT.format(message=message)
            response = self._call_ai_api(prompt, SYSTEM_ROLE)

            # 解析JSON响应
            result = json.loads(response)
            logger.info(f"意图分析结果: {result}")
            return result

        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e}, 响应: {response}")
            return {"intent": "其他", "confidence": 0.0, "reason": "解析失败"}
        except Exception as e:
            logger.error(f"意图分析失败: {e}")
            return {"intent": "其他", "confidence": 0.0, "reason": str(e)}

    def extract_change_request(self, conversation: str) -> Dict[str, Any]:
        """提取变更请求要素"""
        try:
            prompt = CHANGE_EXTRACTION_PROMPT.format(conversation=conversation)
            response = self._call_ai_api(prompt, SYSTEM_ROLE)

            result = json.loads(response)
            logger.info(f"变更请求提取结果: {result}")

            # 如果有缺失信息，生成追问提示
            if result.get("missing_info"):
                result["needs_follow_up"] = True
                result["follow_up_message"] = self._generate_follow_up(
                    "变更", result["missing_info"]
                )
            else:
                result["needs_follow_up"] = False

            return result

        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e}, 响应: {response}")
            return self._create_error_result("变更请求提取失败")
        except Exception as e:
            logger.error(f"变更请求提取失败: {e}")
            return self._create_error_result(str(e))

    def extract_incident_info(self, message: str) -> Dict[str, Any]:
        """提取故障信息"""
        try:
            prompt = INCIDENT_EXTRACTION_PROMPT.format(message=message)
            response = self._call_ai_api(prompt, SYSTEM_ROLE)

            result = json.loads(response)
            logger.info(f"故障信息提取结果: {result}")

            # 如果有缺失信息，生成追问提示
            if result.get("missing_info"):
                result["needs_follow_up"] = True
                result["follow_up_message"] = self._generate_follow_up(
                    "故障", result["missing_info"]
                )
            else:
                result["needs_follow_up"] = False

            return result

        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e}, 响应: {response}")
            return self._create_error_result("故障信息提取失败")
        except Exception as e:
            logger.error(f"故障信息提取失败: {e}")
            return self._create_error_result(str(e))

    def assess_change_risk(self, target: str, action: str, timing: str) -> Dict[str, Any]:
        """评估变更风险"""
        try:
            prompt = RISK_ASSESSMENT_PROMPT.format(
                target=target, action=action, timing=timing
            )
            response = self._call_ai_api(prompt, SYSTEM_ROLE)

            result = json.loads(response)
            logger.info(f"风险评估结果: {result}")
            return result

        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e}, 响应: {response}")
            return self._create_error_result("风险评估失败")
        except Exception as e:
            logger.error(f"风险评估失败: {e}")
            return self._create_error_result(str(e))

    def _generate_follow_up(self, request_type: str, missing_info: list) -> str:
        """生成追问消息"""
        try:
            prompt = FOLLOW_UP_PROMPT.format(
                request_type=request_type,
                missing_info=", ".join(missing_info)
            )
            response = self._call_ai_api(prompt, SYSTEM_ROLE)
            return response
        except Exception as e:
            logger.error(f"生成追问消息失败: {e}")
            return f"您好，关于您的{request_type}请求，需要补充一些信息：{', '.join(missing_info)}，请提供详细信息。"

    def generate_confirmation(self, change_info: Dict[str, Any]) -> str:
        """生成变更确认消息"""
        try:
            prompt = CONFIRMATION_PROMPT.format(
                target=change_info.get("target", "未知"),
                action=change_info.get("action", "未知"),
                timing=change_info.get("timing", "未知"),
                risk_level=change_info.get("risk_level", "未知")
            )
            response = self._call_ai_api(prompt, SYSTEM_ROLE)
            return response
        except Exception as e:
            logger.error(f"生成确认消息失败: {e}")
            return self._generate_default_confirmation(change_info)

    def _generate_default_confirmation(self, change_info: Dict[str, Any]) -> str:
        """生成默认确认消息"""
        target = change_info.get("target", "未知")
        action = change_info.get("action", "未知")
        timing = change_info.get("timing", "未知")
        risk_level = change_info.get("risk_level", "未知")

        message = f"您好，已收到您的变更请求：\n\n"
        message += f"• 变更对象：{target}\n"
        message += f"• 变更内容：{action}\n"
        message += f"• 变更时间：{timing}\n"
        message += f"• 风险等级：{risk_level}\n\n"

        if risk_level == "高":
            message += "⚠️ 这是一个高风险操作，需要额外审批。\n\n"

        message += "请确认以上信息是否正确？如确认无误，我将为您创建正式的变更申请。"
        return message

    def _create_error_result(self, error_msg: str) -> Dict[str, Any]:
        """创建错误结果"""
        return {
            "error": True,
            "error_message": error_msg,
            "needs_follow_up": True,
            "follow_up_message": f"抱歉，处理您的请求时出现错误：{error_msg}。请重新描述您的需求。"
        }

    def process_message(self, message: str, conversation_context: str = None) -> Dict[str, Any]:
        """处理消息的完整流程"""
        try:
            # 1. 分析意图
            intent_result = self.analyze_intent(message)

            result = {
                "intent": intent_result,
                "processed_at": datetime.utcnow().isoformat()
            }

            # 2. 根据意图进行具体处理
            if intent_result["intent"] == "变更请求":
                change_result = self.extract_change_request(
                    conversation_context or message
                )
                result["change_request"] = change_result

                # 如果提取成功且不需要追问，进行风险评估
                if not change_result.get("error") and not change_result.get("needs_follow_up"):
                    risk_result = self.assess_change_risk(
                        change_result.get("target"),
                        change_result.get("action"),
                        change_result.get("timing")
                    )
                    result["risk_assessment"] = risk_result

                    # 生成确认消息
                    confirmation_info = {
                        **change_result,
                        "risk_level": risk_result.get("risk_level", "未知")
                    }
                    result["confirmation_message"] = self.generate_confirmation(confirmation_info)

            elif intent_result["intent"] == "故障报告":
                incident_result = self.extract_incident_info(message)
                result["incident"] = incident_result

            elif intent_result["intent"] == "服务咨询":
                result["response"] = "您好，我是IT服务助手。请问有什么可以帮您？"

            elif intent_result["intent"] == "状态查询":
                result["response"] = "您好，请提供工单编号或变更编号，我将为您查询状态。"

            else:
                result["response"] = "您好，我主要处理故障报告和变更请求。如果您有相关问题，请详细描述。"

            logger.info(f"消息处理完成: {result}")
            return result

        except Exception as e:
            logger.error(f"消息处理失败: {e}")
            return {
                "error": True,
                "error_message": str(e),
                "response": "抱歉，处理您的消息时出现错误。请稍后重试或联系管理员。"
            }


# 创建全局分析器实例
message_analyzer = AIMessageAnalyzer()