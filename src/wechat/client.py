"""微信客户端模块"""

import logging
import time
import threading
from typing import Dict, Any, Optional, Callable
from datetime import datetime

from config import settings

logger = logging.getLogger(__name__)

# 根据配置选择客户端类型
if settings.WECHAT_CLIENT_TYPE == "wechaty":
    try:
        from src.wechat.client_wechaty import WeChatClientWechaty
        WeChatClient = WeChatClientWechaty
        logger.info("使用Wechaty微信客户端")
    except ImportError as e:
        logger.warning(f"无法导入Wechaty客户端: {e}, 回退到itchat")
        settings.WECHAT_CLIENT_TYPE = "itchat"

if settings.WECHAT_CLIENT_TYPE == "itchat":
    import itchat
    from itchat.content import TEXT, PICTURE, ATTACHMENT, VIDEO, RECORDING
    from src.database.db_handler import db_handler
    from src.database.models import ChatMessage

    class WeChatClient:
        """微信客户端 - itchat实现"""

        def __init__(self):
            self.client = None
            self.is_logged_in = False
            self.message_handlers = {}
            self.running = False
            self.thread = None

        def login(self) -> bool:
            """登录微信"""
            try:
                print("\n" + "=" * 60)
                print("🤖 微信登录流程开始")
                print("=" * 60)
                logger.info("开始登录微信...")

                # 检查是否已经登录
                try:
                    print("🔍 检查现有登录状态...")
                    if itchat.check_login():
                        print("✅ 检测到已登录状态，跳过登录流程")
                        logger.info("检测到已登录状态，跳过登录流程")
                        self.client = itchat
                        self.is_logged_in = True
                        self._register_handlers()
                        return True
                    else:
                        print("ℹ️  未检测到有效登录状态")
                except Exception as e:
                    logger.debug(f"检查登录状态失败: {e}")
                    print(f"⚠️  检查登录状态时出错: {e}")

                # 尝试多种登录方式
                login_success = False

                # 方式1：尝试使用热重载（如果已有登录状态）
                if settings.WECHAT_HOT_RELOAD:
                    try:
                        print("\n🔄 尝试热重载登录...")
                        logger.info("尝试热重载登录...")
                        print("💡 热重载会尝试使用之前的登录状态")

                        itchat.auto_login(
                            hotReload=True,
                            statusStorageDir=settings.WECHAT_STATUS_STORAGE,
                            enableCmdQR=2,
                            loginCallback=self._login_callback,
                            exitCallback=self._exit_callback
                        )
                        login_success = True
                        print("✅ 热重载登录成功")
                        logger.info("热重载登录成功")
                    except Exception as e:
                        logger.warning(f"热重载登录失败: {e}")
                        print(f"⚠️  热重载登录失败: {e}")
                        print("🔄 将尝试普通扫码登录...")

                # 方式2：如果热重载失败，尝试普通登录
                if not login_success:
                    try:
                        print("\n📱 尝试普通扫码登录...")
                        logger.info("尝试普通扫码登录...")
                        print("💡 请使用手机微信扫描二维码")

                        itchat.auto_login(
                            hotReload=False,
                            statusStorageDir=settings.WECHAT_STATUS_STORAGE,
                            enableCmdQR=2,
                            loginCallback=self._login_callback,
                            exitCallback=self._exit_callback,
                            qrCallback=self._qr_callback
                        )
                        login_success = True
                        print("✅ 普通扫码登录成功")
                        logger.info("普通扫码登录成功")
                    except Exception as e:
                        logger.error(f"普通扫码登录失败: {e}")
                        print(f"❌ 普通扫码登录失败: {e}")
                        print("\n🔧 故障排除建议:")
                        print("  1. 检查网络连接")
                        print("  2. 确保微信账号正常")
                        print("  3. 删除状态文件重新尝试")
                        print("  4. 查看详细日志: wechat_login_debug.log")
                        return False

                if login_success:
                    self.client = itchat
                    self.is_logged_in = True

                    # 注册消息处理器
                    self._register_handlers()

                    print("\n🎉 微信登录流程完成!")
                    logger.info("微信登录成功")
                    return True
                else:
                    logger.error("所有登录方式都失败了")
                    print("\n❌ 所有登录方式都失败了")
                    print("🔧 请检查:")
                    print("  1. 网络连接是否正常")
                    print("  2. 微信账号是否被封禁")
                    print("  3. 防火墙设置")
                    return False

            except Exception as e:
                logger.error(f"微信登录失败: {e}")
                print(f"\n❌ 微信登录失败: {e}")
                import traceback
                traceback.print_exc()
                return False

        def _login_callback(self):
            """登录成功回调"""
            logger.info("微信登录回调：登录成功")
            print("\n" + "=" * 50)
            print("✅ 微信登录成功!")
            print("=" * 50)
            print("🎉 恭喜！微信登录已完成")
            print("🤖 现在可以开始使用微信机器人功能")
            print("📱 登录信息:")

            try:
                # 获取用户信息
                user_info = itchat.search_friends()
                if user_info:
                    myself = user_info[0]
                    print(f"   👤 用户名: {myself.get('NickName', '未知')}")
                    print(f"   🆔 UserName: {myself.get('UserName', '未知')[:20]}...")
                    print(f"   📝 备注名: {myself.get('RemarkName', '无')}")

                # 获取统计信息
                friends = itchat.get_friends(update=True)
                chatrooms = itchat.get_chatrooms(update=True)
                groups = [r for r in chatrooms if '@@' in r.get('UserName', '')]

                print(f"   👥 好友数量: {len(friends)}")
                print(f"   💬 聊天室数量: {len(chatrooms)}")
                print(f"   👥 群组数量: {len(groups)}")

            except Exception as e:
                logger.debug(f"获取登录后信息失败: {e}")
                print("   ℹ️  详细信息获取失败，但登录已成功")

            print("\n💡 下一步操作:")
            print("   1. 机器人会自动开始监听消息")
            print("   2. 可以在微信群中@机器人测试")
            print("   3. 按 Ctrl+C 停止机器人")
            print("=" * 50)

        def _exit_callback(self):
            """退出回调"""
            logger.info("微信登录回调：退出")
            print("\n⚠️  微信已退出登录")
            print("👋 登录会话已结束")

        def _qr_callback(self, uuid, status, qrcode):
            """二维码回调"""
            status_messages = {
                '0': "请扫描二维码登录微信",
                '200': "二维码扫描成功",
                '201': "请在手机上确认登录",
                '202': "二维码已确认，正在登录...",
                '400': "二维码获取失败",
                '408': "二维码已过期，正在刷新...",
                '500': "服务器错误",
                '501': "登录环境异常",
                '502': "账号异常",
                '503': "操作频繁，请稍后再试",
                '504': "登录超时"
            }

            message = status_messages.get(status, f"未知状态: {status}")
            logger.info(f"二维码状态: {status} - {message}")

            # 打印到控制台，方便用户查看
            print(f"\n[微信登录] 状态: {status} - {message}")

            if status == '0':
                print("💡 提示: 请使用手机微信扫描二维码")
                print("📱 如果二维码不清晰，可以:")
                print("   1. 调整终端窗口大小")
                print("   2. 查看项目根目录下的二维码图片文件")

                # 保存二维码图片
                try:
                    import qrcode
                    qr = qrcode.QRCode()
                    qr.add_data(f'https://login.weixin.qq.com/l/{uuid}')
                    qr.make(fit=True)
                    img = qr.make_image(fill_color="black", back_color="white")
                    qr_file = f"wechat_login_qr_{uuid[:8]}.png"
                    img.save(qr_file)
                    logger.info(f"二维码已保存到: {qr_file}")
                    print(f"📄 二维码已保存到: {qr_file}")
                except Exception as e:
                    logger.debug(f"保存二维码失败: {e}")

            elif status == '200':
                print("✅ 二维码已扫描")
                print("📱 请在手机上点击'登录'按钮")

            elif status == '201':
                print("⏳ 等待手机确认...")
                print("📱 检查手机微信，点击'登录'确认")

            elif status == '202':
                print("🔄 正在登录中...")
                print("⏳ 请稍候...")

            elif status == '408':
                print("⚠️  二维码已过期")
                print("🔄 正在生成新的二维码...")

        def logout(self):
            """退出登录"""
            try:
                if self.client:
                    self.client.logout()
                self.is_logged_in = False
                self.running = False
                logger.info("微信已退出登录")
            except Exception as e:
                logger.error(f"退出登录失败: {e}")

        def _register_handlers(self):
            """注册消息处理器"""
            # 群聊文本消息处理器
            @self.client.msg_register(TEXT, isGroupChat=True)
            def handle_group_text_message(msg):
                self._process_message(msg)

            # 私聊文本消息处理器
            @self.client.msg_register(TEXT, isGroupChat=False)
            def handle_private_text_message(msg):
                self._process_message(msg)

            # 群聊图片消息处理器
            @self.client.msg_register(PICTURE, isGroupChat=True)
            def handle_group_picture_message(msg):
                self._process_message(msg)

            # 私聊图片消息处理器
            @self.client.msg_register(PICTURE, isGroupChat=False)
            def handle_private_picture_message(msg):
                self._process_message(msg)

            # 群聊文件消息处理器
            @self.client.msg_register(ATTACHMENT, isGroupChat=True)
            def handle_group_file_message(msg):
                self._process_message(msg)

            # 私聊文件消息处理器
            @self.client.msg_register(ATTACHMENT, isGroupChat=False)
            def handle_private_file_message(msg):
                self._process_message(msg)

            # 群聊视频消息处理器
            @self.client.msg_register(VIDEO, isGroupChat=True)
            def handle_group_video_message(msg):
                self._process_message(msg)

            # 私聊视频消息处理器
            @self.client.msg_register(VIDEO, isGroupChat=False)
            def handle_private_video_message(msg):
                self._process_message(msg)

            # 群聊语音消息处理器
            @self.client.msg_register(RECORDING, isGroupChat=True)
            def handle_group_voice_message(msg):
                self._process_message(msg)

            # 私聊语音消息处理器
            @self.client.msg_register(RECORDING, isGroupChat=False)
            def handle_private_voice_message(msg):
                self._process_message(msg)

            logger.info("消息处理器注册完成（包含群聊和私聊）")

        def _process_message(self, msg: Dict[str, Any]):
            """处理接收到的消息"""
            try:
                # 提取消息基本信息
                message_info = self._extract_message_info(msg)

                # 保存到数据库
                self._save_message_to_db(message_info)

                # 调用注册的消息处理器
                for handler_name, handler in self.message_handlers.items():
                    try:
                        handler(message_info)
                    except Exception as e:
                        logger.error(f"消息处理器 {handler_name} 执行失败: {e}")

            except Exception as e:
                logger.error(f"处理消息失败: {e}")

        def _extract_message_info(self, msg: Dict[str, Any]) -> Dict[str, Any]:
            """提取消息信息"""
            try:
                return {
                    "message_id": msg.get("MsgId", ""),
                    "content": msg.get("Text", ""),
                    "sender_id": msg.get("FromUserName", ""),
                    "sender_name": msg.get("ActualNickName", msg.get("NickName", "未知用户")),
                    "group_id": msg.get("FromUserName", ""),
                    "group_name": msg.get("User", {}).get("NickName", "未知群组"),
                    "message_type": self._get_message_type(msg.get("Type")),
                    "timestamp": datetime.fromtimestamp(msg.get("CreateTime", 0)).isoformat(),
                    "is_group": msg.get("IsGroup", False)
                }
            except Exception as e:
                logger.error(f"提取消息信息失败: {e}")
                return {}

        def _get_message_type(self, msg_type: int) -> str:
            """获取消息类型字符串"""
            type_map = {
                1: "text",      # 文本
                3: "image",     # 图片
                6: "file",      # 文件
                62: "video",    # 视频
                34: "audio"     # 语音
            }
            return type_map.get(msg_type, "unknown")

        def _save_message_to_db(self, message_info: Dict[str, Any]):
            """保存消息到数据库"""
            try:
                chat_message = ChatMessage(
                    message_id=message_info["message_id"],
                    sender_id=message_info["sender_id"],
                    sender_name=message_info["sender_name"],
                    group_id=message_info["group_id"],
                    group_name=message_info["group_name"],
                    content=message_info["content"],
                    message_type=message_info["message_type"],
                    timestamp=datetime.fromisoformat(message_info["timestamp"]),
                    is_group=message_info["is_group"]
                )
                db_handler.add_chat_message(chat_message)
                logger.debug(f"消息保存到数据库: {message_info['message_id']}")
            except Exception as e:
                logger.error(f"保存消息到数据库失败: {e}")

        def register_message_handler(self, name: str, handler: Callable):
            """注册消息处理器"""
            self.message_handlers[name] = handler
            logger.info(f"注册消息处理器: {name}")

        def send_message(self, group_id: str, content: str, is_group: bool = True) -> bool:
            """发送消息"""
            try:
                if not self.client or not self.is_logged_in:
                    logger.error("未登录或客户端未初始化")
                    return False

                # 发送消息
                self.client.send(msg=content, toUserName=group_id)
                logger.info(f"消息发送成功: {group_id} - {content[:50]}...")
                return True

            except Exception as e:
                logger.error(f"发送消息失败: {e}")
                return False

        def send_to_group(self, group_name: str, message: str) -> bool:
            """发送消息到指定群组"""
            try:
                # 查找群组
                chatrooms = self.client.search_chatrooms(name=group_name)
                if not chatrooms:
                    logger.error(f"未找到群组: {group_name}")
                    return False

                # 发送消息
                chatroom = chatrooms[0]
                chatroom.send(message)
                logger.info(f"消息发送到群组 {group_name} 成功")
                return True

            except Exception as e:
                logger.error(f"发送群组消息失败: {e}")
                return False

        def get_group_list(self) -> list:
            """获取群组列表"""
            try:
                if not self.client or not self.is_logged_in:
                    return []

                chatrooms = self.client.get_chatrooms()
                return [
                    {"id": room["UserName"], "name": room["NickName"]}
                    for room in chatrooms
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
                "client_type": "itchat"
            }

        def start(self):
            """启动客户端"""
            if self.running:
                logger.warning("客户端已在运行中")
                return False

            self.running = True

            # 如果未登录，先登录
            if not self.is_logged_in:
                success = self.login()
                if not success:
                    self.running = False
                    return False

            # 启动消息监听
            try:
                self.thread = threading.Thread(target=self.client.run, daemon=True)
                self.thread.start()
                logger.info("微信客户端已启动，开始监听消息")
                return True
            except Exception as e:
                logger.error(f"启动消息监听失败: {e}")
                self.running = False
                return False

        def stop(self):
            """停止客户端"""
            try:
                self.running = False
                if self.client:
                    self.client.logout()
                logger.info("微信客户端已停止")
            except Exception as e:
                logger.error(f"停止客户端失败: {e}")

else:
    # 如果没有找到任何可用的客户端
    logger.error("未找到可用的微信客户端实现")
    raise ImportError("未找到可用的微信客户端实现")


# 创建全局微信客户端实例
wechat_client = WeChatClient()