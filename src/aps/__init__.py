"""
APS (Advanced Python System) - 高级Python系统

一个现代化的Python开发框架，提供高效、可扩展的解决方案。
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"
__description__ = "高级Python系统 - Advanced Python System"

# 导入主要模块
from .core import APS
from .exceptions import APSConfigError, APSError, APSRuntimeError

# 导入排程模块（可选）
try:
    from .scheduling import (
        Equipment,
        Order,
        Product,
        ProductionPlan,
        ProductionScheduler,
        Schedule,
        ScheduleOptimizer,
        SchedulingAPI,
        Task,
    )

    SCHEDULING_AVAILABLE = True
except ImportError:
    SCHEDULING_AVAILABLE = False

# 定义公共API
__all__ = [
    "APS",
    "APSError",
    "APSConfigError",
    "APSRuntimeError",
    "__version__",
    "__author__",
    "__email__",
    "__description__",
    "SCHEDULING_AVAILABLE",
]

# 如果排程模块可用，添加到公共API
if SCHEDULING_AVAILABLE:
    __all__.extend(
        [
            "ProductionScheduler",
            "ScheduleOptimizer",
            "SchedulingAPI",
            "Order",
            "Product",
            "Equipment",
            "Task",
            "Schedule",
            "ProductionPlan",
        ]
    )
