"""
生产排程数据模型

定义生产排程系统中的核心数据结构和枚举类型。
"""

from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator


class OrderStatus(str, Enum):
    """订单状态"""

    PENDING = "pending"  # 待处理
    CONFIRMED = "confirmed"  # 已确认
    IN_PRODUCTION = "in_production"  # 生产中
    COMPLETED = "completed"  # 已完成
    CANCELLED = "cancelled"  # 已取消


class TaskStatus(str, Enum):
    """任务状态"""

    PENDING = "pending"  # 待执行
    ASSIGNED = "assigned"  # 已分配
    IN_PROGRESS = "in_progress"  # 执行中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"  # 失败
    CANCELLED = "cancelled"  # 已取消


class EquipmentStatus(str, Enum):
    """设备状态"""

    IDLE = "idle"  # 空闲
    RUNNING = "running"  # 运行中
    MAINTENANCE = "maintenance"  # 维护中
    BROKEN = "broken"  # 故障
    OFFLINE = "offline"  # 离线


class Priority(str, Enum):
    """优先级"""

    LOW = "low"  # 低
    NORMAL = "normal"  # 普通
    HIGH = "high"  # 高
    URGENT = "urgent"  # 紧急


class Product(BaseModel):
    """产品模型"""

    id: UUID = Field(default_factory=uuid4)
    name: str = Field(..., description="产品名称")
    code: str = Field(..., description="产品编码")
    description: Optional[str] = Field(None, description="产品描述")
    unit: str = Field(default="件", description="计量单位")
    weight: Optional[float] = Field(None, description="重量(kg)")
    dimensions: Optional[Dict[str, float]] = Field(None, description="尺寸信息")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat(), UUID: lambda v: str(v)}


class Equipment(BaseModel):
    """设备模型"""

    id: UUID = Field(default_factory=uuid4)
    name: str = Field(..., description="设备名称")
    code: str = Field(..., description="设备编码")
    type: str = Field(..., description="设备类型")
    capacity: float = Field(..., description="产能(件/小时)")
    efficiency: float = Field(default=1.0, description="效率系数")
    status: EquipmentStatus = Field(default=EquipmentStatus.IDLE)
    maintenance_schedule: Optional[Dict[str, Any]] = Field(None, description="维护计划")
    location: Optional[str] = Field(None, description="设备位置")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    @field_validator("efficiency")
    @classmethod
    def validate_efficiency(cls, v):
        if not 0 < v <= 1:
            raise ValueError("效率系数必须在0-1之间")
        return v

    @field_validator("capacity")
    @classmethod
    def validate_capacity(cls, v):
        if v <= 0:
            raise ValueError("产能必须大于0")
        return v


class Order(BaseModel):
    """订单模型"""

    id: UUID = Field(default_factory=uuid4)
    order_number: str = Field(..., description="订单号")
    customer_name: str = Field(..., description="客户名称")
    product_id: UUID = Field(..., description="产品ID")
    quantity: int = Field(..., description="订单数量")
    priority: Priority = Field(default=Priority.NORMAL, description="优先级")
    due_date: datetime = Field(..., description="交期")
    status: OrderStatus = Field(default=OrderStatus.PENDING)
    notes: Optional[str] = Field(None, description="备注")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    @field_validator("quantity")
    @classmethod
    def validate_quantity(cls, v):
        if v <= 0:
            raise ValueError("订单数量必须大于0")
        return v


class Task(BaseModel):
    """生产任务模型"""

    id: UUID = Field(default_factory=uuid4)
    order_id: UUID = Field(..., description="关联订单ID")
    product_id: UUID = Field(..., description="产品ID")
    equipment_id: Optional[UUID] = Field(None, description="分配设备ID")
    quantity: int = Field(..., description="任务数量")
    estimated_duration: timedelta = Field(..., description="预计耗时")
    actual_duration: Optional[timedelta] = Field(None, description="实际耗时")
    start_time: Optional[datetime] = Field(None, description="开始时间")
    end_time: Optional[datetime] = Field(None, description="结束时间")
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    priority: Priority = Field(default=Priority.NORMAL)
    dependencies: List[UUID] = Field(default_factory=list, description="依赖任务")
    notes: Optional[str] = Field(None, description="备注")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    @field_validator("quantity")
    @classmethod
    def validate_quantity(cls, v):
        if v <= 0:
            raise ValueError("任务数量必须大于0")
        return v


class Schedule(BaseModel):
    """排程计划模型"""

    id: UUID = Field(default_factory=uuid4)
    name: str = Field(..., description="排程计划名称")
    description: Optional[str] = Field(None, description="描述")
    tasks: List[Task] = Field(default_factory=list, description="任务列表")
    start_date: datetime = Field(..., description="计划开始时间")
    end_date: Optional[datetime] = Field(None, description="计划结束时间")
    total_duration: Optional[timedelta] = Field(None, description="总耗时")
    efficiency: Optional[float] = Field(None, description="排程效率")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    def calculate_metrics(self) -> Dict[str, Any]:
        """计算排程指标"""
        if not self.tasks:
            return {}

        total_tasks = len(self.tasks)
        completed_tasks = len(
            [t for t in self.tasks if t.status == TaskStatus.COMPLETED]
        )
        in_progress_tasks = len(
            [t for t in self.tasks if t.status == TaskStatus.IN_PROGRESS]
        )

        if self.start_date and self.end_date:
            total_duration = self.end_date - self.start_date
        else:
            total_duration = None

        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "in_progress_tasks": in_progress_tasks,
            "completion_rate": completed_tasks / total_tasks if total_tasks > 0 else 0,
            "total_duration": total_duration,
            "efficiency": self.efficiency,
        }


class ProductionPlan(BaseModel):
    """生产计划模型"""

    id: UUID = Field(default_factory=uuid4)
    name: str = Field(..., description="计划名称")
    orders: List[Order] = Field(default_factory=list, description="订单列表")
    products: List[Product] = Field(default_factory=list, description="产品列表")
    equipment: List[Equipment] = Field(default_factory=list, description="设备列表")
    schedules: List[Schedule] = Field(default_factory=list, description="排程列表")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    def get_equipment_by_id(self, equipment_id: UUID) -> Optional[Equipment]:
        """根据ID获取设备"""
        for eq in self.equipment:
            if eq.id == equipment_id:
                return eq
        return None

    def get_product_by_id(self, product_id: UUID) -> Optional[Product]:
        """根据ID获取产品"""
        for product in self.products:
            if product.id == product_id:
                return product
        return None

    def get_order_by_id(self, order_id: UUID) -> Optional[Order]:
        """根据ID获取订单"""
        for order in self.orders:
            if order.id == order_id:
                return order
        return None
