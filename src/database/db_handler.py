import logging
from typing import Optional, List, Dict, Any
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError

from config import settings
from .models import Base, ChatMessage, Ticket, ChangeRequest, User, SystemLog

logger = logging.getLogger(__name__)


class DatabaseHandler:
    """数据库处理类"""

    def __init__(self):
        self.engine = create_engine(
            settings.DATABASE_URL,
            connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
        )
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

    def init_db(self):
        """初始化数据库，创建所有表"""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("数据库表创建成功")
        except SQLAlchemyError as e:
            logger.error(f"数据库初始化失败: {e}")
            raise

    def get_db(self):
        """获取数据库会话"""
        db = self.SessionLocal()
        try:
            yield db
        finally:
            db.close()

    # ChatMessage 相关操作
    def save_chat_message(self, message_data: Dict[str, Any]) -> Optional[ChatMessage]:
        """保存聊天消息"""
        db = self.SessionLocal()
        try:
            message = ChatMessage(**message_data)
            db.add(message)
            db.commit()
            db.refresh(message)
            logger.info(f"聊天消息保存成功: {message.id}")
            return message
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"保存聊天消息失败: {e}")
            return None
        finally:
            db.close()

    def get_chat_message_by_id(self, message_id: str) -> Optional[ChatMessage]:
        """根据消息ID获取聊天消息"""
        db = self.SessionLocal()
        try:
            message = db.query(ChatMessage).filter(ChatMessage.message_id == message_id).first()
            return message
        except SQLAlchemyError as e:
            logger.error(f"获取聊天消息失败: {e}")
            return None
        finally:
            db.close()

    def get_recent_messages(self, group_id: str, limit: int = 50) -> List[ChatMessage]:
        """获取指定群组的最近消息"""
        db = self.SessionLocal()
        try:
            messages = (
                db.query(ChatMessage)
                .filter(ChatMessage.group_id == group_id)
                .order_by(ChatMessage.created_at.desc())
                .limit(limit)
                .all()
            )
            return messages
        except SQLAlchemyError as e:
            logger.error(f"获取最近消息失败: {e}")
            return []
        finally:
            db.close()

    # Ticket 相关操作
    def create_ticket(self, ticket_data: Dict[str, Any]) -> Optional[Ticket]:
        """创建工单"""
        db = self.SessionLocal()
        try:
            ticket = Ticket(**ticket_data)
            db.add(ticket)
            db.commit()
            db.refresh(ticket)
            logger.info(f"工单创建成功: {ticket.ticket_number}")
            return ticket
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"创建工单失败: {e}")
            return None
        finally:
            db.close()

    def update_ticket_status(self, ticket_id: str, status: str) -> bool:
        """更新工单状态"""
        db = self.SessionLocal()
        try:
            ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
            if ticket:
                ticket.status = status
                ticket.updated_at = datetime.utcnow()
                if status in ["closed", "resolved"]:
                    ticket.closed_at = datetime.utcnow()
                db.commit()
                logger.info(f"工单状态更新成功: {ticket_id} -> {status}")
                return True
            return False
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"更新工单状态失败: {e}")
            return False
        finally:
            db.close()

    # ChangeRequest 相关操作
    def create_change_request(self, change_data: Dict[str, Any]) -> Optional[ChangeRequest]:
        """创建变更请求"""
        db = self.SessionLocal()
        try:
            change_request = ChangeRequest(**change_data)
            db.add(change_request)
            db.commit()
            db.refresh(change_request)
            logger.info(f"变更请求创建成功: {change_request.change_number}")
            return change_request
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"创建变更请求失败: {e}")
            return None
        finally:
            db.close()

    # User 相关操作
    def get_or_create_user(self, wechat_id: str, wechat_name: str) -> Optional[User]:
        """获取或创建用户"""
        db = self.SessionLocal()
        try:
            user = db.query(User).filter(User.wechat_id == wechat_id).first()
            if not user:
                user = User(wechat_id=wechat_id, wechat_name=wechat_name)
                db.add(user)
                db.commit()
                db.refresh(user)
                logger.info(f"用户创建成功: {wechat_id}")
            return user
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"获取或创建用户失败: {e}")
            return None
        finally:
            db.close()

    # 统计和查询
    def get_ticket_stats(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict[str, Any]:
        """获取工单统计信息"""
        db = self.SessionLocal()
        try:
            query = db.query(Ticket)

            if start_date:
                query = query.filter(Ticket.created_at >= start_date)
            if end_date:
                query = query.filter(Ticket.created_at <= end_date)

            total = query.count()
            by_type = db.query(Ticket.ticket_type, db.func.count(Ticket.id)).group_by(Ticket.ticket_type).all()
            by_status = db.query(Ticket.status, db.func.count(Ticket.id)).group_by(Ticket.status).all()

            return {
                "total": total,
                "by_type": dict(by_type),
                "by_status": dict(by_status)
            }
        except SQLAlchemyError as e:
            logger.error(f"获取工单统计失败: {e}")
            return {"total": 0, "by_type": {}, "by_status": {}}
        finally:
            db.close()

    def get_change_request_stats(self) -> Dict[str, Any]:
        """获取变更请求统计信息"""
        db = self.SessionLocal()
        try:
            total = db.query(ChangeRequest).count()
            by_risk = db.query(ChangeRequest.risk_level, db.func.count(ChangeRequest.id)).group_by(ChangeRequest.risk_level).all()
            by_status = db.query(ChangeRequest.status, db.func.count(ChangeRequest.id)).group_by(ChangeRequest.status).all()

            return {
                "total": total,
                "by_risk": dict(by_risk),
                "by_status": dict(by_status)
            }
        except SQLAlchemyError as e:
            logger.error(f"获取变更请求统计失败: {e}")
            return {"total": 0, "by_risk": {}, "by_status": {}}
        finally:
            db.close()


# 创建全局数据库处理器实例
db_handler = DatabaseHandler()