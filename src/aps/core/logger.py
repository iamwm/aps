"""
APS日志管理

提供统一的日志配置和管理功能。
"""

import sys
from typing import Optional

from loguru import logger

from ..exceptions import APSConfigError


def setup_logger(
    level: str = "INFO",
    log_file: Optional[str] = None,
    log_format: Optional[str] = None,
) -> None:
    """
    设置APS日志系统

    Args:
        level: 日志级别
        log_file: 日志文件路径，如果为None则只输出到控制台
        log_format: 日志格式，如果为None则使用默认格式
    """
    # 移除默认的日志处理器
    logger.remove()

    # 默认日志格式
    if log_format is None:
        log_format = (
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        )

    # 添加控制台日志处理器
    logger.add(
        sys.stdout,
        format=log_format,
        level=level,
        colorize=True,
        backtrace=True,
        diagnose=True,
    )

    # 如果指定了日志文件，添加文件日志处理器
    if log_file:
        try:
            logger.add(
                log_file,
                format=log_format,
                level=level,
                rotation="10 MB",
                retention="7 days",
                compression="zip",
                backtrace=True,
                diagnose=True,
            )
        except Exception as e:
            raise APSConfigError(f"无法创建日志文件 {log_file}: {e}")

    logger.info(f"日志系统已初始化，级别: {level}")


def get_logger(name: str = None):
    """
    获取日志记录器

    Args:
        name: 日志记录器名称

    Returns:
        日志记录器实例
    """
    if name:
        return logger.bind(name=name)
    return logger
