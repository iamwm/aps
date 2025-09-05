"""
APS命令行接口

提供APS系统的命令行工具。
"""

import asyncio
import sys
from pathlib import Path
from typing import Optional

import click
from loguru import logger

from .core import APS, Config
from .exceptions import APSError


@click.group()
@click.version_option(version="0.1.0", prog_name="APS")
@click.option("--debug", is_flag=True, help="启用调试模式")
@click.option("--config", type=click.Path(exists=True), help="配置文件路径")
@click.pass_context
def cli(ctx, debug: bool, config: Optional[str]):
    """
    APS (Advanced Python System) - 高级Python系统

    一个现代化的Python开发框架，提供高效、可扩展的解决方案。
    """
    # 确保ctx.obj存在
    ctx.ensure_object(dict)

    # 加载配置
    try:
        if config:
            app_config = Config.from_file(config)
        else:
            app_config = Config.from_env()

        if debug:
            app_config.debug = True
            app_config.log_level = "DEBUG"

        ctx.obj["config"] = app_config

    except Exception as e:
        click.echo(f"配置加载失败: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--host", default="localhost", help="服务器主机")
@click.option("--port", default=8000, help="服务器端口")
@click.pass_context
def run(ctx, host: str, port: int):
    """启动APS服务器"""
    config = ctx.obj["config"]
    config.host = host
    config.port = port

    click.echo(f"启动APS服务器...")
    click.echo(f"主机: {host}")
    click.echo(f"端口: {port}")
    click.echo(f"调试模式: {config.debug}")

    try:
        # 创建APS实例
        aps = APS(config)

        # 运行服务器
        asyncio.run(_run_server(aps))

    except KeyboardInterrupt:
        click.echo("\n服务器已停止")
    except Exception as e:
        click.echo(f"服务器启动失败: {e}", err=True)
        sys.exit(1)


async def _run_server(aps: APS):
    """运行APS服务器"""
    try:
        # 初始化APS系统
        await aps.initialize()

        # 这里可以添加实际的服务器启动逻辑
        logger.info("APS服务器正在运行...")

        # 保持服务器运行
        while True:
            await asyncio.sleep(1)

    except Exception as e:
        logger.error(f"服务器运行错误: {e}")
        raise
    finally:
        # 关闭APS系统
        await aps.shutdown()


@cli.command()
@click.pass_context
def init(ctx):
    """初始化APS项目"""
    config = ctx.obj["config"]

    click.echo("初始化APS项目...")

    # 创建项目目录结构
    project_dirs = ["src/aps", "tests", "docs", "config", "logs"]

    for dir_path in project_dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        click.echo(f"创建目录: {dir_path}")

    # 创建默认配置文件
    config_file = Path("config/default.json")
    config_file.parent.mkdir(parents=True, exist_ok=True)
    config.save_to_file(config_file)
    click.echo(f"创建配置文件: {config_file}")

    click.echo("APS项目初始化完成！")


@cli.command()
@click.pass_context
def status(ctx):
    """显示APS系统状态"""
    config = ctx.obj["config"]

    click.echo("APS系统状态:")
    click.echo(f"  应用名称: {config.app_name}")
    click.echo(f"  版本: {config.version}")
    click.echo(f"  调试模式: {config.debug}")
    click.echo(f"  日志级别: {config.log_level}")
    click.echo(f"  主机: {config.host}")
    click.echo(f"  端口: {config.port}")
    click.echo(f"  缓存启用: {config.cache_enabled}")


@cli.command()
@click.argument("message")
@click.pass_context
def test(ctx, message: str):
    """测试APS系统"""
    config = ctx.obj["config"]

    click.echo(f"测试消息: {message}")

    try:
        # 创建APS实例进行测试
        aps = APS(config)
        click.echo(f"APS实例创建成功: {aps}")

        # 这里可以添加更多测试逻辑

    except Exception as e:
        click.echo(f"测试失败: {e}", err=True)
        sys.exit(1)


@cli.group()
@click.pass_context
def scheduling(ctx):
    """生产排程系统管理"""
    pass


