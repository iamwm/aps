"""
配置管理测试

测试配置加载、验证和管理功能。
"""

import os
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from aps.core import Config
from aps.exceptions import APSConfigError


class TestConfigValidation:
    """测试配置验证"""

    def test_log_level_validation(self):
        """测试日志级别验证"""
        # 有效的日志级别
        valid_levels = [
            "TRACE",
            "DEBUG",
            "INFO",
            "SUCCESS",
            "WARNING",
            "ERROR",
            "CRITICAL",
        ]
        for level in valid_levels:
            config = Config(log_level=level)
            assert config.log_level == level

        # 无效的日志级别
        with pytest.raises(ValueError, match="日志级别必须是以下之一"):
            Config(log_level="INVALID")

    def test_port_validation(self):
        """测试端口验证"""
        # 有效端口
        config = Config(port=8080)
        assert config.port == 8080

        # 无效端口
        with pytest.raises(ValueError, match="端口号必须在1-65535之间"):
            Config(port=0)

        with pytest.raises(ValueError, match="端口号必须在1-65535之间"):
            Config(port=99999)

    def test_cache_ttl_validation(self):
        """测试缓存TTL验证"""
        # 有效TTL
        config = Config(cache_ttl=3600)
        assert config.cache_ttl == 3600

        # 无效TTL
        with pytest.raises(ValueError, match="缓存TTL不能为负数"):
            Config(cache_ttl=-1)


class TestConfigFromEnv:
    """测试从环境变量加载配置"""

    def test_load_from_env(self):
        """测试从环境变量加载"""
        with patch.dict(
            "os.environ",
            {
                "APS_APP_NAME": "Env App",
                "APS_DEBUG": "true",
                "APS_LOG_LEVEL": "DEBUG",
                "APS_PORT": "9000",
                "APS_CACHE_ENABLED": "false",
                "APS_CACHE_TTL": "7200",
            },
        ):
            config = Config.from_env()
            assert config.app_name == "Env App"
            assert config.debug is True
            assert config.log_level == "DEBUG"
            assert config.port == 9000
            assert config.cache_enabled is False
            assert config.cache_ttl == 7200

    def test_env_boolean_conversion(self):
        """测试环境变量布尔值转换"""
        true_values = ["true", "1", "yes", "on"]
        false_values = ["false", "0", "no", "off"]

        for value in true_values:
            with patch.dict("os.environ", {"APS_DEBUG": value}):
                config = Config.from_env()
                assert config.debug is True

        for value in false_values:
            with patch.dict("os.environ", {"APS_DEBUG": value}):
                config = Config.from_env()
                assert config.debug is False

    def test_env_integer_conversion_error(self):
        """测试环境变量整数转换错误"""
        with patch.dict("os.environ", {"APS_PORT": "invalid"}):
            with pytest.raises(
                APSConfigError, match="环境变量 APS_PORT 的值 'invalid' 不是有效的整数"
            ):
                Config.from_env()


class TestConfigFromFile:
    """测试从文件加载配置"""

    def test_load_from_valid_file(self, config_file, sample_config):
        """测试从有效文件加载"""
        config = Config.from_file(config_file)
        assert config.app_name == sample_config.app_name
        assert config.debug == sample_config.debug
        assert config.port == sample_config.port

    def test_load_from_nonexistent_file(self, temp_dir):
        """测试从不存在文件加载"""
        nonexistent_file = temp_dir / "nonexistent.json"
        with pytest.raises(APSConfigError, match="配置文件不存在"):
            Config.from_file(nonexistent_file)

    def test_load_from_invalid_json(self, temp_dir):
        """测试从无效JSON文件加载"""
        invalid_file = temp_dir / "invalid.json"
        invalid_file.write_text("{ invalid json }")

        with pytest.raises(APSConfigError, match="配置文件JSON格式错误"):
            Config.from_file(invalid_file)

    def test_save_and_load_config(self, temp_dir):
        """测试保存和加载配置"""
        original_config = Config(app_name="Test Save", debug=True, port=9000)

        config_file = temp_dir / "test_config.json"
        original_config.save_to_file(config_file)

        loaded_config = Config.from_file(config_file)
        assert loaded_config.app_name == original_config.app_name
        assert loaded_config.debug == original_config.debug
        assert loaded_config.port == original_config.port


class TestConfigMethods:
    """测试配置方法"""

    def test_to_dict(self, sample_config):
        """测试转换为字典"""
        config_dict = sample_config.to_dict()
        assert isinstance(config_dict, dict)
        assert config_dict["app_name"] == sample_config.app_name
        assert config_dict["debug"] == sample_config.debug
        assert config_dict["port"] == sample_config.port

    def test_validate(self, sample_config):
        """测试配置验证"""
        # 有效配置应该不抛出异常
        sample_config.validate()

        # 无效配置应该在创建时就抛出异常
        with pytest.raises(ValueError, match="端口号必须在1-65535之间"):
            Config(port=99999)

    def test_repr(self, sample_config):
        """测试字符串表示"""
        repr_str = repr(sample_config)
        assert "Config" in repr_str
        assert sample_config.app_name in repr_str
        assert str(sample_config.version) in repr_str
        assert str(sample_config.debug) in repr_str
