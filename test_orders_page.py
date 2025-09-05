#!/usr/bin/env python3
"""
测试订单页面功能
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


async def test_orders_page():
    """测试订单页面功能"""
    print("🔧 设置测试环境...")
    
    # 生成演示数据
    generator = DemoDataGenerator()
    plan = generator.generate_production_plan()
    
    print(f"   ✅ 生成了 {len(plan.products)} 个产品")
    print(f"   ✅ 生成了 {len(plan.equipment)} 台设备")
    print(f"   ✅ 生成了 {len(plan.orders)} 个订单")
    
    # 创建API和Web界面
    print("\n🌐 创建API和Web界面...")
    api = SchedulingAPI()
    web_ui = SchedulingWebUI(api)
    
    # 将演示数据加载到API
    api.production_plan = plan
    api.scheduler = ProductionScheduler(plan)
    
    print("   ✅ API接口已创建")
    print("   ✅ Web界面已创建")
    
    # 启动Web服务
    print("\n🚀 启动Web服务...")
    import uvicorn
    config = uvicorn.Config(
        web_ui.get_app(), 
        host="0.0.0.0", 
        port=8006,
        log_level="info"
    )
    server = uvicorn.Server(config)
    
    print("   ✅ Web服务已启动")
    print("   📱 访问地址: http://localhost:8006/orders")
    print("   🔗 API地址: http://localhost:8006/api/orders")
    print("\n⏹️  按 Ctrl+C 停止服务")
    
    # 启动服务器
    await server.serve()


if __name__ == "__main__":
    try:
        asyncio.run(test_orders_page())
    except KeyboardInterrupt:
        print("\n\n👋 测试结束！")
    except Exception as e:
        print(f"\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
