#!/usr/bin/env python3
"""
测试演示数据加载功能
"""

import sys
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from aps.scheduling.api import SchedulingAPI
from aps.scheduling.demo_data import DemoDataGenerator
from aps.scheduling.scheduler import ProductionScheduler


def test_demo_data_loading():
    """测试演示数据加载功能"""
    print("🔧 测试演示数据加载...")
    
    # 创建API（模拟CLI中的初始化）
    api = SchedulingAPI()
    
    print(f"   📊 初始生产计划: {api.production_plan.name}")
    print(f"   📋 初始订单数量: {len(api.production_plan.orders)}")
    print(f"   🏭 初始设备数量: {len(api.production_plan.equipment)}")
    print(f"   📦 初始产品数量: {len(api.production_plan.products)}")
    
    # 模拟CLI中的演示数据加载
    print("\n🔄 加载演示数据...")
    generator = DemoDataGenerator()
    demo_plan = generator.generate_production_plan()
    
    # 替换生产计划
    api.production_plan = demo_plan
    # 重新创建排程器
    api.scheduler = ProductionScheduler(demo_plan)
    
    print(f"   ✅ 演示生产计划: {api.production_plan.name}")
    print(f"   📋 演示订单数量: {len(api.production_plan.orders)}")
    print(f"   🏭 演示设备数量: {len(api.production_plan.equipment)}")
    print(f"   📦 演示产品数量: {len(api.production_plan.products)}")
    
    # 统计订单状态
    status_count = {}
    for order in api.production_plan.orders:
        status = order.status
        status_count[status] = status_count.get(status, 0) + 1
    
    print("\n📊 订单状态分布:")
    for status, count in status_count.items():
        print(f"   {status}: {count} 个")
    
    # 检查待排程订单
    from aps.scheduling.models import OrderStatus
    pending_orders = [o for o in api.production_plan.orders 
                     if o.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED]]
    print(f"\n🎯 待排程订单数量: {len(pending_orders)}")
    
    # 验证排程器是否使用正确的数据
    print(f"\n🔍 排程器验证:")
    print(f"   排程器计划名称: {api.scheduler.plan.name}")
    print(f"   排程器订单数量: {len(api.scheduler.plan.orders)}")
    print(f"   排程器设备数量: {len(api.scheduler.plan.equipment)}")
    print(f"   排程器产品数量: {len(api.scheduler.plan.products)}")
    
    # 检查排程器是否与API使用相同的数据
    if api.scheduler.plan is api.production_plan:
        print("   ✅ 排程器使用正确的数据")
    else:
        print("   ❌ 排程器数据不一致")
    
    print("\n🎉 演示数据加载测试完成！")


if __name__ == "__main__":
    test_demo_data_loading()
