"""
Pytest配置文件

提供测试的公共配置和fixture。
"""

import asyncio
import os
import tempfile
from pathlib import Path

import pytest

from aps.core import Config


@pytest.fixture(scope="session")
def event_loop():
    """创建事件循环"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def temp_dir():
    """创建临时目录"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_config():
    """示例配置"""
    return Config(
        app_name="Test App",
        version="1.0.0",
        debug=True,
        log_level="DEBUG",
        host="localhost",
        port=8000,
        cache_enabled=True,
        cache_ttl=3600,
    )


@pytest.fixture
def config_file(temp_dir, sample_config):
    """配置文件"""
    config_path = temp_dir / "config.json"
    sample_config.save_to_file(config_path)
    return config_path


@pytest.fixture(autouse=True)
def clean_env():
    """清理环境变量"""
    # 保存原始环境变量
    original_env = {}
    aps_env_vars = [key for key in os.environ.keys() if key.startswith("APS_")]

    for var in aps_env_vars:
        original_env[var] = os.environ.get(var)
        del os.environ[var]

    yield

    # 恢复原始环境变量
    for var, value in original_env.items():
        if value is not None:
            os.environ[var] = value
        elif var in os.environ:
            del os.environ[var]
