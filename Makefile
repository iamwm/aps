# APS Makefile
# 提供常用的开发命令

.PHONY: help install install-dev test test-cov lint format clean build docs

# 默认目标
help:
	@echo "APS 开发命令:"
	@echo "  install     安装生产依赖"
	@echo "  install-dev 安装开发依赖"
	@echo "  test        运行测试"
	@echo "  test-cov    运行测试并生成覆盖率报告"
	@echo "  lint        代码检查"
	@echo "  format      代码格式化"
	@echo "  clean       清理临时文件"
	@echo "  build       构建包"
	@echo "  docs        生成文档"

# 安装依赖
install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt
	pre-commit install

# 测试
test:
	pytest

test-cov:
	pytest --cov=aps --cov-report=html --cov-report=term

# 代码质量
lint:
	flake8 src/ tests/
	mypy src/

format:
	black src/ tests/
	isort src/ tests/

# 清理
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/
	rm -rf dist/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/

# 构建
build: clean
	python setup.py sdist bdist_wheel

# 文档
docs:
	cd docs && make html

# 运行APS
run:
	python -m aps.cli run

# 初始化项目
init:
	python -m aps.cli init
