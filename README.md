# APS (Advanced Python System)

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

高级Python系统 - 一个现代化的Python开发框架，提供高效、可扩展的解决方案。

## 特性

- 🚀 **高性能**: 基于异步编程模型，提供出色的性能表现
- 🔧 **可配置**: 灵活的配置系统，支持环境变量和配置文件
- 📝 **日志系统**: 强大的日志管理，支持多种输出格式
- 🛠️ **CLI工具**: 完整的命令行接口，简化开发和部署
- 🧪 **测试友好**: 内置测试框架支持，便于单元测试和集成测试
- 📦 **模块化**: 组件化设计，易于扩展和维护
- 🏭 **生产排程**: 智能生产任务调度系统，支持多种排程策略
- 🌐 **Web界面**: 现代化的Web管理界面，支持实时监控
- 🔄 **优化算法**: 内置遗传算法和约束规划优化器
- 📊 **数据分析**: 完整的统计分析和报表功能

## 快速开始

### 安装

```bash
# 克隆项目
git clone https://github.com/yourusername/aps.git
cd aps

# 安装依赖
pip install -r requirements.txt

# 开发模式安装
pip install -e .
```

### 基本使用

```python
import asyncio
from aps import APS, Config

async def main():
    # 创建配置
    config = Config(
        app_name="My App",
        debug=True,
        log_level="DEBUG"
    )
    
    # 创建APS实例
    aps = APS(config)
    
    # 初始化系统
    await aps.initialize()
    
    # 添加自定义组件
    aps.add_component("my_component", {"data": "example"})
    
    # 获取组件
    component = aps.get_component("my_component")
    print(component)
    
    # 关闭系统
    await aps.shutdown()

# 运行
asyncio.run(main())
```

### 生产排程系统

```python
import asyncio
from aps.scheduling import (
    ProductionScheduler, ScheduleOptimizer,
    Order, Product, Equipment, Priority
)
from aps.scheduling.demo_data import DemoDataGenerator

async def main():
    # 生成演示数据
    generator = DemoDataGenerator()
    plan = generator.generate_production_plan()
    
    # 创建排程器
    scheduler = ProductionScheduler(plan)
    
    # 创建排程计划
    schedule = await scheduler.create_schedule(
        name="生产排程",
        strategy="priority",  # 按优先级排程
        start_date=datetime.now()
    )
    
    print(f"排程计划: {schedule.name}")
    print(f"任务数量: {len(schedule.tasks)}")
    print(f"预计完成时间: {schedule.end_date}")
    print(f"排程效率: {schedule.efficiency:.2%}")
    
    # 优化排程
    optimizer = ScheduleOptimizer()
    optimized_schedule = await scheduler.optimize_schedule(schedule)
    
    print(f"优化后效率: {optimized_schedule.efficiency:.2%}")

# 运行
asyncio.run(main())
```

### 命令行工具

```bash
# 显示帮助
aps --help

# 启动服务器
aps run --host 0.0.0.0 --port 8080

# 初始化项目
aps init

# 显示系统状态
aps status

# 测试系统
aps test "Hello APS"

# 生产排程系统
aps scheduling --help

# 运行排程演示
aps scheduling demo

# 启动排程Web服务
aps scheduling run --demo
```

## 配置

APS支持多种配置方式：

### 环境变量

```bash
export APS_APP_NAME="My Application"
export APS_DEBUG=true
export APS_LOG_LEVEL=DEBUG
export APS_HOST=0.0.0.0
export APS_PORT=8080
```

### 配置文件

创建 `config.json` 文件：

```json
{
  "app_name": "My Application",
  "version": "1.0.0",
  "debug": true,
  "log_level": "INFO",
  "host": "localhost",
  "port": 8000,
  "cache_enabled": true,
  "cache_ttl": 3600
}
```

### 代码配置

```python
from aps.core import Config

config = Config(
    app_name="My App",
    debug=True,
    log_level="DEBUG",
    host="0.0.0.0",
    port=8080
)
```

## 项目结构

```
aps/
├── src/
│   └── aps/
│       ├── __init__.py
│       ├── cli.py              # 命令行接口
│       ├── exceptions.py       # 异常定义
│       ├── core/               # 核心模块
│       │   ├── __init__.py
│       │   ├── aps.py          # 核心类
│       │   ├── config.py       # 配置管理
│       │   └── logger.py       # 日志管理
│       └── scheduling/         # 生产排程模块
│           ├── __init__.py
│           ├── models.py       # 数据模型
│           ├── scheduler.py    # 排程算法
│           ├── optimizer.py    # 优化算法
│           ├── api.py          # REST API
│           ├── web_ui.py       # Web界面
│           └── demo_data.py    # 演示数据
├── tests/                      # 测试文件
├── examples/                   # 示例代码
├── docs/                       # 文档
├── requirements.txt            # 生产依赖
├── requirements-dev.txt        # 开发依赖
├── setup.py                   # 安装脚本
├── pyproject.toml             # 项目配置
└── README.md                  # 项目说明
```

## 开发

### 设置开发环境

```bash
# 安装开发依赖
pip install -r requirements-dev.txt

# 安装pre-commit钩子
pre-commit install

# 运行测试
pytest

# 代码格式化
black src/ tests/

# 代码检查
flake8 src/ tests/

# 类型检查
mypy src/
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_aps.py

# 生成覆盖率报告
pytest --cov=aps --cov-report=html
```

## 贡献

欢迎贡献代码！请遵循以下步骤：

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系方式

- 作者: Your Name
- 邮箱: your.email@example.com
- 项目链接: [https://github.com/yourusername/aps](https://github.com/yourusername/aps)

## 更新日志

### v0.1.0 (2024-01-01)
- 初始版本发布
- 基础APS框架
- 配置管理系统
- 日志系统
- CLI工具
- 基础测试框架
