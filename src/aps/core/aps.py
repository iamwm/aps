"""
APS核心类

APS系统的主要入口点和核心功能实现。
"""

import asyncio
from typing import Any, Dict, Optional

from loguru import logger

from ..exceptions import APSConfigError, APSError, APSRuntimeError
from .config import Config
from .logger import setup_logger


class APS:
    """
    APS (Advanced Python System) 主类

    提供系统初始化、配置管理和核心功能。
    """

    def __init__(self, config: Optional[Config] = None):
        """
        初始化APS实例

        Args:
            config: 配置对象，如果为None则使用默认配置
        """
        self.config = config or Config()
        self._initialized = False
        self._components: Dict[str, Any] = {}

        # 设置日志
        setup_logger(self.config.log_level)
        logger.info("APS实例已创建")

    async def initialize(self) -> None:
        """
        异步初始化APS系统

        Raises:
            APSRuntimeError: 初始化失败时抛出
        """
        try:
            logger.info("开始初始化APS系统...")

            # 验证配置
            self.config.validate()

            # 初始化组件
            await self._initialize_components()

            self._initialized = True
            logger.info("APS系统初始化完成")

        except Exception as e:
            logger.error(f"APS系统初始化失败: {e}")
            raise APSRuntimeError(f"初始化失败: {e}")

    async def _initialize_components(self) -> None:
        """初始化系统组件"""
        # 这里可以添加各种组件的初始化逻辑
        logger.debug("初始化系统组件...")

        # 示例：初始化示例组件
        self._components["example"] = {"status": "initialized"}

        logger.debug("系统组件初始化完成")

    def get_component(self, name: str) -> Any:
        """
        获取系统组件

        Args:
            name: 组件名称

        Returns:
            组件实例

        Raises:
            APSRuntimeError: 组件不存在时抛出
        """
        if not self._initialized:
            raise APSRuntimeError("系统尚未初始化")

        if name not in self._components:
            raise APSRuntimeError(f"组件 '{name}' 不存在")

        return self._components[name]

    def add_component(self, name: str, component: Any) -> None:
        """
        添加系统组件

        Args:
            name: 组件名称
            component: 组件实例
        """
        self._components[name] = component
        logger.debug(f"添加组件: {name}")

    async def shutdown(self) -> None:
        """关闭APS系统"""
        if not self._initialized:
            return

        logger.info("开始关闭APS系统...")

        # 清理组件
        self._components.clear()

        self._initialized = False
        logger.info("APS系统已关闭")

    @property
    def is_initialized(self) -> bool:
        """检查系统是否已初始化"""
        return self._initialized

    def __repr__(self) -> str:
        return (
            f"APS(initialized={self._initialized}, components={len(self._components)})"
        )
