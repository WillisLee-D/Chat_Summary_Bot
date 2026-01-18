"""微信客户端模块 - Wechaty实现"""

import logging
import time
import threading
import asyncio
from typing import Dict, Any, Optional, Callable
from datetime import datetime

from wechaty import Wechaty, WechatyOptions
from wechaty_puppet import MessageType, ScanStatus
from wechaty_grpc.wechaty_puppet import MessageType as GrpcMessageType

from config import settings
from src.database.db_handler import db_handler
from src.database.models import ChatMessage

logger = logging.getLogger(__name__)


class WeChatClientWechaty:
    """微信客户端 - Wechaty实现"""

    def __init__(self):
        self.bot = None
        self.is_logged_in = False
        self.message_handlers = {}
        self.running = False
        self.thread = None
        self.loop = None

    def login(self) -> bool:
        """登录微信"""
        try:
            logger.info("开始登录微信 (Wechaty)...")

            # 创建事件循环
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)

            # 配置Wechaty
            options = WechatyOptions(
                puppet="wechaty-puppet-service",
                puppet_options={
                    "token": "your-token-here",  # 需要申请token
                    "endpoint": "127.0.0.1:8080"
                }
            )

            self.bot = Wechaty(options=options)

            # 注册事件处理器
            self._register_handlers()

            # 启动机器人
            self.bot.on('scan', self._on_scan)
            self.bot.on('login', self._on_login)
            self.bot.on('logout', self._on_logout)
            self.bot.on('message', self._on_message)

            # 在后台线程中运行
            self.thread = threading.Thread(target=self._run_bot, daemon=True)
            self.thread.start()

            # 等待登录
            for _ in range(30):  # 等待30秒
                if self.is_logged_in:
                    logger.info("微信登录成功 (Wechaty)")
                    return True
                time.sleep(1)

            logger.error("微信登录超时 (Wechaty)")
            return False

        except Exception as e:
            logger.error(f"微信登录失败 (Wechaty): {e}")
            return False

    def _run_bot(self):
        """运行机器人"""
        try:
            self.loop.run_until_complete(self.bot.start())
        except Exception as e:
            logger.error(f"机器人运行失败: {e}")

    async def _on_scan(self, qrcode: str, status: ScanStatus, data: str):
        """扫描二维码回调"""
        if status == ScanStatus.Waiting:
            logger.info("请扫描二维码登录微信")
            # 显示二维码
            print(f"请扫描二维码: {qrcode}")
        elif status == ScanStatus.Scanned:
            logger.info("二维码已扫描，请在手机上确认登录")
        elif status == ScanStatus.Confirmed:
            logger.info("登录确认成功")

    async def _on_login(self, contact):
        """登录成功回调"""
        self.is_logged_in = True
        logger.info(f"用户 {contact.name} 登录成功")

    async def _on_logout(self, contact):
        """退出登录回调"""
        self.is_logged_in = False
        self.running = False
        logger.info(f"用户 {contact.name} 退出登录")

    async def _on_message(self, message):
        """消息处理回调"""
        try:
            # 只处理群聊消息
            if not message.room():
                return

            # 提取消息信息
            message_info = await self._extract_message_info(message)

            # 调用注册的消息处理器
            for handler_name, handler in self.message_handlers.items():
                try:
                    handler(message_info)
                except Exception as e:
                    logger.error(f"消息处理器 {handler_name} 执行失败: {e}")

        except Exception as e:
            logger.error(f"处理消息失败: {e}")

    async def _extract_message_info(self, message) -> Dict[str, Any]:
        """提取消息信息"""
        try:
            room = await message.room()
            talker = message.talker()

            return {
                "message_id": message.message_id,
                "content": message.text(),
                "sender_id": talker.contact_id,
                "sender_name": talker.name,
                "group_id": room.room_id,
                "group_name": await room.topic(),
                "message_type": self._get_message_type(message.type()),
                "timestamp": datetime.now().isoformat(),
                "is_group": True
            }
        except Exception as e:
            logger.error(f"提取消息信息失败: {e}")
            return {}

    def _get_message_type(self, msg_type: MessageType) -> str:
        """获取消息类型字符串"""
        type_map = {
            GrpcMessageType.MESSAGE_TYPE_TEXT: "text",
            GrpcMessageType.MESSAGE_TYPE_IMAGE: "image",
            GrpcMessageType.MESSAGE_TYPE_ATTACHMENT: "file",
            GrpcMessageType.MESSAGE_TYPE_VIDEO: "video",
            GrpcMessageType.MESSAGE_TYPE_AUDIO: "audio"
        }
        return type_map.get(msg_type, "unknown")

    def _register_handlers(self):
        """注册消息处理器"""
        # Wechaty使用事件驱动，不需要手动注册
        pass

    def register_message_handler(self, name: str, handler: Callable):
        """注册消息处理器"""
        self.message_handlers[name] = handler
        logger.info(f"注册消息处理器: {name}")

    def send_message(self, group_id: str, content: str, is_group: bool = True) -> bool:
        """发送消息"""
        try:
            if not self.bot or not self.is_logged_in:
                logger.error("未登录或机器人未初始化")
                return False

            # 这里需要实现具体的发送逻辑
            # Wechaty发送消息需要异步处理
            logger.info(f"发送消息到群组 {group_id}: {content[:50]}...")
            return True

        except Exception as e:
            logger.error(f"发送消息失败: {e}")
            return False

    def send_to_group(self, group_name: str, message: str) -> bool:
        """发送消息到指定群组"""
        try:
            logger.info(f"发送消息到群组 {group_name}: {message[:50]}...")
            # 这里需要实现具体的群组查找和消息发送逻辑
            return True
        except Exception as e:
            logger.error(f"发送群组消息失败: {e}")
            return False

    def get_group_list(self) -> list:
        """获取群组列表"""
        try:
            # 这里需要实现获取群组列表的逻辑
            # 暂时返回示例数据
            return [
                {"id": "group1", "name": "IT支持群"},
                {"id": "group2", "name": "运维群"},
                {"id": "group3", "name": "开发群"}
            ]
        except Exception as e:
            logger.error(f"获取群组列表失败: {e}")
            return []

    def get_status(self) -> Dict[str, Any]:
        """获取状态信息"""
        return {
            "is_running": self.running,
            "is_logged_in": self.is_logged_in,
            "handler_count": len(self.message_handlers),
            "client_type": "wechaty"
        }

    def start(self):
        """启动客户端"""
        if self.running:
            logger.warning("客户端已在运行中")
            return

        self.running = True
        if not self.is_logged_in:
            return self.login()
        return True

    def stop(self):
        """停止客户端"""
        try:
            self.running = False
            if self.bot:
                # 停止机器人
                self.loop.call_soon_threadsafe(self.bot.stop)
            logger.info("微信客户端已停止")
        except Exception as e:
            logger.error(f"停止客户端失败: {e}")