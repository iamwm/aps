"""
生产排程API接口

提供RESTful API接口用于生产排程系统的交互。
"""

import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from pydantic import BaseModel

from ..exceptions import APSRuntimeError
from .models import (
    Equipment,
    EquipmentStatus,
    Order,
    OrderStatus,
    Priority,
    Product,
    ProductionPlan,
    Schedule,
    Task,
    TaskStatus,
)
from .optimizer import ScheduleOptimizer
from .scheduler import ProductionScheduler


# API请求/响应模型
class CreateOrderRequest(BaseModel):
    """创建订单请求"""

    order_number: str
    customer_name: str
    product_id: UUID
    quantity: int
    priority: Priority = Priority.NORMAL
    due_date: datetime
    notes: Optional[str] = None


class CreateProductRequest(BaseModel):
    """创建产品请求"""

    name: str
    code: str
    description: Optional[str] = None
    unit: str = "件"
    weight: Optional[float] = None
    dimensions: Optional[Dict[str, float]] = None


class CreateEquipmentRequest(BaseModel):
    """创建设备请求"""

    name: str
    code: str
    type: str
    capacity: float
    efficiency: float = 1.0
    location: Optional[str] = None


class CreateScheduleRequest(BaseModel):
    """创建排程请求"""

    name: str
    strategy: str = "fifo"
    start_date: Optional[datetime] = None
    optimize: bool = False


class UpdateTaskStatusRequest(BaseModel):
    """更新任务状态请求"""

    status: TaskStatus
    actual_duration: Optional[timedelta] = None


