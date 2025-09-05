"""
APS核心功能测试

测试APS系统的主要功能。
"""

import asyncio
from unittest.mock import Mock, patch

import pytest

from aps import APS
from aps.core import Config
from aps.exceptions import APSConfigError, APSError, APSRuntimeError, APSValidationError


class TestConfig:
    """测试配置类"""

    def test_default_config(self):
        """测试默认配置"""
        config = Config()
        assert config.app_name == "APS"
        assert config.version == "0.1.0"
        assert config.debug is False
        assert config.log_level == "INFO"
        assert config.host == "localhost"
        assert config.port == 8000

    def test_custom_config(self):
        """测试自定义配置"""
        config = Config(app_name="Test App", debug=True, log_level="DEBUG", port=9000)
        assert config.app_name == "Test App"
        assert config.debug is True
        assert config.log_level == "DEBUG"
        assert config.port == 9000

    def test_config_validation(self):
        """测试配置验证"""
        # 测试无效的日志级别
        with pytest.raises(ValueError):
            Config(log_level="INVALID")

        # 测试无效的端口号
        with pytest.raises(ValueError):
            Config(port=99999)

        # 测试负数的缓存TTL
        with pytest.raises(ValueError):
            Config(cache_ttl=-1)

    def test_config_from_env(self):
        """测试从环境变量加载配置"""
        with patch.dict(
            "os.environ",
            {"APS_APP_NAME": "Env App", "APS_DEBUG": "true", "APS_PORT": "9000"},
        ):
            config = Config.from_env()
            assert config.app_name == "Env App"
            assert config.debug is True
            assert config.port == 9000

    def test_config_to_dict(self):
        """测试配置转字典"""
        config = Config(app_name="Test")
        config_dict = config.to_dict()
        assert isinstance(config_dict, dict)
        assert config_dict["app_name"] == "Test"


class TestAPS:
    """测试APS核心类"""

    @pytest.fixture
    def config(self):
        """测试配置"""
        return Config(debug=True, log_level="DEBUG")

    @pytest.fixture
    def aps(self, config):
        """测试APS实例"""
        return APS(config)

    def test_aps_initialization(self, aps, config):
        """测试APS初始化"""
        assert aps.config == config
        assert aps._initialized is False
        assert isinstance(aps._components, dict)

    @pytest.mark.asyncio
    async def test_aps_initialize(self, aps):
        """测试APS异步初始化"""
        await aps.initialize()
        assert aps._initialized is True
        assert "example" in aps._components

    @pytest.mark.asyncio
    async def test_aps_shutdown(self, aps):
        """测试APS关闭"""
        await aps.initialize()
        assert aps._initialized is True

        await aps.shutdown()
        assert aps._initialized is False
        assert len(aps._components) == 0

    def test_aps_add_component(self, aps):
        """测试添加组件"""
        component = {"test": "data"}
        aps.add_component("test_component", component)
        assert "test_component" in aps._components
        assert aps._components["test_component"] == component

    def test_aps_get_component_before_init(self, aps):
        """测试在初始化前获取组件"""
        aps.add_component("test", {})
        with pytest.raises(APSRuntimeError, match="系统尚未初始化"):
            aps.get_component("test")

    @pytest.mark.asyncio
    async def test_aps_get_component_after_init(self, aps):
        """测试在初始化后获取组件"""
        test_component = {"data": "test"}
        aps.add_component("test", test_component)
        await aps.initialize()

        component = aps.get_component("test")
        assert component == test_component

    def test_aps_get_nonexistent_component(self, aps):
        """测试获取不存在的组件"""
        aps._initialized = True  # 模拟已初始化
        with pytest.raises(APSRuntimeError, match="组件 'nonexistent' 不存在"):
            aps.get_component("nonexistent")

    def test_aps_repr(self, aps):
        """测试APS字符串表示"""
        repr_str = repr(aps)
        assert "APS" in repr_str
        assert "initialized=False" in repr_str
        assert "components=0" in repr_str


class TestExceptions:
    """测试异常类"""

    def test_aps_error(self):
        """测试基础异常"""
        error = APSError("Test error", "TEST_CODE")
        assert str(error) == "[TEST_CODE] Test error"
        assert error.message == "Test error"
        assert error.error_code == "TEST_CODE"

    def test_aps_error_without_code(self):
        """测试无错误码的异常"""
        error = APSError("Test error")
        assert str(error) == "Test error"
        assert error.error_code is None

    def test_aps_config_error(self):
        """测试配置错误"""
        error = APSConfigError("Config error", "config_key")
        assert str(error) == "[CONFIG_ERROR] Config error"
        assert error.config_key == "config_key"

    def test_aps_runtime_error(self):
        """测试运行时错误"""
        error = APSRuntimeError("Runtime error", "component")
        assert str(error) == "[RUNTIME_ERROR] Runtime error"
        assert error.component == "component"

    def test_aps_validation_error(self):
        """测试验证错误"""
        error = APSValidationError("Validation error", "field")
        assert str(error) == "[VALIDATION_ERROR] Validation error"
        assert error.field == "field"


@pytest.mark.asyncio
class TestAsyncIntegration:
    """测试异步集成"""

    async def test_full_aps_lifecycle(self):
        """测试完整的APS生命周期"""
        config = Config(debug=True)
        aps = APS(config)

        # 初始化
        await aps.initialize()
        assert aps.is_initialized

        # 添加组件
        aps.add_component("test", {"value": 42})

        # 获取组件
        component = aps.get_component("test")
        assert component["value"] == 42

        # 关闭
        await aps.shutdown()
        assert not aps.is_initialized


if __name__ == "__main__":
    pytest.main([__file__])
