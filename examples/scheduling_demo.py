#!/usr/bin/env python3
"""
生产排程系统演示程序

展示APS生产排程系统的核心功能和使用方法。
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime, timedelta

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from aps.scheduling import (
    ProductionScheduler, ScheduleOptimizer, SchedulingAPI,
    Order, Product, Equipment, Task, Schedule, ProductionPlan,
    OrderStatus, TaskStatus, EquipmentStatus, Priority
)
from aps.scheduling.demo_data import DemoDataGenerator
from aps.scheduling.web_ui import SchedulingWebUI
from aps.core import Config
from aps import APS


async def main():
    """主演示函数"""
    print("=== APS生产排程系统演示 ===\n")
    
    try:
        # 1. 创建APS系统
        print("1. 初始化APS系统...")
        config = Config(
            app_name="生产排程演示系统",
            debug=True,
            log_level="INFO"
        )
        aps = APS(config)
        await aps.initialize()
        print("   APS系统初始化完成")
        
        # 2. 生成演示数据
        print("\n2. 生成演示数据...")
        generator = DemoDataGenerator()
        production_plan = generator.generate_production_plan()
        print(f"   生成了 {len(production_plan.products)} 个产品")
        print(f"   生成了 {len(production_plan.equipment)} 台设备")
        print(f"   生成了 {len(production_plan.orders)} 个订单")
        
        # 3. 创建排程器
        print("\n3. 创建生产排程器...")
        scheduler = ProductionScheduler(production_plan)
        print("   排程器创建完成")
        
        # 4. 创建排程计划
        print("\n4. 创建排程计划...")
        schedule = await scheduler.create_schedule(
            name="演示排程计划",
            strategy="priority",
            start_date=datetime.now()
        )
        print(f"   排程计划创建完成: {schedule.name}")
        print(f"   包含 {len(schedule.tasks)} 个任务")
        print(f"   预计完成时间: {schedule.end_date}")
        print(f"   排程效率: {schedule.efficiency:.2%}")
        
        # 5. 显示排程详情
        print("\n5. 排程计划详情:")
        for i, task in enumerate(schedule.tasks[:5], 1):  # 只显示前5个任务
            order = production_plan.get_order_by_id(task.order_id)
            product = production_plan.get_product_by_id(task.product_id)
            equipment = production_plan.get_equipment_by_id(task.equipment_id)
            
            print(f"   任务 {i}:")
            print(f"     订单: {order.order_number if order else 'N/A'}")
            print(f"     产品: {product.name if product else 'N/A'}")
            print(f"     设备: {equipment.name if equipment else 'N/A'}")
            print(f"     数量: {task.quantity}")
            print(f"     开始时间: {task.start_time}")
            print(f"     结束时间: {task.end_time}")
            print(f"     优先级: {task.priority}")
            print()
        
        # 6. 优化排程
        print("6. 优化排程计划...")
        optimizer = ScheduleOptimizer(max_iterations=50, population_size=20)
        optimized_schedule = await scheduler.optimize_schedule(schedule)
        print(f"   优化完成，新效率: {optimized_schedule.efficiency:.2%}")
        
        # 7. 模拟任务执行
        print("\n7. 模拟任务执行...")
        for i, task in enumerate(optimized_schedule.tasks[:3], 1):  # 模拟前3个任务
            print(f"   执行任务 {i}: {task.id}")
            await scheduler.update_task_status(task.id, TaskStatus.IN_PROGRESS)
            await asyncio.sleep(0.1)  # 模拟执行时间
            await scheduler.update_task_status(task.id, TaskStatus.COMPLETED)
            print(f"   任务 {i} 执行完成")
        
        # 8. 显示统计信息
        print("\n8. 系统统计信息:")
        metrics = schedule.calculate_metrics()
        print(f"   总任务数: {metrics.get('total_tasks', 0)}")
        print(f"   已完成任务: {metrics.get('completed_tasks', 0)}")
        print(f"   进行中任务: {metrics.get('in_progress_tasks', 0)}")
        print(f"   完成率: {metrics.get('completion_rate', 0):.2%}")
        
        # 9. 创建API和Web界面
        print("\n9. 创建API和Web界面...")
        api = SchedulingAPI()
        web_ui = SchedulingWebUI(api)
        
        # 将演示数据加载到API
        api.production_plan = production_plan
        api.scheduler = scheduler
        
        print("   API接口已创建")
        print("   Web界面已创建")
        print("   可以通过以下方式访问:")
        print("   - API文档: http://localhost:8000/docs")
        print("   - Web界面: http://localhost:8000/")
        
        # 10. 显示使用建议
        print("\n10. 使用建议:")
        print("   - 使用 'aps scheduling run' 命令启动Web服务")
        print("   - 通过Web界面管理订单、设备和排程")
        print("   - 使用API接口集成到其他系统")
        print("   - 根据实际需求调整排程策略和优化参数")
        
        print("\n=== 演示完成 ===")
        
    except Exception as e:
        print(f"演示过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # 关闭APS系统
        await aps.shutdown()


def run_demo():
    """运行演示的便捷函数"""
    asyncio.run(main())


if __name__ == "__main__":
    run_demo()