class SchedulingAPI:
    """生产排程API"""

    def __init__(self):
        self.app = FastAPI(
            title="APS生产排程系统",
            description="为中小型制造业企业提供智能生产任务调度",
            version="1.0.0",
        )

        # 添加CORS中间件
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        # 初始化数据
        self.production_plan = ProductionPlan(name="默认生产计划")
        self.scheduler = ProductionScheduler(self.production_plan)
        self.optimizer = ScheduleOptimizer()

        # 注册路由
        self._register_routes()

    def _register_routes(self):
        """注册API路由"""

        @self.app.get("/")
        async def root():
            """根路径"""
            return {"message": "APS生产排程系统API", "version": "1.0.0"}

        # 产品管理
        @self.app.post("/api/products", response_model=Product)
        async def create_product(request: CreateProductRequest):
            """创建产品"""
            try:
                product = Product(**request.dict())
                self.production_plan.products.append(product)
                logger.info(f"创建产品: {product.name}")
                return product
            except Exception as e:
                logger.error(f"创建产品失败: {e}")
                raise HTTPException(status_code=400, detail=str(e))

        @self.app.get("/api/products", response_model=List[Product])
        async def get_products():
            """获取所有产品"""
            return self.production_plan.products

        @self.app.get("/api/products/{product_id}", response_model=Product)
        async def get_product(product_id: UUID):
            """获取单个产品"""
            product = self.production_plan.get_product_by_id(product_id)
            if not product:
                raise HTTPException(status_code=404, detail="产品不存在")
            return product

        # 设备管理
        @self.app.post("/api/equipment", response_model=Equipment)
        async def create_equipment(request: CreateEquipmentRequest):
            """创建设备"""
            try:
                equipment = Equipment(**request.dict())
                self.production_plan.equipment.append(equipment)
                logger.info(f"创建设备: {equipment.name}")
                return equipment
            except Exception as e:
                logger.error(f"创建设备失败: {e}")
                raise HTTPException(status_code=400, detail=str(e))

        @self.app.get("/api/equipment", response_model=List[Equipment])
        async def get_equipment():
            """获取所有设备"""
            return self.production_plan.equipment

        @self.app.get("/api/equipment/{equipment_id}", response_model=Equipment)
        async def get_equipment_by_id(equipment_id: UUID):
            """获取单个设备"""
            equipment = self.production_plan.get_equipment_by_id(equipment_id)
            if not equipment:
                raise HTTPException(status_code=404, detail="设备不存在")
            return equipment

        @self.app.put("/api/equipment/{equipment_id}", response_model=Equipment)
        async def update_equipment(equipment_id: UUID, request: CreateEquipmentRequest):
            """更新设备"""
            equipment = self.production_plan.get_equipment_by_id(equipment_id)
            if not equipment:
                raise HTTPException(status_code=404, detail="设备不存在")

            try:
                # 更新设备信息
                equipment.name = request.name
                equipment.code = request.code
                equipment.type = request.type
                equipment.capacity = request.capacity
                equipment.efficiency = request.efficiency
                equipment.location = request.location
                equipment.updated_at = datetime.now()

                logger.info(f"更新设备: {equipment.name}")
                return equipment
            except Exception as e:
                logger.error(f"更新设备失败: {e}")
                raise HTTPException(status_code=400, detail=str(e))

        @self.app.delete("/api/equipment/{equipment_id}")
        async def delete_equipment(equipment_id: UUID):
            """删除设备"""
            equipment = self.production_plan.get_equipment_by_id(equipment_id)
            if not equipment:
                raise HTTPException(status_code=404, detail="设备不存在")

            try:
                self.production_plan.equipment.remove(equipment)
                logger.info(f"删除设备: {equipment.name}")
                return {"message": "设备删除成功"}
            except Exception as e:
                logger.error(f"删除设备失败: {e}")
                raise HTTPException(status_code=400, detail=str(e))

        # 订单管理
        @self.app.post("/api/orders", response_model=Order)
        async def create_order(request: CreateOrderRequest):
            """创建订单"""
            try:
                order = Order(**request.dict())
                self.production_plan.orders.append(order)
                logger.info(f"创建订单: {order.order_number}")
                return order
            except Exception as e:
                logger.error(f"创建订单失败: {e}")
                raise HTTPException(status_code=400, detail=str(e))

        @self.app.get("/api/orders", response_model=List[Order])
        async def get_orders():
            """获取所有订单"""
            return self.production_plan.orders

        @self.app.get("/api/orders/{order_id}", response_model=Order)
        async def get_order(order_id: UUID):
            """获取单个订单"""
            order = self.production_plan.get_order_by_id(order_id)
            if not order:
                raise HTTPException(status_code=404, detail="订单不存在")
            return order

        @self.app.put("/api/orders/{order_id}", response_model=Order)
        async def update_order(order_id: UUID, request: CreateOrderRequest):
            """更新订单"""
            order = self.production_plan.get_order_by_id(order_id)
            if not order:
                raise HTTPException(status_code=404, detail="订单不存在")

            try:
                # 更新订单信息
                order.order_number = request.order_number
                order.customer_name = request.customer_name
                order.product_id = request.product_id
                order.quantity = request.quantity
                order.priority = request.priority
                order.due_date = request.due_date
                order.notes = request.notes
                order.updated_at = datetime.now()

                logger.info(f"更新订单: {order.order_number}")
                return order
            except Exception as e:
                logger.error(f"更新订单失败: {e}")
                raise HTTPException(status_code=400, detail=str(e))

        @self.app.delete("/api/orders/{order_id}")
        async def delete_order(order_id: UUID):
            """删除订单"""
            order = self.production_plan.get_order_by_id(order_id)
            if not order:
                raise HTTPException(status_code=404, detail="订单不存在")

            try:
                self.production_plan.orders.remove(order)
                logger.info(f"删除订单: {order.order_number}")
                return {"message": "订单删除成功"}
            except Exception as e:
                logger.error(f"删除订单失败: {e}")
                raise HTTPException(status_code=400, detail=str(e))

        # 排程管理
        @self.app.post("/api/schedules", response_model=Schedule)
        async def create_schedule(
            request: CreateScheduleRequest, background_tasks: BackgroundTasks
        ):
            """创建排程计划"""
            try:
                # 检查是否有待排程的订单
                pending_orders = [
                    o
                    for o in self.production_plan.orders
                    if o.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED]
                ]

                if not pending_orders:
                    # 统计订单状态
                    status_count = {}
                    for order in self.production_plan.orders:
                        status = order.status
                        status_count[status] = status_count.get(status, 0) + 1

                    error_msg = f"没有待排程的订单。当前订单状态分布: {status_count}。请确保有状态为'pending'或'confirmed'的订单。"
                    logger.warning(error_msg)
                    raise HTTPException(status_code=400, detail=error_msg)

                schedule = await self.scheduler.create_schedule(
                    name=request.name,
                    strategy=request.strategy,
                    start_date=request.start_date,
                )

                # 如果需要优化，在后台执行
                if request.optimize:
                    background_tasks.add_task(
                        self._optimize_schedule_background, schedule
                    )

                logger.info(
                    f"创建排程计划: {schedule.name}, 包含 {len(pending_orders)} 个待排程订单"
                )
                return schedule
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"创建排程计划失败: {e}")
                raise HTTPException(status_code=400, detail=str(e))

        @self.app.get("/api/schedules", response_model=List[Schedule])
        async def get_schedules():
            """获取所有排程计划"""
            return self.scheduler.get_schedules()

        @self.app.get("/api/schedules/{schedule_id}", response_model=Schedule)
        async def get_schedule(schedule_id: UUID):
            """获取单个排程计划"""
            schedule = self.scheduler.get_schedule_by_id(schedule_id)
            if not schedule:
                raise HTTPException(status_code=404, detail="排程计划不存在")
            return schedule

        @self.app.post("/api/schedules/{schedule_id}/optimize", response_model=Schedule)
        async def optimize_schedule(schedule_id: UUID):
            """优化排程计划"""
            schedule = self.scheduler.get_schedule_by_id(schedule_id)
            if not schedule:
                raise HTTPException(status_code=404, detail="排程计划不存在")

            try:
                optimized_schedule = await self.scheduler.optimize_schedule(schedule)
                logger.info(f"优化排程计划: {schedule.name}")
                return optimized_schedule
            except Exception as e:
                logger.error(f"优化排程计划失败: {e}")
                raise HTTPException(status_code=400, detail=str(e))

        @self.app.delete("/api/schedules/{schedule_id}")
        async def delete_schedule(schedule_id: UUID):
            """删除排程计划"""
            schedule = self.scheduler.get_schedule_by_id(schedule_id)
            if not schedule:
                raise HTTPException(status_code=404, detail="排程计划不存在")

            try:
                self.scheduler.schedules.remove(schedule)
                logger.info(f"删除排程计划: {schedule.name}")
                return {"message": "排程计划删除成功"}
            except Exception as e:
                logger.error(f"删除排程计划失败: {e}")
                raise HTTPException(status_code=400, detail=str(e))

        # 任务管理
        @self.app.get("/api/schedules/{schedule_id}/tasks", response_model=List[Task])
        async def get_schedule_tasks(schedule_id: UUID):
            """获取排程计划的任务"""
            schedule = self.scheduler.get_schedule_by_id(schedule_id)
            if not schedule:
                raise HTTPException(status_code=404, detail="排程计划不存在")
            return schedule.tasks

        @self.app.patch("/api/tasks/{task_id}/status")
        async def update_task_status(task_id: UUID, request: UpdateTaskStatusRequest):
            """更新任务状态"""
            try:
                success = await self.scheduler.update_task_status(
                    task_id=task_id,
                    status=request.status,
                    actual_duration=request.actual_duration,
                )

                if not success:
                    raise HTTPException(status_code=404, detail="任务不存在")

                logger.info(f"更新任务状态: {task_id} -> {request.status}")
                return {"message": "任务状态更新成功"}
            except Exception as e:
                logger.error(f"更新任务状态失败: {e}")
                raise HTTPException(status_code=400, detail=str(e))

        # 统计信息
        @self.app.get("/api/statistics")
        async def get_statistics():
            """获取统计信息"""
            try:
                stats = {
                    "total_products": len(self.production_plan.products),
                    "total_equipment": len(self.production_plan.equipment),
                    "total_orders": len(self.production_plan.orders),
                    "total_schedules": len(self.scheduler.get_schedules()),
                    "pending_orders": len(
                        [
                            o
                            for o in self.production_plan.orders
                            if o.status == OrderStatus.PENDING
                        ]
                    ),
                    "active_equipment": len(
                        [
                            e
                            for e in self.production_plan.equipment
                            if e.status == EquipmentStatus.RUNNING
                        ]
                    ),
                }
                return stats
            except Exception as e:
                logger.error(f"获取统计信息失败: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        # 排程建议
        @self.app.get("/recommendations")
        async def get_recommendations():
            """获取排程建议"""
            try:
                recommendations = await self._generate_recommendations()
                return recommendations
            except Exception as e:
                logger.error(f"获取排程建议失败: {e}")
                raise HTTPException(status_code=500, detail=str(e))

    async def _optimize_schedule_background(self, schedule: Schedule):
        """后台优化排程计划"""
        try:
            await self.scheduler.optimize_schedule(schedule)
            logger.info(f"后台优化完成: {schedule.name}")
        except Exception as e:
            logger.error(f"后台优化失败: {e}")

    async def _generate_recommendations(self) -> Dict[str, Any]:
        """生成排程建议"""
        recommendations = {
            "equipment_utilization": [],
            "order_priorities": [],
            "schedule_optimization": [],
        }

        # 设备利用率建议
        for equipment in self.production_plan.equipment:
            if equipment.status == EquipmentStatus.IDLE:
                recommendations["equipment_utilization"].append(
                    {
                        "equipment_id": equipment.id,
                        "equipment_name": equipment.name,
                        "suggestion": "设备空闲，建议分配任务",
                    }
                )

        # 订单优先级建议
        urgent_orders = [
            o
            for o in self.production_plan.orders
            if o.priority == Priority.URGENT and o.status == OrderStatus.PENDING
        ]
        if urgent_orders:
            recommendations["order_priorities"].append(
                {
                    "type": "urgent_orders",
                    "count": len(urgent_orders),
                    "suggestion": f"有{len(urgent_orders)}个紧急订单待处理",
                }
            )

        # 排程优化建议
        schedules = self.scheduler.get_schedules()
        for schedule in schedules:
            if schedule.efficiency and schedule.efficiency < 0.7:
                recommendations["schedule_optimization"].append(
                    {
                        "schedule_id": schedule.id,
                        "schedule_name": schedule.name,
                        "efficiency": schedule.efficiency,
                        "suggestion": "排程效率较低，建议优化",
                    }
                )

        return recommendations

    def get_app(self) -> FastAPI:
        """获取FastAPI应用实例"""
        return self.app


# 创建API实例
scheduling_api = SchedulingAPI()
app = scheduling_api.get_app()
