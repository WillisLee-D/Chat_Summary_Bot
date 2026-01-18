import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置类"""

    # 应用配置
    APP_NAME: str = "ITSM微信机器人"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # 数据库配置
    DATABASE_URL: str = "sqlite:///./data/chat_history.db"

    # 微信配置
    WECHAT_CLIENT_TYPE: str = "itchat"  # itchat, wechaty
    WECHAT_AUTO_LOGIN: bool = True
    WECHAT_HOT_RELOAD: bool = True
    WECHAT_STATUS_STORAGE: str = "itchat.pkl"
    WECHAT_WECHATY_TOKEN: Optional[str] = None  # Wechaty token

    # AI配置
    AI_PROVIDER: str = "openai"  # openai, claude, deepseek, local
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-3.5-turbo"
    CLAUDE_API_KEY: Optional[str] = None
    CLAUDE_MODEL: str = "claude-3-haiku-20240307"
    DEEPSEEK_API_KEY: Optional[str] = None
    DEEPSEEK_MODEL: str = "deepseek-chat"
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"

    # ITSM配置
    ITSM_SYSTEM: str = "servicenow"  # servicenow, jira, custom
    ITSM_API_URL: Optional[str] = None
    ITSM_API_KEY: Optional[str] = None
    ITSM_USERNAME: Optional[str] = None
    ITSM_PASSWORD: Optional[str] = None

    # 通知配置
    NOTIFICATION_ENABLED: bool = True
    NOTIFICATION_TEMPLATE_PATH: str = "./templates"

    # 报告配置
    REPORT_OUTPUT_DIR: str = "./data/reports"
    REPORT_GENERATION_SCHEDULE: str = "0 0 1 * *"  # 每月1号

    class Config:
        env_file = ".env"
        case_sensitive = False


# 创建全局配置实例
settings = Settings()