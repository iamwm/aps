#!/usr/bin/env python3
"""
APS生产排程系统Web界面演示脚本

展示完整的Web界面功能和使用流程。
"""

import asyncio
import sys
import time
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


async def setup_demo_data():
    """设置演示数据"""
    print("🔧 设置演示数据...")
    
    # 生成演示数据
    generator = DemoDataGenerator()
    plan = generator.generate_production_plan()
    
    print(f"   ✅ 生成了 {len(plan.products)} 个产品")
    print(f"   ✅ 生成了 {len(plan.equipment)} 台设备")
    print(f"   ✅ 生成了 {len(plan.orders)} 个订单")
    
    # 创建排程器
    scheduler = ProductionScheduler(plan)
    
    # 创建几个排程计划
    print("\n📅 创建排程计划...")
    
    # FIFO排程
    fifo_schedule = await scheduler.create_schedule(
        name="FIFO排程计划",
        strategy="fifo",
        start_date=None
    )
    print(f"   ✅ FIFO排程: {len(fifo_schedule.tasks)} 个任务")
    
    # 优先级排程
    priority_schedule = await scheduler.create_schedule(
        name="优先级排程计划",
        strategy="priority",
        start_date=None
    )
    print(f"   ✅ 优先级排程: {len(priority_schedule.tasks)} 个任务")
    
    # 优化一个排程
    print("\n🔄 优化排程计划...")
    optimized_schedule = await scheduler.optimize_schedule(priority_schedule)
    print(f"   ✅ 优化完成，效率: {optimized_schedule.efficiency:.2%}")
    
    return plan, scheduler


def print_demo_instructions():
    """打印演示说明"""
    print("\n" + "="*60)
    print("🎉 APS生产排程系统Web界面演示")
    print("="*60)
    print()
    print("📋 演示功能:")
    print("   • 仪表板 - 系统概览和实时监控")
    print("   • 订单管理 - 创建、编辑、筛选订单")
    print("   • 设备管理 - 添加、监控生产设备")
    print("   • 排程管理 - 创建、优化、监控排程")
    print("   • 报表分析 - 生产数据统计和可视化")
    print()
    print("🌐 访问地址:")
    print("   • 主页: http://localhost:8000/")
    print("   • 仪表板: http://localhost:8000/dashboard")
    print("   • 订单管理: http://localhost:8000/orders")
    print("   • 设备管理: http://localhost:8000/equipment")
    print("   • 排程管理: http://localhost:8000/schedules")
    print("   • 报表分析: http://localhost:8000/reports")
    print("   • API文档: http://localhost:8000/docs")
    print()
    print("🎯 演示流程:")
    print("   1. 查看仪表板了解系统概览")
    print("   2. 在订单管理中查看现有订单")
    print("   3. 在设备管理中查看生产设备")
    print("   4. 在排程管理中查看排程计划")
    print("   5. 尝试创建新的排程计划")
    print("   6. 优化排程并查看效果")
    print("   7. 在报表分析中查看统计数据")
    print()
    print("💡 操作提示:")
    print("   • 点击页面上的按钮进行交互")
    print("   • 使用筛选和搜索功能查找数据")
    print("   • 尝试创建新的订单、设备或排程")
    print("   • 观察实时数据更新和状态变化")
    print()
    print("⏹️  按 Ctrl+C 停止演示")
    print("="*60)


async def main():
    """主演示函数"""
    try:
        # 设置演示数据
        plan, scheduler = await setup_demo_data()
        
        # 创建API和Web界面
        print("\n🌐 启动Web服务...")
        api = SchedulingAPI()
        web_ui = SchedulingWebUI(api)
        
        # 将演示数据加载到API
        api.production_plan = plan
        api.scheduler = scheduler
        
        print("   ✅ API接口已创建")
        print("   ✅ Web界面已创建")
        
        # 打印演示说明
        print_demo_instructions()
        
        # 启动Web服务
        import uvicorn
        print("\n🚀 启动Web服务...")
        print("   正在启动，请稍候...")
        
        # 在后台启动服务
        config = uvicorn.Config(
            web_ui.get_app(), 
            host="0.0.0.0", 
            port=8000,
            log_level="info"
        )
        server = uvicorn.Server(config)
        
        # 启动服务器
        await server.serve()
        
    except KeyboardInterrupt:
        print("\n\n👋 演示结束，感谢使用APS生产排程系统！")
    except Exception as e:
        print(f"\n❌ 演示过程中发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
