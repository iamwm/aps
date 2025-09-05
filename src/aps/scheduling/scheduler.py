"""
生产排程核心算法

实现智能的生产任务调度算法，支持多种排程策略。
"""

import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

from loguru import logger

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


class ProductionScheduler:
    """
    生产排程器

    提供多种排程算法和策略，为生产任务分配最优的设备和时间。
    """

    def __init__(self, plan: ProductionPlan):
        """
        初始化排程器

        Args:
            plan: 生产计划
        """
        self.plan = plan
        self.schedules: List[Schedule] = []

    async def create_schedule(
        self,
        name: str,
        strategy: str = "fifo",
        start_date: Optional[datetime] = None,
        **kwargs,
    ) -> Schedule:
        """
        创建排程计划

        Args:
            name: 排程计划名称
            strategy: 排程策略 (fifo, priority, due_date, efficiency)
            start_date: 开始时间
            **kwargs: 其他参数

        Returns:
            排程计划
        """
        logger.info(f"开始创建排程计划: {name}, 策略: {strategy}")

        if start_date is None:
            start_date = datetime.now()

        # 获取待排程的订单
        logger.info(f"获取待排程的订单: {self.plan.orders}")
        pending_orders = [
            o
            for o in self.plan.orders
            if o.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED]
        ]

        if not pending_orders:
            raise APSRuntimeError("没有待排程的订单")

        # 根据策略排序订单
        sorted_orders = await self._sort_orders_by_strategy(pending_orders, strategy)

        # 生成任务
        tasks = await self._generate_tasks(sorted_orders)

        # 分配设备和时间
        scheduled_tasks = await self._schedule_tasks(tasks, start_date, strategy)

        # 创建排程计划
        schedule = Schedule(
            name=name,
            tasks=scheduled_tasks,
            start_date=start_date,
            end_date=self._calculate_end_date(scheduled_tasks),
            total_duration=self._calculate_total_duration(scheduled_tasks),
            efficiency=self._calculate_efficiency(scheduled_tasks),
        )

        self.schedules.append(schedule)
        logger.info(f"排程计划创建完成: {name}, 任务数: {len(scheduled_tasks)}")

        return schedule

    async def _sort_orders_by_strategy(
        self, orders: List[Order], strategy: str
    ) -> List[Order]:
        """根据策略排序订单"""
        if strategy == "fifo":
            # 先进先出
            return sorted(orders, key=lambda x: x.created_at)
        elif strategy == "priority":
            # 按优先级排序
            priority_order = {
                Priority.URGENT: 4,
                Priority.HIGH: 3,
                Priority.NORMAL: 2,
                Priority.LOW: 1,
            }
            return sorted(
                orders, key=lambda x: priority_order.get(x.priority, 2), reverse=True
            )
        elif strategy == "due_date":
            # 按交期排序
            return sorted(orders, key=lambda x: x.due_date)
        elif strategy == "efficiency":
            # 按效率排序（交期紧迫度 + 优先级）
            def efficiency_score(order):
                days_to_due = (order.due_date - datetime.now()).days
                priority_score = {
                    Priority.URGENT: 4,
                    Priority.HIGH: 3,
                    Priority.NORMAL: 2,
                    Priority.LOW: 1,
                }
                return priority_score.get(order.priority, 2) * (1 / max(days_to_due, 1))

            return sorted(orders, key=efficiency_score, reverse=True)
        else:
            logger.warning(f"未知的排程策略: {strategy}, 使用默认FIFO策略")
            return sorted(orders, key=lambda x: x.created_at)

    async def _generate_tasks(self, orders: List[Order]) -> List[Task]:
        """为订单生成生产任务"""
        tasks = []

        for order in orders:
            # 获取产品信息
            product = self.plan.get_product_by_id(order.product_id)
            if not product:
                logger.warning(f"未找到产品: {order.product_id}")
                continue

            # 根据订单数量生成任务
            # 这里简化处理，实际可能需要根据工艺路线分解
            task = Task(
                order_id=order.id,
                product_id=order.product_id,
                quantity=order.quantity,
                priority=order.priority,
                estimated_duration=self._estimate_duration(order, product),
            )
            tasks.append(task)

        return tasks

    def _estimate_duration(self, order: Order, product: Product) -> timedelta:
        """估算生产耗时"""
        # 简化的耗时估算：基于订单数量和产品复杂度
        base_hours = 2  # 基础时间2小时
        quantity_factor = order.quantity * 0.1  # 每件0.1小时

        # 根据优先级调整
        priority_factor = {
            Priority.URGENT: 0.8,
            Priority.HIGH: 0.9,
            Priority.NORMAL: 1.0,
            Priority.LOW: 1.1,
        }

        total_hours = (base_hours + quantity_factor) * priority_factor.get(
            order.priority, 1.0
        )
        return timedelta(hours=total_hours)

    async def _schedule_tasks(
        self, tasks: List[Task], start_date: datetime, strategy: str
    ) -> List[Task]:
        """为任务分配设备和时间"""
        available_equipment = [
            eq for eq in self.plan.equipment if eq.status == EquipmentStatus.IDLE
        ]

        if not available_equipment:
            raise APSRuntimeError("没有可用的设备")

        scheduled_tasks = []
        current_time = start_date

        for task in tasks:
            # 选择最适合的设备
            best_equipment = await self._select_best_equipment(
                task, available_equipment
            )

            if not best_equipment:
                logger.warning(f"无法为任务 {task.id} 找到合适的设备")
                continue

            # 分配设备
            task.equipment_id = best_equipment.id
            task.start_time = current_time
            task.end_time = current_time + task.estimated_duration
            task.status = TaskStatus.ASSIGNED

            scheduled_tasks.append(task)

            # 更新设备状态
            best_equipment.status = EquipmentStatus.RUNNING

            # 更新时间（简化处理，实际需要考虑设备并行能力）
            current_time = task.end_time

            logger.debug(f"任务 {task.id} 已分配到设备 {best_equipment.name}")

        return scheduled_tasks

    async def _select_best_equipment(
        self, task: Task, available_equipment: List[Equipment]
    ) -> Optional[Equipment]:
        """选择最适合的设备"""
        if not available_equipment:
            return None

        # 简化的设备选择策略：选择产能最高的设备
        # 实际应用中可能需要考虑设备类型匹配、维护计划等因素
        best_equipment = max(
            available_equipment, key=lambda x: x.capacity * x.efficiency
        )

        return best_equipment

    def _calculate_end_date(self, tasks: List[Task]) -> Optional[datetime]:
        """计算排程结束时间"""
        if not tasks:
            return None

        end_times = [task.end_time for task in tasks if task.end_time]
        return max(end_times) if end_times else None

    def _calculate_total_duration(self, tasks: List[Task]) -> Optional[timedelta]:
        """计算总耗时"""
        if not tasks:
            return None

        total_seconds = sum(task.estimated_duration.total_seconds() for task in tasks)
        return timedelta(seconds=total_seconds)

    def _calculate_efficiency(self, tasks: List[Task]) -> float:
        """计算排程效率"""
        if not tasks:
            return 0.0

        # 简化的效率计算：基于设备利用率和任务完成度
        total_capacity = sum(eq.capacity for eq in self.plan.equipment)
        used_capacity = sum(
            task.quantity / task.estimated_duration.total_seconds() * 3600
            for task in tasks
        )

        return min(used_capacity / total_capacity, 1.0) if total_capacity > 0 else 0.0

    async def optimize_schedule(self, schedule: Schedule) -> Schedule:
        """优化排程计划"""
        logger.info(f"开始优化排程计划: {schedule.name}")

        # 这里可以实现更复杂的优化算法
        # 例如：遗传算法、模拟退火、约束规划等

        # 简化优化：重新排序任务以提高效率
        optimized_tasks = await self._optimize_task_order(schedule.tasks)

        # 重新计算时间
        current_time = schedule.start_date
        for task in optimized_tasks:
            task.start_time = current_time
            task.end_time = current_time + task.estimated_duration
            current_time = task.end_time

        # 更新排程计划
        schedule.tasks = optimized_tasks
        schedule.end_date = self._calculate_end_date(optimized_tasks)
        schedule.total_duration = self._calculate_total_duration(optimized_tasks)
        schedule.efficiency = self._calculate_efficiency(optimized_tasks)

        logger.info(f"排程计划优化完成: {schedule.name}")
        return schedule

    async def _optimize_task_order(self, tasks: List[Task]) -> List[Task]:
        """优化任务顺序"""

        # 简化的优化：按优先级和交期重新排序
        def optimization_key(task):
            order = self.plan.get_order_by_id(task.order_id)
            if not order:
                return (0, datetime.max)

            priority_score = {
                Priority.URGENT: 4,
                Priority.HIGH: 3,
                Priority.NORMAL: 2,
                Priority.LOW: 1,
            }
            return (priority_score.get(task.priority, 2), order.due_date)

        return sorted(tasks, key=optimization_key, reverse=True)

    def get_schedule_by_id(self, schedule_id: UUID) -> Optional[Schedule]:
        """根据ID获取排程计划"""
        for schedule in self.schedules:
            if schedule.id == schedule_id:
                return schedule
        return None

    def get_schedules(self) -> List[Schedule]:
        """获取所有排程计划"""
        return self.schedules.copy()

    async def update_task_status(
        self,
        task_id: UUID,
        status: TaskStatus,
        actual_duration: Optional[timedelta] = None,
    ) -> bool:
        """更新任务状态"""
        for schedule in self.schedules:
            for task in schedule.tasks:
                if task.id == task_id:
                    task.status = status
                    if actual_duration:
                        task.actual_duration = actual_duration
                    task.updated_at = datetime.now()

                    # 更新设备状态
                    if status == TaskStatus.COMPLETED:
                        equipment = self.plan.get_equipment_by_id(task.equipment_id)
                        if equipment:
                            equipment.status = EquipmentStatus.IDLE

                    logger.info(f"任务 {task_id} 状态更新为: {status}")
                    return True

        return False
