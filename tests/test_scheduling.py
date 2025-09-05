"""
生产排程系统测试

测试生产排程系统的核心功能。
"""

import asyncio
from datetime import datetime, timedelta
from uuid import uuid4

import pytest

from aps.exceptions import APSRuntimeError
from aps.scheduling import (
    Equipment,
    EquipmentStatus,
    Order,
    OrderStatus,
    Priority,
    Product,
    ProductionPlan,
    ProductionScheduler,
    Schedule,
    ScheduleOptimizer,
    Task,
    TaskStatus,
)
from aps.scheduling.demo_data import DemoDataGenerator


class TestSchedulingModels:
    """测试排程模型"""

    def test_product_creation(self):
        """测试产品创建"""
        product = Product(
            name="测试产品",
            code="TEST-001",
            description="测试产品描述",
            unit="件",
            weight=1.5,
        )
        assert product.name == "测试产品"
        assert product.code == "TEST-001"
        assert product.unit == "件"
        assert product.weight == 1.5

    def test_equipment_creation(self):
        """测试设备创建"""
        equipment = Equipment(
            name="测试设备",
            code="EQ-001",
            type="测试设备",
            capacity=100.0,
            efficiency=0.9,
        )
        assert equipment.name == "测试设备"
        assert equipment.capacity == 100.0
        assert equipment.efficiency == 0.9
        assert equipment.status == EquipmentStatus.IDLE

    def test_order_creation(self):
        """测试订单创建"""
        product_id = uuid4()
        order = Order(
            order_number="ORD-001",
            customer_name="测试客户",
            product_id=product_id,
            quantity=100,
            priority=Priority.HIGH,
            due_date=datetime.now() + timedelta(days=7),
        )
        assert order.order_number == "ORD-001"
        assert order.quantity == 100
        assert order.priority == Priority.HIGH
        assert order.status == OrderStatus.PENDING

    def test_task_creation(self):
        """测试任务创建"""
        order_id = uuid4()
        product_id = uuid4()
        equipment_id = uuid4()

        task = Task(
            order_id=order_id,
            product_id=product_id,
            equipment_id=equipment_id,
            quantity=50,
            estimated_duration=timedelta(hours=2),
        )
        assert task.quantity == 50
        assert task.estimated_duration == timedelta(hours=2)
        assert task.status == TaskStatus.PENDING


class TestProductionScheduler:
    """测试生产排程器"""

    @pytest.fixture
    def production_plan(self):
        """创建测试用的生产计划"""
        generator = DemoDataGenerator()
        return generator.generate_production_plan()

    @pytest.fixture
    def scheduler(self, production_plan):
        """创建排程器"""
        return ProductionScheduler(production_plan)

    @pytest.mark.asyncio
    async def test_create_schedule(self, scheduler):
        """测试创建排程计划"""
        schedule = await scheduler.create_schedule(
            name="测试排程", strategy="fifo", start_date=datetime.now()
        )

        assert schedule.name == "测试排程"
        assert len(schedule.tasks) > 0
        assert schedule.start_date is not None
        assert schedule.end_date is not None

    @pytest.mark.asyncio
    async def test_schedule_strategies(self, scheduler):
        """测试不同排程策略"""
        strategies = ["fifo", "priority", "due_date", "efficiency"]

        for strategy in strategies:
            schedule = await scheduler.create_schedule(
                name=f"测试排程_{strategy}",
                strategy=strategy,
                start_date=datetime.now(),
            )
            assert schedule.name == f"测试排程_{strategy}"
            assert len(schedule.tasks) > 0

    @pytest.mark.asyncio
    async def test_optimize_schedule(self, scheduler):
        """测试排程优化"""
        # 创建初始排程
        schedule = await scheduler.create_schedule(
            name="优化测试排程", strategy="fifo", start_date=datetime.now()
        )

        original_efficiency = schedule.efficiency

        # 优化排程
        optimized_schedule = await scheduler.optimize_schedule(schedule)

        assert optimized_schedule.name == "优化测试排程"
        assert optimized_schedule.efficiency is not None

    @pytest.mark.asyncio
    async def test_update_task_status(self, scheduler):
        """测试更新任务状态"""
        # 创建排程
        schedule = await scheduler.create_schedule(
            name="状态测试排程", strategy="fifo", start_date=datetime.now()
        )

        if schedule.tasks:
            task = schedule.tasks[0]

            # 更新任务状态
            success = await scheduler.update_task_status(
                task.id, TaskStatus.IN_PROGRESS
            )
            assert success

            # 验证状态更新
            updated_task = next((t for t in schedule.tasks if t.id == task.id), None)
            assert updated_task.status == TaskStatus.IN_PROGRESS

    def test_get_schedule_by_id(self, scheduler):
        """测试根据ID获取排程"""
        # 创建排程
        schedule = scheduler.get_schedule_by_id(uuid4())
        assert schedule is None  # 不存在的ID应该返回None


