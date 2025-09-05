#!/usr/bin/env python3
"""
APS基础使用示例

演示如何使用APS系统的基本功能。
"""

import asyncio
import sys
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from aps import APS
from aps.core import Config
from aps.exceptions import APSError


async def main():
    """主函数"""
    print("=== APS基础使用示例 ===\n")
    
    try:
        # 1. 创建配置
        print("1. 创建配置...")
        config = Config(
            app_name="APS示例应用",
            version="1.0.0",
            debug=True,
            log_level="INFO",
            host="localhost",
            port=8080,
            cache_enabled=True,
            cache_ttl=1800
        )
        print(f"   配置创建成功: {config}")
        
        # 2. 创建APS实例
        print("\n2. 创建APS实例...")
        aps = APS(config)
        print(f"   APS实例创建成功: {aps}")
        
        # 3. 初始化系统
        print("\n3. 初始化APS系统...")
        await aps.initialize()
        print("   APS系统初始化完成")
        
        # 4. 添加自定义组件
        print("\n4. 添加自定义组件...")
        user_service = {
            "name": "用户服务",
            "version": "1.0.0",
            "status": "active",
            "users": ["alice", "bob", "charlie"]
        }
        aps.add_component("user_service", user_service)
        print("   用户服务组件已添加")
        
        cache_service = {
            "name": "缓存服务",
            "type": "redis",
            "status": "connected",
            "hit_rate": 0.95
        }
        aps.add_component("cache_service", cache_service)
        print("   缓存服务组件已添加")
        
        # 5. 获取和使用组件
        print("\n5. 获取和使用组件...")
        user_svc = aps.get_component("user_service")
        print(f"   用户服务: {user_svc['name']} v{user_svc['version']}")
        print(f"   用户列表: {user_svc['users']}")
        
        cache_svc = aps.get_component("cache_service")
        print(f"   缓存服务: {cache_svc['name']} ({cache_svc['type']})")
        print(f"   命中率: {cache_svc['hit_rate'] * 100:.1f}%")
        
        # 6. 显示系统状态
        print("\n6. 系统状态:")
        print(f"   系统已初始化: {aps.is_initialized}")
        print(f"   组件数量: {len(aps._components)}")
        print(f"   配置信息: {config.app_name} v{config.version}")
        
        # 7. 模拟一些工作
        print("\n7. 模拟系统工作...")
        for i in range(3):
            print(f"   处理任务 {i+1}/3...")
            await asyncio.sleep(0.5)
        print("   所有任务处理完成")
        
        # 8. 关闭系统
        print("\n8. 关闭APS系统...")
        await aps.shutdown()
        print("   APS系统已安全关闭")
        
        print("\n=== 示例执行完成 ===")
        
    except APSError as e:
        print(f"APS错误: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"未知错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
