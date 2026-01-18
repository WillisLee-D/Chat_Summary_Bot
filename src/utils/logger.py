"""日志配置模块"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from logging.handlers import RotatingFileHandler


def setup_logger(name: str = "itsm_bot", log_level: str = "INFO") -> logging.Logger:
    """设置日志记录器"""

    # 创建日志目录
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    # 创建日志文件路径
    log_file = log_dir / f"{name}_{datetime.now().strftime('%Y%m%d')}.log"

    # 配置日志格式
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    # 创建日志记录器
    logger = logging.getLogger(name)

    # 设置日志级别
    level = getattr(logging, log_level.upper(), logging.INFO)
    logger.setLevel(level)

    # 清除现有的处理器
    logger.handlers.clear()

    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_formatter = logging.Formatter(log_format, date_format)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # 文件处理器（轮转）
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=10,
        encoding="utf-8"
    )
    file_handler.setLevel(level)
    file_formatter = logging.Formatter(log_format, date_format)
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    return logger


def get_module_logger(module_name: str) -> logging.Logger:
    """获取模块日志记录器"""
    return logging.getLogger(f"itsm_bot.{module_name}")


class LogContext:
    """日志上下文管理器"""

    def __init__(self, logger: logging.Logger, operation: str, **kwargs):
        self.logger = logger
        self.operation = operation
        self.kwargs = kwargs
        self.start_time = None

    def __enter__(self):
        self.start_time = datetime.now()
        self.logger.info(f"开始执行: {self.operation}", extra=self.kwargs)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = (datetime.now() - self.start_time).total_seconds()

        if exc_type is None:
            self.logger.info(
                f"执行完成: {self.operation} - 耗时: {duration:.2f}秒",
                extra=self.kwargs
            )
        else:
            self.logger.error(
                f"执行失败: {self.operation} - 错误: {exc_val} - 耗时: {duration:.2f}秒",
                extra=self.kwargs,
                exc_info=True
            )


def log_operation(operation: str):
    """操作日志装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            logger = get_module_logger(func.__module__)

            # 提取关键参数用于日志
            log_kwargs = {}
            if args and len(args) > 0:
                if hasattr(args[0], '__class__'):
                    log_kwargs['class'] = args[0].__class__.__name__

            with LogContext(logger, operation, **log_kwargs):
                return func(*args, **kwargs)
        return wrapper
    return decorator


# 创建全局日志记录器
logger = setup_logger()

# 常用日志函数
def log_info(message: str, **kwargs):
    """记录信息日志"""
    logger.info(message, extra=kwargs)

def log_warning(message: str, **kwargs):
    """记录警告日志"""
    logger.warning(message, extra=kwargs)

def log_error(message: str, **kwargs):
    """记录错误日志"""
    logger.error(message, extra=kwargs)

def log_exception(message: str, exception: Exception, **kwargs):
    """记录异常日志"""
    logger.error(f"{message}: {exception}", extra=kwargs, exc_info=True)

def log_debug(message: str, **kwargs):
    """记录调试日志"""
    logger.debug(message, extra=kwargs)