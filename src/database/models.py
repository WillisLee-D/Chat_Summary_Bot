from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class ChatMessage(Base):
    """微信聊天消息模型"""

    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(String(100), unique=True, index=True)  # 微信消息ID
    sender_id = Column(String(100), index=True)  # 发送者ID
    sender_name = Column(String(200))  # 发送者昵称
    group_id = Column(String(100), index=True)  # 群组ID
    group_name = Column(String(200))  # 群组名称
    message_type = Column(String(50))  # 消息类型：text, image, file等
    content = Column(Text)  # 消息内容
    raw_data = Column(JSON)  # 原始消息数据
    is_at_bot = Column(Boolean, default=False)  # 是否@机器人
    ai_processed = Column(Boolean, default=False)  # 是否经过AI处理
    processed_result = Column(JSON)  # AI处理结果
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联的工单
    tickets = relationship("Ticket", back_populates="chat_message")


class Ticket(Base):
    """ITSM工单模型"""

    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(String(100), unique=True, index=True)  # ITSM工单ID
    ticket_number = Column(String(100), index=True)  # 工单编号
    ticket_type = Column(String(50))  # 工单类型：incident, change, request
    status = Column(String(50))  # 工单状态
    priority = Column(String(50))  # 优先级
    title = Column(String(500))  # 工单标题
    description = Column(Text)  # 工单描述
    requester = Column(String(200))  # 申请人
    assignee = Column(String(200))  # 分配人
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)  # 关闭时间

    # 关联的聊天消息
    chat_message_id = Column(Integer, ForeignKey("chat_messages.id"))
    chat_message = relationship("ChatMessage", back_populates="tickets")

    # 关联的变更请求
    change_request_id = Column(Integer, ForeignKey("change_requests.id"))
    change_request = relationship("ChangeRequest", back_populates="tickets")


class ChangeRequest(Base):
    """变更请求模型"""

    __tablename__ = "change_requests"

    id = Column(Integer, primary_key=True, index=True)
    change_number = Column(String(100), unique=True, index=True)  # 变更编号
    change_type = Column(String(50))  # 变更类型：standard, normal, emergency
    status = Column(String(50))  # 变更状态
    risk_level = Column(String(50))  # 风险等级：low, medium, high
    target = Column(String(500))  # 变更对象
    action = Column(String(500))  # 变更内容
    timing = Column(String(100))  # 变更时间
    reason = Column(Text)  # 变更原因
    impact = Column(Text)  # 影响分析
    rollback_plan = Column(Text)  # 回滚计划
    requester = Column(String(200))  # 申请人
    approver = Column(String(200))  # 审批人
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    scheduled_start = Column(DateTime, nullable=True)  # 计划开始时间
    scheduled_end = Column(DateTime, nullable=True)  # 计划结束时间

    # 关联的工单
    tickets = relationship("Ticket", back_populates="change_request")


class User(Base):
    """用户模型"""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    wechat_id = Column(String(100), unique=True, index=True)  # 微信ID
    wechat_name = Column(String(200))  # 微信昵称
    real_name = Column(String(200))  # 真实姓名
    department = Column(String(200))  # 部门
    role = Column(String(50))  # 角色：customer, admin, operator
    contact_info = Column(JSON)  # 联系信息
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SystemLog(Base):
    """系统日志模型"""

    __tablename__ = "system_logs"

    id = Column(Integer, primary_key=True, index=True)
    level = Column(String(50))  # 日志级别：info, warning, error
    module = Column(String(100))  # 模块名称
    message = Column(Text)  # 日志消息
    details = Column(JSON)  # 详细信息
    created_at = Column(DateTime, default=datetime.utcnow)