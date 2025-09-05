"""
演示数据生成器

为生产排程系统生成示例数据，用于演示和测试。
"""

import random
from datetime import datetime, timedelta
from typing import Any, Dict, List
from uuid import uuid4

from .models import (
    Equipment,
    EquipmentStatus,
    Order,
    OrderStatus,
    Priority,
    Product,
    ProductionPlan,
)


class DemoDataGenerator:
    """演示数据生成器"""

    def __init__(self):
        self.product_templates = [
            {"name": "智能手机", "code": "PHONE-001", "unit": "台", "weight": 0.2},
            {"name": "笔记本电脑", "code": "LAPTOP-001", "unit": "台", "weight": 2.5},
            {"name": "平板电脑", "code": "TABLET-001", "unit": "台", "weight": 0.8},
            {"name": "智能手表", "code": "WATCH-001", "unit": "只", "weight": 0.05},
            {"name": "蓝牙耳机", "code": "EARPHONE-001", "unit": "副", "weight": 0.1},
            {"name": "充电器", "code": "CHARGER-001", "unit": "个", "weight": 0.3},
            {"name": "数据线", "code": "CABLE-001", "unit": "根", "weight": 0.05},
            {"name": "保护壳", "code": "CASE-001", "unit": "个", "weight": 0.1},
        ]

        self.equipment_templates = [
            {
                "name": "SMT贴片机",
                "code": "SMT-001",
                "type": "贴片设备",
                "capacity": 1000,
                "efficiency": 0.95,
            },
            {
                "name": "波峰焊机",
                "code": "WAVE-001",
                "type": "焊接设备",
                "capacity": 800,
                "efficiency": 0.9,
            },
            {
                "name": "测试设备",
                "code": "TEST-001",
                "type": "测试设备",
                "capacity": 500,
                "efficiency": 0.85,
            },
            {
                "name": "组装线",
                "code": "ASSY-001",
                "type": "组装设备",
                "capacity": 300,
                "efficiency": 0.8,
            },
            {
                "name": "包装机",
                "code": "PACK-001",
                "type": "包装设备",
                "capacity": 1200,
                "efficiency": 0.9,
            },
            {
                "name": "激光打标机",
                "code": "LASER-001",
                "type": "打标设备",
                "capacity": 2000,
                "efficiency": 0.95,
            },
        ]

        self.customer_names = [
            "华为技术有限公司",
            "小米科技有限公司",
            "OPPO广东移动通信有限公司",
            "vivo移动通信有限公司",
            "一加科技",
            "realme真我",
            "魅族科技",
            "联想集团",
            "戴尔科技",
            "惠普公司",
            "华硕电脑",
            "宏碁电脑",
        ]

    def generate_products(self, count: int = 8) -> List[Product]:
        """生成产品数据"""
        products = []

        for i in range(min(count, len(self.product_templates))):
            template = self.product_templates[i]
            product = Product(
                name=template["name"],
                code=template["code"],
                description=f"{template['name']}产品描述",
                unit=template["unit"],
                weight=template["weight"],
                dimensions={
                    "length": random.uniform(10, 30),
                    "width": random.uniform(5, 20),
                    "height": random.uniform(1, 5),
                },
            )
            products.append(product)

        return products

    def generate_equipment(self, count: int = 6) -> List[Equipment]:
        """生成设备数据"""
        equipment = []

        for i in range(min(count, len(self.equipment_templates))):
            template = self.equipment_templates[i]
            eq = Equipment(
                name=template["name"],
                code=template["code"],
                type=template["type"],
                capacity=template["capacity"],
                efficiency=template["efficiency"],
                status=random.choice(
                    [
                        EquipmentStatus.IDLE,
                        EquipmentStatus.RUNNING,
                        EquipmentStatus.MAINTENANCE,
                    ]
                ),
                location=f"车间{i+1}-工位{random.randint(1, 5)}",
            )
            equipment.append(eq)

        return equipment

    def generate_orders(self, products: List[Product], count: int = 20) -> List[Order]:
        """生成订单数据"""
        orders = []

        for i in range(count):
            # 随机选择产品
            product = random.choice(products)

            # 生成订单号
            order_number = f"ORD-{datetime.now().strftime('%Y%m%d')}-{i+1:04d}"

            # 随机选择客户
            customer = random.choice(self.customer_names)

            # 随机数量
            quantity = random.randint(100, 5000)

            # 随机优先级
            priority = random.choices(
                [Priority.LOW, Priority.NORMAL, Priority.HIGH, Priority.URGENT],
                weights=[20, 50, 25, 5],
            )[0]

            # 根据优先级生成交期
            base_days = {
                Priority.URGENT: random.randint(1, 3),
                Priority.HIGH: random.randint(3, 7),
                Priority.NORMAL: random.randint(7, 15),
                Priority.LOW: random.randint(15, 30),
            }

            due_date = datetime.now() + timedelta(days=base_days[priority])

            # 随机状态 - 确保有足够的待排程订单
            if i < 10:  # 前10个订单确保是待排程状态
                status = random.choices(
                    [OrderStatus.PENDING, OrderStatus.CONFIRMED], weights=[50, 50]
                )[0]
            else:
                status = random.choices(
                    [
                        OrderStatus.PENDING,
                        OrderStatus.CONFIRMED,
                        OrderStatus.IN_PRODUCTION,
                    ],
                    weights=[40, 50, 10],  # 增加待排程订单的比例
                )[0]

            order = Order(
                order_number=order_number,
                customer_name=customer,
                product_id=product.id,
                quantity=quantity,
                priority=priority,
                due_date=due_date,
                status=status,
                notes=f"订单备注信息 {i+1}",
            )
            orders.append(order)

        return orders

    def generate_production_plan(self) -> ProductionPlan:
        """生成完整的生产计划"""
        # 生成基础数据
        products = self.generate_products()
        equipment = self.generate_equipment()
        orders = self.generate_orders(products)

        # 创建生产计划
        plan = ProductionPlan(
            name="演示生产计划", products=products, equipment=equipment, orders=orders
        )

        return plan

    def generate_sample_scenarios(self) -> Dict[str, Any]:
        """生成示例场景数据"""
        scenarios = {
            "high_priority_rush": {
                "name": "紧急订单场景",
                "description": "多个高优先级订单需要紧急处理",
                "orders": [
                    {
                        "order_number": "RUSH-001",
                        "customer_name": "华为技术有限公司",
                        "product_name": "智能手机",
                        "quantity": 1000,
                        "priority": "urgent",
                        "due_date": datetime.now() + timedelta(days=1),
                    },
                    {
                        "order_number": "RUSH-002",
                        "customer_name": "小米科技有限公司",
                        "product_name": "笔记本电脑",
                        "quantity": 500,
                        "priority": "high",
                        "due_date": datetime.now() + timedelta(days=2),
                    },
                ],
            },
            "equipment_maintenance": {
                "name": "设备维护场景",
                "description": "部分设备需要维护，影响排程",
                "equipment_status": {
                    "SMT-001": "maintenance",
                    "WAVE-001": "maintenance",
                },
            },
            "capacity_optimization": {
                "name": "产能优化场景",
                "description": "需要优化设备利用率",
                "target_efficiency": 0.85,
            },
        }

        return scenarios

    def generate_performance_metrics(self) -> Dict[str, Any]:
        """生成性能指标数据"""
        metrics = {
            "equipment_utilization": {
                "SMT-001": random.uniform(0.7, 0.95),
                "WAVE-001": random.uniform(0.6, 0.9),
                "TEST-001": random.uniform(0.5, 0.8),
                "ASSY-001": random.uniform(0.4, 0.7),
                "PACK-001": random.uniform(0.8, 0.95),
                "LASER-001": random.uniform(0.6, 0.85),
            },
            "order_completion_rate": random.uniform(0.85, 0.98),
            "on_time_delivery_rate": random.uniform(0.90, 0.99),
            "average_lead_time": random.uniform(5, 15),
            "work_in_progress": random.randint(50, 200),
            "throughput_per_hour": random.uniform(800, 1200),
        }

        return metrics


def create_demo_data() -> ProductionPlan:
    """创建演示数据的便捷函数"""
    generator = DemoDataGenerator()
    return generator.generate_production_plan()


def create_sample_scenarios() -> Dict[str, Any]:
    """创建示例场景的便捷函数"""
    generator = DemoDataGenerator()
    return generator.generate_sample_scenarios()


def create_performance_metrics() -> Dict[str, Any]:
    """创建性能指标的便捷函数"""
    generator = DemoDataGenerator()
    return generator.generate_performance_metrics()