@scheduling.command()
@click.option("--host", default="localhost", help="服务器主机")
@click.option("--port", default=8000, help="服务器端口")
@click.option("--demo", is_flag=True, help="加载演示数据")
@click.pass_context
def run(ctx, host: str, port: int, demo: bool):
    """启动生产排程Web服务"""
    config = ctx.obj["config"]
    config.host = host
    config.port = port

    click.echo("启动生产排程Web服务...")
    click.echo(f"主机: {host}")
    click.echo(f"端口: {port}")
    click.echo(f"演示模式: {demo}")

    try:
        # 导入排程相关模块
        from .scheduling.api import SchedulingAPI
        from .scheduling.demo_data import DemoDataGenerator
        from .scheduling.scheduler import ProductionScheduler
        from .scheduling.web_ui import SchedulingWebUI

        # 创建API和Web界面
        api = SchedulingAPI()
        web_ui = SchedulingWebUI(api)

        # 如果启用演示模式，加载演示数据
        if demo:
            click.echo("加载演示数据...")
            generator = DemoDataGenerator()
            demo_plan = generator.generate_production_plan()
            api.production_plan = demo_plan
            # 重新创建排程器，使用新的演示数据
            api.scheduler = ProductionScheduler(demo_plan)
            click.echo(f"已加载 {len(demo_plan.orders)} 个订单")
            click.echo(f"已加载 {len(demo_plan.equipment)} 台设备")
            click.echo(f"已加载 {len(demo_plan.products)} 个产品")

        # 启动Web服务
        import uvicorn

        click.echo(f"\nWeb服务启动中...")
        click.echo(f"访问地址: http://{host}:{port}")
        click.echo(f"API文档: http://{host}:{port}/docs")
        click.echo(f"按 Ctrl+C 停止服务")

        uvicorn.run(web_ui.get_app(), host=host, port=port)

    except ImportError as e:
        click.echo(f"缺少依赖: {e}", err=True)
        click.echo("请安装: pip install fastapi uvicorn", err=True)
        sys.exit(1)
    except KeyboardInterrupt:
        click.echo("\n服务已停止")
    except Exception as e:
        click.echo(f"启动失败: {e}", err=True)
        sys.exit(1)


@scheduling.command()
@click.pass_context
def demo(ctx):
    """运行生产排程演示"""
    config = ctx.obj["config"]

    click.echo("运行生产排程演示...")

    try:
        # 运行演示程序
        import asyncio

        from .scheduling import ProductionScheduler
        from .scheduling.demo_data import DemoDataGenerator

        async def run_demo():
            # 生成演示数据
            generator = DemoDataGenerator()
            plan = generator.generate_production_plan()

            click.echo(f"生成了 {len(plan.products)} 个产品")
            click.echo(f"生成了 {len(plan.equipment)} 台设备")
            click.echo(f"生成了 {len(plan.orders)} 个订单")

            # 创建排程
            scheduler = ProductionScheduler(plan)
            schedule = await scheduler.create_schedule(
                name="演示排程", strategy="priority"
            )

            click.echo(f"创建排程计划: {schedule.name}")
            click.echo(f"包含 {len(schedule.tasks)} 个任务")
            click.echo(f"预计完成时间: {schedule.end_date}")
            click.echo(f"排程效率: {schedule.efficiency:.2%}")

            # 显示前几个任务
            click.echo("\n前5个任务:")
            for i, task in enumerate(schedule.tasks[:5], 1):
                order = plan.get_order_by_id(task.order_id)
                product = plan.get_product_by_id(task.product_id)
                equipment = plan.get_equipment_by_id(task.equipment_id)

                click.echo(f"  {i}. 订单: {order.order_number if order else 'N/A'}")
                click.echo(f"     产品: {product.name if product else 'N/A'}")
                click.echo(f"     设备: {equipment.name if equipment else 'N/A'}")
                click.echo(f"     数量: {task.quantity}")
                click.echo(f"     优先级: {task.priority}")
                click.echo()

        asyncio.run(run_demo())
        click.echo("演示完成!")

    except Exception as e:
        click.echo(f"演示失败: {e}", err=True)
        sys.exit(1)


def main():
    """主入口函数"""
    try:
        cli()
    except APSError as e:
        click.echo(f"APS错误: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"未知错误: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
