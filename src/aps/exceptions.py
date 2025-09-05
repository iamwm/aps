"""
APS异常定义

定义APS系统中使用的自定义异常类。
"""


class APSError(Exception):
    """APS基础异常类"""

    def __init__(self, message: str, error_code: str = None):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)

    def __str__(self) -> str:
        if self.error_code:
            return f"[{self.error_code}] {self.message}"
        return self.message


class APSConfigError(APSError):
    """APS配置错误"""

    def __init__(self, message: str, config_key: str = None):
        self.config_key = config_key
        super().__init__(message, "CONFIG_ERROR")


class APSRuntimeError(APSError):
    """APS运行时错误"""

    def __init__(self, message: str, component: str = None):
        self.component = component
        super().__init__(message, "RUNTIME_ERROR")


class APSValidationError(APSError):
    """APS验证错误"""

    def __init__(self, message: str, field: str = None):
        self.field = field
        super().__init__(message, "VALIDATION_ERROR")