class TestScheduleOptimizer:
    """测试排程优化器"""

    @pytest.fixture
    def optimizer(self):
        """创建优化器"""
        return ScheduleOptimizer(max_iterations=10, population_size=5)

    @pytest.fixture
    def test_schedule(self):
        """创建测试排程"""
        generator = DemoDataGenerator()
        plan = generator.generate_production_plan()
        scheduler = ProductionScheduler(plan)

        # 创建简单排程
        import asyncio

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        schedule = loop.run_until_complete(
            scheduler.create_schedule("测试排程", "fifo")
        )
        loop.close()

        return schedule

    @pytest.mark.asyncio
    async def test_genetic_algorithm_optimization(self, optimizer, test_schedule):
        """测试遗传算法优化"""
        # 创建测试数据
        generator = DemoDataGenerator()
        plan = generator.generate_production_plan()

        # 运行遗传算法优化
        optimized_schedule = await optimizer.optimize_with_genetic_algorithm(
            test_schedule, plan.equipment, plan.orders
        )

        assert optimized_schedule is not None
        assert optimized_schedule.name == test_schedule.name

    @pytest.mark.asyncio
    async def test_constraint_programming_optimization(self, optimizer, test_schedule):
        """测试约束规划优化"""
        constraints = {
            "priority_order": {
                Priority.URGENT: 4,
                Priority.HIGH: 3,
                Priority.NORMAL: 2,
                Priority.LOW: 1,
            }
        }

        optimized_schedule = await optimizer.optimize_with_constraint_programming(
            test_schedule, constraints
        )

        assert optimized_schedule is not None
        assert optimized_schedule.name == f"{test_schedule.name}_optimized"


class TestDemoDataGenerator:
    """测试演示数据生成器"""

    def test_generator_creation(self):
        """测试生成器创建"""
        generator = DemoDataGenerator()
        assert generator is not None

    def test_generate_products(self):
        """测试生成产品"""
        generator = DemoDataGenerator()
        products = generator.generate_products(5)

        assert len(products) == 5
        assert all(isinstance(p, Product) for p in products)
        assert all(p.name for p in products)
        assert all(p.code for p in products)

    def test_generate_equipment(self):
        """测试生成设备"""
        generator = DemoDataGenerator()
        equipment = generator.generate_equipment(3)

        assert len(equipment) == 3
        assert all(isinstance(eq, Equipment) for eq in equipment)
        assert all(eq.name for eq in equipment)
        assert all(eq.capacity > 0 for eq in equipment)

    def test_generate_orders(self):
        """测试生成订单"""
        generator = DemoDataGenerator()
        products = generator.generate_products(3)
        orders = generator.generate_orders(products, 5)

        assert len(orders) == 5
        assert all(isinstance(o, Order) for o in orders)
        assert all(o.order_number for o in orders)
        assert all(o.quantity > 0 for o in orders)

    def test_generate_production_plan(self):
        """测试生成生产计划"""
        generator = DemoDataGenerator()
        plan = generator.generate_production_plan()

        assert isinstance(plan, ProductionPlan)
        assert len(plan.products) > 0
        assert len(plan.equipment) > 0
        assert len(plan.orders) > 0

    def test_generate_sample_scenarios(self):
        """测试生成示例场景"""
        generator = DemoDataGenerator()
        scenarios = generator.generate_sample_scenarios()

        assert isinstance(scenarios, dict)
        assert "high_priority_rush" in scenarios
        assert "equipment_maintenance" in scenarios
        assert "capacity_optimization" in scenarios

    def test_generate_performance_metrics(self):
        """测试生成性能指标"""
        generator = DemoDataGenerator()
        metrics = generator.generate_performance_metrics()

        assert isinstance(metrics, dict)
        assert "equipment_utilization" in metrics
        assert "order_completion_rate" in metrics
        assert "on_time_delivery_rate" in metrics


class TestIntegration:
    """集成测试"""

    @pytest.mark.asyncio
    async def test_full_scheduling_workflow(self):
        """测试完整的排程工作流程"""
        # 1. 生成数据
        generator = DemoDataGenerator()
        plan = generator.generate_production_plan()

        # 2. 创建排程器
        scheduler = ProductionScheduler(plan)

        # 3. 创建排程
        schedule = await scheduler.create_schedule(
            name="集成测试排程", strategy="priority", start_date=datetime.now()
        )

        assert schedule is not None
        assert len(schedule.tasks) > 0

        # 4. 优化排程
        optimizer = ScheduleOptimizer(max_iterations=5, population_size=3)
        optimized_schedule = await scheduler.optimize_schedule(schedule)

        assert optimized_schedule is not None

        # 5. 模拟任务执行
        if optimized_schedule.tasks:
            task = optimized_schedule.tasks[0]
            success = await scheduler.update_task_status(task.id, TaskStatus.COMPLETED)
            assert success

        # 6. 计算指标
        metrics = schedule.calculate_metrics()
        assert "total_tasks" in metrics
        assert "completion_rate" in metrics


if __name__ == "__main__":
    pytest.main([__file__])
