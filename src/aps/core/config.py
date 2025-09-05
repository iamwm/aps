"""
APS配置管理

提供配置加载、验证和管理功能。
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional, Union

from pydantic import BaseModel, Field, field_validator

from ..exceptions import APSConfigError


class Config(BaseModel):
    """
    APS配置类

    使用Pydantic进行配置验证和类型检查。
    """

    # 基础配置
    app_name: str = Field(default="APS", description="应用名称")
    version: str = Field(default="0.1.0", description="应用版本")
    debug: bool = Field(default=False, description="调试模式")

    # 日志配置
    log_level: str = Field(default="INFO", description="日志级别")
    log_file: Optional[str] = Field(default=None, description="日志文件路径")
    log_format: str = Field(
        default="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        description="日志格式",
    )

    # 服务器配置
    host: str = Field(default="localhost", description="服务器主机")
    port: int = Field(default=8000, description="服务器端口")

    # 数据库配置
    database_url: Optional[str] = Field(default=None, description="数据库连接URL")

    # 缓存配置
    cache_enabled: bool = Field(default=True, description="是否启用缓存")
    cache_ttl: int = Field(default=3600, description="缓存生存时间（秒）")

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v):
        """验证日志级别"""
        valid_levels = [
            "TRACE",
            "DEBUG",
            "INFO",
            "SUCCESS",
            "WARNING",
            "ERROR",
            "CRITICAL",
        ]
        if v.upper() not in valid_levels:
            raise ValueError(f'日志级别必须是以下之一: {", ".join(valid_levels)}')
        return v.upper()

    @field_validator("port")
    @classmethod
    def validate_port(cls, v):
        """验证端口号"""
        if not 1 <= v <= 65535:
            raise ValueError("端口号必须在1-65535之间")
        return v

    @field_validator("cache_ttl")
    @classmethod
    def validate_cache_ttl(cls, v):
        """验证缓存TTL"""
        if v < 0:
            raise ValueError("缓存TTL不能为负数")
        return v

    @classmethod
    def from_env(cls) -> "Config":
        """
        从环境变量加载配置

        Returns:
            Config实例
        """
        env_config = {}

        # 映射环境变量到配置字段
        env_mapping = {
            "APS_APP_NAME": "app_name",
            "APS_VERSION": "version",
            "APS_DEBUG": "debug",
            "APS_LOG_LEVEL": "log_level",
            "APS_LOG_FILE": "log_file",
            "APS_HOST": "host",
            "APS_PORT": "port",
            "APS_DATABASE_URL": "database_url",
            "APS_CACHE_ENABLED": "cache_enabled",
            "APS_CACHE_TTL": "cache_ttl",
        }

        for env_var, config_key in env_mapping.items():
            value = os.getenv(env_var)
            if value is not None:
                # 类型转换
                if config_key in ["debug", "cache_enabled"]:
                    env_config[config_key] = value.lower() in ("true", "1", "yes", "on")
                elif config_key in ["port", "cache_ttl"]:
                    try:
                        env_config[config_key] = int(value)
                    except ValueError:
                        raise APSConfigError(
                            f"环境变量 {env_var} 的值 '{value}' 不是有效的整数"
                        )
                else:
                    env_config[config_key] = value

        return cls(**env_config)

    @classmethod
    def from_file(cls, file_path: Union[str, Path]) -> "Config":
        """
        从配置文件加载配置

        Args:
            file_path: 配置文件路径

        Returns:
            Config实例

        Raises:
            APSConfigError: 配置文件加载失败时抛出
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise APSConfigError(f"配置文件不存在: {file_path}")

        try:
            import json

            with open(file_path, "r", encoding="utf-8") as f:
                config_data = json.load(f)
            return cls(**config_data)
        except json.JSONDecodeError as e:
            raise APSConfigError(f"配置文件JSON格式错误: {e}")
        except Exception as e:
            raise APSConfigError(f"加载配置文件失败: {e}")

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return self.model_dump()

    def save_to_file(self, file_path: Union[str, Path]) -> None:
        """
        保存配置到文件

        Args:
            file_path: 配置文件路径
        """
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)

        import json

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

    def validate(self) -> None:
        """
        验证配置

        Raises:
            APSConfigError: 配置验证失败时抛出
        """
        try:
            # Pydantic会自动进行验证
            self.model_dump()
        except Exception as e:
            raise APSConfigError(f"配置验证失败: {e}")

    def __repr__(self) -> str:
        return f"Config(app_name='{self.app_name}', version='{self.version}', debug={self.debug})"
