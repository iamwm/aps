#!/usr/bin/env python3
"""
测试排程创建功能
"""

import asyncio
import sys
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from aps.scheduling import (
    ProductionScheduler, ScheduleOptimizer, SchedulingAPI,
    Order, Product, Equipment, Task, Schedule, ProductionPlan,
    OrderStatus, TaskStatus, EquipmentStatus, Priority
)
from aps.scheduling.demo_data import DemoDataGenerator
from aps.scheduling.web_ui import SchedulingWebUI
from aps.core import Config
from aps import APS


async def test_schedule_creation():
    """测试排程创建功能"""
    print("🔧 设置测试环境...")
    
    # 生成演示数据
    generator = DemoDataGenerator()
    plan = generator.generate_production_plan()
    
    print(f"   ✅ 生成了 {len(plan.products)} 个产品")
    print(f"   ✅ 生成了 {len(plan.equipment)} 台设备")
    print(f"   ✅ 生成了 {len(plan.orders)} 个订单")
    
    # 统计订单状态
    status_count = {}
    for order in plan.orders:
        status = order.status
        status_count[status] = status_count.get(status, 0) + 1
    
    print("\n📊 订单状态分布:")
    for status, count in status_count.items():
        print(f"   {status}: {count} 个")
    
    # 检查待排程订单
    pending_orders = [o for o in plan.orders if o.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED]]
    print(f"\n🎯 待排程订单数量: {len(pending_orders)}")
    
    if not pending_orders:
        print("❌ 没有待排程的订单，无法创建排程计划")
        return
    
    # 创建排程器
    print("\n⚙️ 创建排程器...")
    scheduler = ProductionScheduler(plan)
    
    # 测试创建排程
    print("\n🚀 测试创建排程计划...")
    try:
        schedule = await scheduler.create_schedule(
            name="测试排程计划",
            strategy="fifo",
            start_date=None
        )
        
        print(f"   ✅ 排程计划创建成功: {schedule.name}")
        print(f"   📋 包含任务数量: {len(schedule.tasks)}")
        print(f"   ⏰ 开始时间: {schedule.start_date}")
        print(f"   ⏰ 结束时间: {schedule.end_date}")
        print(f"   📊 总时长: {schedule.total_duration} 小时")
        print(f"   📈 效率: {schedule.efficiency:.2%}")
        
    except Exception as e:
        print(f"   ❌ 创建排程计划失败: {e}")
        return
    
    # 创建API和Web界面
    print("\n🌐 创建API和Web界面...")
    api = SchedulingAPI()
    web_ui = SchedulingWebUI(api)
    
    # 将演示数据加载到API
    api.production_plan = plan
    api.scheduler = scheduler
    
    print("   ✅ API接口已创建")
    print("   ✅ Web界面已创建")
    
    # 启动Web服务
    print("\n🚀 启动Web服务...")
    import uvicorn
    config = uvicorn.Config(
        web_ui.get_app(), 
        host="0.0.0.0", 
        port=8007,
        log_level="info"
    )
    server = uvicorn.Server(config)
    
    print("   ✅ Web服务已启动")
    print("   📱 访问地址: http://localhost:8007/schedules")
    print("   🔗 API地址: http://localhost:8007/api/schedules")
    print("\n⏹️  按 Ctrl+C 停止服务")
    
    # 启动服务器
    await server.serve()


if __name__ == "__main__":
    try:
        asyncio.run(test_schedule_creation())
    except KeyboardInterrupt:
        print("\n\n👋 测试结束！")
    except Exception as e:
        print(f"\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
