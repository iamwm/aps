"""
生产排程Web管理界面

提供基于HTML/CSS/JavaScript的Web管理界面。
"""

import os
from pathlib import Path
from typing import Any, Dict

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .api import SchedulingAPI
from .demo_data import DemoDataGenerator


class SchedulingWebUI:
    """生产排程Web界面"""

    def __init__(self, api: SchedulingAPI):
        self.api = api
        self.app = api.get_app()
        self.templates = None
        self.static_path = None

        # 设置模板和静态文件路径
        self._setup_paths()
        self._register_web_routes()

    def _setup_paths(self):
        """设置模板和静态文件路径"""
        # 获取当前文件所在目录
        current_dir = Path(__file__).parent
        templates_dir = current_dir / "templates"
        static_dir = current_dir / "static"

        # 创建目录（如果不存在）
        templates_dir.mkdir(exist_ok=True)
        static_dir.mkdir(exist_ok=True)

        # 设置Jinja2模板
        self.templates = Jinja2Templates(directory=str(templates_dir))

        # 挂载静态文件
        self.app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

        # 创建默认的HTML模板和静态文件
        self._create_default_templates()
        self._create_default_static_files()

    def _create_default_templates(self):
        """创建默认的HTML模板"""
        templates_dir = Path(__file__).parent / "templates"

        # 基础模板
        base_html = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}APS生产排程系统{% endblock %}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.7.2/font/bootstrap-icons.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.css" rel="stylesheet">
    <link href="/static/css/style.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container">
            <a class="navbar-brand" href="/">
                <i class="bi bi-gear-fill"></i> APS生产排程系统
            </a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav me-auto">
                    <li class="nav-item">
                        <a class="nav-link" href="/dashboard">
                            <i class="bi bi-speedometer2"></i> 仪表板
                        </a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/orders">
                            <i class="bi bi-file-text"></i> 订单管理
                        </a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/equipment">
                            <i class="bi bi-gear"></i> 设备管理
                        </a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/schedules">
                            <i class="bi bi-calendar3"></i> 排程管理
                        </a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/reports">
                            <i class="bi bi-graph-up"></i> 报表分析
                        </a>
                    </li>
                </ul>
                <ul class="navbar-nav">
                    <li class="nav-item dropdown">
                        <a class="nav-link dropdown-toggle" href="#" id="navbarDropdown" role="button" data-bs-toggle="dropdown">
                            <i class="bi bi-person-circle"></i> 系统
                        </a>
                        <ul class="dropdown-menu">
                            <li><a class="dropdown-item" href="/settings">系统设置</a></li>
                            <li><a class="dropdown-item" href="/help">帮助文档</a></li>
                            <li><hr class="dropdown-divider"></li>
                            <li><a class="dropdown-item" href="#" onclick="loadDemoData()">加载演示数据</a></li>
                        </ul>
                    </li>
                </ul>
            </div>
        </div>
    </nav>

    <div class="container-fluid mt-4">
        {% block content %}{% endblock %}
    </div>

    <!-- 模态框 -->
    <div class="modal fade" id="commonModal" tabindex="-1">
        <div class="modal-dialog modal-lg">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title" id="modalTitle">标题</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body" id="modalBody">
                    <!-- 动态内容 -->
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">关闭</button>
                    <button type="button" class="btn btn-primary" id="modalSave">保存</button>
                </div>
            </div>
        </div>
    </div>

    <!-- 加载提示 -->
    <div class="toast-container position-fixed bottom-0 end-0 p-3">
        <div id="loadingToast" class="toast" role="alert">
            <div class="toast-header">
                <i class="bi bi-hourglass-split text-primary me-2"></i>
                <strong class="me-auto">系统提示</strong>
            </div>
            <div class="toast-body">
                正在处理请求，请稍候...
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>
    <script src="/static/js/app.js"></script>
    {% block scripts %}{% endblock %}
</body>
</html>
        """

        # 主页面模板
        index_html = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>APS生产排程系统</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.7.2/font/bootstrap-icons.css" rel="stylesheet">
    <link href="/static/css/style.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container">
            <a class="navbar-brand" href="/">
                <i class="bi bi-gear-fill"></i> APS生产排程系统
            </a>
            <div class="navbar-nav ms-auto">
                <a class="nav-link" href="/dashboard">仪表板</a>
                <a class="nav-link" href="/orders">订单管理</a>
                <a class="nav-link" href="/equipment">设备管理</a>
                <a class="nav-link" href="/schedules">排程管理</a>
                <a class="nav-link" href="/reports">报表分析</a>
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        <div class="row">
            <div class="col-12">
                <h1 class="mb-4">
                    <i class="bi bi-house-door"></i> 系统概览
                </h1>
            </div>
        </div>

        <!-- 统计卡片 -->
        <div class="row mb-4">
            <div class="col-md-3">
                <div class="card text-white bg-primary">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h4 class="card-title">{{ stats.total_orders }}</h4>
                                <p class="card-text">总订单数</p>
                            </div>
                            <div class="align-self-center">
                                <i class="bi bi-file-text fs-1"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-white bg-success">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h4 class="card-title">{{ stats.total_equipment }}</h4>
                                <p class="card-text">设备总数</p>
                            </div>
                            <div class="align-self-center">
                                <i class="bi bi-gear fs-1"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-white bg-warning">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h4 class="card-title">{{ stats.pending_orders }}</h4>
                                <p class="card-text">待处理订单</p>
                            </div>
                            <div class="align-self-center">
                                <i class="bi bi-clock fs-1"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-white bg-info">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h4 class="card-title">{{ stats.active_equipment }}</h4>
                                <p class="card-text">运行设备</p>
                            </div>
                            <div class="align-self-center">
                                <i class="bi bi-play-circle fs-1"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- 快速操作 -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5 class="mb-0">快速操作</h5>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-3">
                                <button class="btn btn-primary w-100 mb-2" onclick="createSchedule()">
                                    <i class="bi bi-plus-circle"></i> 创建排程
                                </button>
                            </div>
                            <div class="col-md-3">
                                <button class="btn btn-success w-100 mb-2" onclick="addOrder()">
                                    <i class="bi bi-file-plus"></i> 添加订单
                                </button>
                            </div>
                            <div class="col-md-3">
                                <button class="btn btn-warning w-100 mb-2" onclick="optimizeSchedule()">
                                    <i class="bi bi-arrow-repeat"></i> 优化排程
                                </button>
                            </div>
                            <div class="col-md-3">
                                <button class="btn btn-info w-100 mb-2" onclick="generateReport()">
                                    <i class="bi bi-graph-up"></i> 生成报表
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- 最近活动 -->
        <div class="row">
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header">
                        <h5 class="mb-0">最近订单</h5>
                    </div>
                    <div class="card-body">
                        <div class="table-responsive">
                            <table class="table table-sm">
                                <thead>
                                    <tr>
                                        <th>订单号</th>
                                        <th>客户</th>
                                        <th>状态</th>
                                        <th>交期</th>
                                    </tr>
                                </thead>
                                <tbody id="recent-orders">
                                    <!-- 动态加载 -->
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header">
                        <h5 class="mb-0">设备状态</h5>
                    </div>
                    <div class="card-body">
                        <div class="table-responsive">
                            <table class="table table-sm">
                                <thead>
                                    <tr>
                                        <th>设备名称</th>
                                        <th>状态</th>
                                        <th>利用率</th>
                                    </tr>
                                </thead>
                                <tbody id="equipment-status">
                                    <!-- 动态加载 -->
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="/static/js/app.js"></script>
</body>
</html>
        """

        # 写入基础模板
        with open(templates_dir / "base.html", "w", encoding="utf-8") as f:
            f.write(base_html)

        # 写入主页面模板
        with open(templates_dir / "index.html", "w", encoding="utf-8") as f:
            f.write(index_html)

        # 创建其他页面模板
        self._create_page_templates(templates_dir)

    def _create_page_templates(self, templates_dir):
        """创建各个功能页面的模板"""

        # 仪表板页面
        dashboard_html = """
{% extends "base.html" %}

{% block title %}仪表板 - APS生产排程系统{% endblock %}

{% block content %}
<div class="row">
    <div class="col-12">
        <h1 class="mb-4">
            <i class="bi bi-speedometer2"></i> 系统仪表板
        </h1>
    </div>
</div>

<!-- 统计卡片 -->
<div class="row mb-4">
    <div class="col-md-3">
        <div class="card text-white bg-primary">
            <div class="card-body">
                <div class="d-flex justify-content-between">
                    <div>
                        <h4 class="card-title" id="totalOrders">0</h4>
                        <p class="card-text">总订单数</p>
                    </div>
                    <div class="align-self-center">
                        <i class="bi bi-file-text fs-1"></i>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card text-white bg-success">
            <div class="card-body">
                <div class="d-flex justify-content-between">
                    <div>
                        <h4 class="card-title" id="totalEquipment">0</h4>
                        <p class="card-text">设备总数</p>
                    </div>
                    <div class="align-self-center">
                        <i class="bi bi-gear fs-1"></i>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card text-white bg-warning">
            <div class="card-body">
                <div class="d-flex justify-content-between">
                    <div>
                        <h4 class="card-title" id="pendingOrders">0</h4>
                        <p class="card-text">待处理订单</p>
                    </div>
                    <div class="align-self-center">
                        <i class="bi bi-clock fs-1"></i>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card text-white bg-info">
            <div class="card-body">
                <div class="d-flex justify-content-between">
                    <div>
                        <h4 class="card-title" id="activeEquipment">0</h4>
                        <p class="card-text">运行设备</p>
                    </div>
                    <div class="align-self-center">
                        <i class="bi bi-play-circle fs-1"></i>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<!-- 图表区域 -->
<div class="row mb-4">
    <div class="col-md-6">
        <div class="card">
            <div class="card-header">
                <h5 class="mb-0">设备利用率</h5>
            </div>
            <div class="card-body">
                <canvas id="equipmentUtilizationChart"></canvas>
            </div>
        </div>
    </div>
    <div class="col-md-6">
        <div class="card">
            <div class="card-header">
                <h5 class="mb-0">订单状态分布</h5>
            </div>
            <div class="card-body">
                <canvas id="orderStatusChart"></canvas>
            </div>
        </div>
    </div>
</div>

<!-- 最近活动 -->
<div class="row">
    <div class="col-md-6">
        <div class="card">
            <div class="card-header">
                <h5 class="mb-0">最近订单</h5>
            </div>
            <div class="card-body">
                <div class="table-responsive">
                    <table class="table table-sm">
                        <thead>
                            <tr>
                                <th>订单号</th>
                                <th>客户</th>
                                <th>状态</th>
                                <th>交期</th>
                            </tr>
                        </thead>
                        <tbody id="recentOrders">
                            <!-- 动态加载 -->
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
    <div class="col-md-6">
        <div class="card">
            <div class="card-header">
                <h5 class="mb-0">设备状态</h5>
            </div>
            <div class="card-body">
                <div class="table-responsive">
                    <table class="table table-sm">
                        <thead>
                            <tr>
                                <th>设备名称</th>
                                <th>状态</th>
                                <th>利用率</th>
                            </tr>
                        </thead>
                        <tbody id="equipmentStatus">
                            <!-- 动态加载 -->
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}

{% block scripts %}
<script>
document.addEventListener('DOMContentLoaded', function() {
    loadDashboardData();
    loadCharts();
    
    // 每30秒刷新数据
    setInterval(function() {
        loadDashboardData();
    }, 30000);
});

async function loadDashboardData() {
    try {
        const response = await fetch('/api/statistics');
        const stats = await response.json();
        
        document.getElementById('totalOrders').textContent = stats.total_orders || 0;
        document.getElementById('totalEquipment').textContent = stats.total_equipment || 0;
        document.getElementById('pendingOrders').textContent = stats.pending_orders || 0;
        document.getElementById('active_equipment').textContent = stats.active_equipment || 0;
        
        loadRecentOrders();
        loadEquipmentStatus();
    } catch (error) {
        console.error('加载仪表板数据失败:', error);
    }
}

function loadCharts() {
    // 设备利用率图表
    const ctx1 = document.getElementById('equipmentUtilizationChart').getContext('2d');
    new Chart(ctx1, {
        type: 'doughnut',
        data: {
            labels: ['运行中', '空闲', '维护中', '故障'],
            datasets: [{
                data: [60, 25, 10, 5],
                backgroundColor: ['#28a745', '#6c757d', '#ffc107', '#dc3545']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });
    
    // 订单状态图表
    const ctx2 = document.getElementById('orderStatusChart').getContext('2d');
    new Chart(ctx2, {
        type: 'bar',
        data: {
            labels: ['待处理', '已确认', '生产中', '已完成'],
            datasets: [{
                label: '订单数量',
                data: [12, 8, 15, 25],
                backgroundColor: ['#ffc107', '#17a2b8', '#28a745', '#6c757d']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}
</script>
{% endblock %}
        """

        # 订单管理页面
        orders_html = """
{% extends "base.html" %}

{% block title %}订单管理 - APS生产排程系统{% endblock %}

{% block content %}
<div class="row">
    <div class="col-12">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h1><i class="bi bi-file-text"></i> 订单管理</h1>
            <button class="btn btn-primary" onclick="showCreateOrderModal()">
                <i class="bi bi-plus-circle"></i> 新建订单
            </button>
        </div>
    </div>
</div>

<!-- 筛选和搜索 -->
<div class="row mb-4">
    <div class="col-md-3">
        <select class="form-select" id="statusFilter" onchange="filterOrders()">
            <option value="">全部状态</option>
            <option value="pending">待处理</option>
            <option value="confirmed">已确认</option>
            <option value="in_production">生产中</option>
            <option value="completed">已完成</option>
            <option value="cancelled">已取消</option>
        </select>
    </div>
    <div class="col-md-3">
        <select class="form-select" id="priorityFilter" onchange="filterOrders()">
            <option value="">全部优先级</option>
            <option value="urgent">紧急</option>
            <option value="high">高</option>
            <option value="normal">普通</option>
            <option value="low">低</option>
        </select>
    </div>
    <div class="col-md-4">
        <input type="text" class="form-control" id="searchInput" placeholder="搜索订单号或客户名称" onkeyup="filterOrders()">
    </div>
    <div class="col-md-2">
        <button class="btn btn-outline-secondary w-100" onclick="resetFilters()">
            <i class="bi bi-arrow-clockwise"></i> 重置
        </button>
    </div>
</div>

<!-- 订单列表 -->
<div class="row">
    <div class="col-12">
        <div class="card">
            <div class="card-body">
                <div class="table-responsive">
                    <table class="table table-hover">
                        <thead>
                            <tr>
                                <th>订单号</th>
                                <th>客户名称</th>
                                <th>产品</th>
                                <th>数量</th>
                                <th>优先级</th>
                                <th>交期</th>
                                <th>状态</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="ordersTable">
                            <!-- 动态加载 -->
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}

{% block scripts %}
<script>
document.addEventListener('DOMContentLoaded', function() {
    loadOrders();
});

async function loadOrders() {
    try {
        const response = await fetch('/api/orders');
        const orders = await response.json();
        displayOrders(orders);
    } catch (error) {
        console.error('加载订单失败:', error);
        showToast('加载订单失败', 'error');
    }
}

function displayOrders(orders) {
    const tbody = document.getElementById('ordersTable');
    tbody.innerHTML = '';
    
    orders.forEach(order => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${order.order_number}</td>
            <td>${order.customer_name}</td>
            <td>${order.product_id.substring(0, 8)}...</td>
            <td>${order.quantity}</td>
            <td><span class="badge bg-${getPriorityColor(order.priority)}">${getPriorityText(order.priority)}</span></td>
            <td>${formatDate(order.due_date)}</td>
            <td><span class="badge bg-${getStatusColor(order.status)}">${getStatusText(order.status)}</span></td>
            <td>
                <button class="btn btn-sm btn-outline-primary" onclick="editOrder('${order.id}')">
                    <i class="bi bi-pencil"></i>
                </button>
                <button class="btn btn-sm btn-outline-danger" onclick="deleteOrder('${order.id}')">
                    <i class="bi bi-trash"></i>
                </button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function showCreateOrderModal() {
    const modal = new bootstrap.Modal(document.getElementById('commonModal'));
    document.getElementById('modalTitle').textContent = '新建订单';
    document.getElementById('modalBody').innerHTML = `
        <form id="orderForm">
            <div class="mb-3">
                <label class="form-label">订单号</label>
                <input type="text" class="form-control" name="order_number" required>
            </div>
            <div class="mb-3">
                <label class="form-label">客户名称</label>
                <input type="text" class="form-control" name="customer_name" required>
            </div>
            <div class="mb-3">
                <label class="form-label">产品</label>
                <select class="form-select" name="product_id" required>
                    <option value="">请选择产品</option>
                    <!-- 动态加载产品选项 -->
                </select>
            </div>
            <div class="mb-3">
                <label class="form-label">数量</label>
                <input type="number" class="form-control" name="quantity" min="1" required>
            </div>
            <div class="mb-3">
                <label class="form-label">优先级</label>
                <select class="form-select" name="priority">
                    <option value="normal">普通</option>
                    <option value="high">高</option>
                    <option value="urgent">紧急</option>
                    <option value="low">低</option>
                </select>
            </div>
            <div class="mb-3">
                <label class="form-label">交期</label>
                <input type="datetime-local" class="form-control" name="due_date" required>
            </div>
            <div class="mb-3">
                <label class="form-label">备注</label>
                <textarea class="form-control" name="notes" rows="3"></textarea>
            </div>
        </form>
    `;
    
    // 加载产品选项
    loadProductOptions();
    
    // 设置保存按钮事件
    document.getElementById('modalSave').onclick = saveOrder;
    
    modal.show();
}

async function loadProductOptions() {
    try {
        const response = await fetch('/api/products');
        const products = await response.json();
        const select = document.querySelector('select[name="product_id"]');
        
        products.forEach(product => {
            const option = document.createElement('option');
            option.value = product.id;
            option.textContent = product.name;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('加载产品失败:', error);
    }
}

async function saveOrder() {
    const form = document.getElementById('orderForm');
    const formData = new FormData(form);
    const orderData = Object.fromEntries(formData);
    
    try {
        const response = await fetch('/api/orders', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(orderData)
        });
        
        if (response.ok) {
            showToast('订单创建成功', 'success');
            bootstrap.Modal.getInstance(document.getElementById('commonModal')).hide();
            loadOrders();
        } else {
            throw new Error('创建订单失败');
        }
    } catch (error) {
        console.error('保存订单失败:', error);
        showToast('保存订单失败', 'error');
    }
}

function filterOrders() {
    // 实现订单筛选逻辑
    console.log('筛选订单');
}

function resetFilters() {
    document.getElementById('statusFilter').value = '';
    document.getElementById('priorityFilter').value = '';
    document.getElementById('searchInput').value = '';
    loadOrders();
}

async function editOrder(orderId) {
    try {
        // 获取订单信息
        const response = await fetch(`/api/orders/${orderId}`);
        const order = await response.json();
        
        const modal = new bootstrap.Modal(document.getElementById('commonModal'));
        document.getElementById('modalTitle').textContent = '编辑订单';
        document.getElementById('modalBody').innerHTML = `
            <form id="orderForm">
                <div class="mb-3">
                    <label class="form-label">订单号</label>
                    <input type="text" class="form-control" name="order_number" value="${order.order_number}" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">客户名称</label>
                    <input type="text" class="form-control" name="customer_name" value="${order.customer_name}" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">产品</label>
                    <select class="form-select" name="product_id" required>
                        <option value="">请选择产品</option>
                        <!-- 动态加载产品选项 -->
                    </select>
                </div>
                <div class="mb-3">
                    <label class="form-label">数量</label>
                    <input type="number" class="form-control" name="quantity" value="${order.quantity}" min="1" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">优先级</label>
                    <select class="form-select" name="priority">
                        <option value="normal" ${order.priority === 'normal' ? 'selected' : ''}>普通</option>
                        <option value="high" ${order.priority === 'high' ? 'selected' : ''}>高</option>
                        <option value="urgent" ${order.priority === 'urgent' ? 'selected' : ''}>紧急</option>
                        <option value="low" ${order.priority === 'low' ? 'selected' : ''}>低</option>
                    </select>
                </div>
                <div class="mb-3">
                    <label class="form-label">交期</label>
                    <input type="datetime-local" class="form-control" name="due_date" value="${formatDateTimeForInput(order.due_date)}" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">备注</label>
                    <textarea class="form-control" name="notes" rows="3">${order.notes || ''}</textarea>
                </div>
            </form>
        `;
        
        // 加载产品选项
        await loadProductOptions();
        
        // 设置选中的产品
        const productSelect = document.querySelector('select[name="product_id"]');
        productSelect.value = order.product_id;
        
        // 设置保存按钮事件
        document.getElementById('modalSave').onclick = () => updateOrder(orderId);
        
        modal.show();
    } catch (error) {
        console.error('加载订单信息失败:', error);
        showToast('加载订单信息失败', 'error');
    }
}

async function updateOrder(orderId) {
    const form = document.getElementById('orderForm');
    const formData = new FormData(form);
    const orderData = Object.fromEntries(formData);
    
    try {
        const response = await fetch(`/orders/${orderId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(orderData)
        });
        
        if (response.ok) {
            showToast('订单更新成功', 'success');
            bootstrap.Modal.getInstance(document.getElementById('commonModal')).hide();
            loadOrders();
        } else {
            throw new Error('更新订单失败');
        }
    } catch (error) {
        console.error('更新订单失败:', error);
        showToast('更新订单失败', 'error');
    }
}

async function deleteOrder(orderId) {
    if (confirm('确定要删除这个订单吗？')) {
        try {
            const response = await fetch(`/orders/${orderId}`, {
                method: 'DELETE'
            });
            
            if (response.ok) {
                showToast('订单删除成功', 'success');
                loadOrders();
            } else {
                throw new Error('删除订单失败');
            }
        } catch (error) {
            console.error('删除订单失败:', error);
            showToast('删除订单失败', 'error');
        }
    }
}

function formatDateTimeForInput(dateString) {
    const date = new Date(dateString);
    return date.toISOString().slice(0, 16);
}
</script>
{% endblock %}
        """

        # 写入页面模板
        with open(templates_dir / "dashboard.html", "w", encoding="utf-8") as f:
            f.write(dashboard_html)

        with open(templates_dir / "orders.html", "w", encoding="utf-8") as f:
            f.write(orders_html)

        # 设备管理页面
        equipment_html = """
{% extends "base.html" %}

{% block title %}设备管理 - APS生产排程系统{% endblock %}

{% block content %}
<div class="row">
    <div class="col-12">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h1><i class="bi bi-gear"></i> 设备管理</h1>
            <button class="btn btn-primary" onclick="showCreateEquipmentModal()">
                <i class="bi bi-plus-circle"></i> 添加设备
            </button>
        </div>
    </div>
</div>

<!-- 设备列表 -->
<div class="row">
    <div class="col-12">
        <div class="card">
            <div class="card-body">
                <div class="table-responsive">
                    <table class="table table-hover">
                        <thead>
                            <tr>
                                <th>设备名称</th>
                                <th>设备编码</th>
                                <th>设备类型</th>
                                <th>产能</th>
                                <th>效率</th>
                                <th>状态</th>
                                <th>位置</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="equipmentTable">
                            <!-- 动态加载 -->
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}

{% block scripts %}
<script>
document.addEventListener('DOMContentLoaded', function() {
    loadEquipment();
});

async function loadEquipment() {
    try {
        const response = await fetch('/api/equipment');
        const equipment = await response.json();
        displayEquipment(equipment);
    } catch (error) {
        console.error('加载设备失败:', error);
        showToast('加载设备失败', 'error');
    }
}

function displayEquipment(equipment) {
    const tbody = document.getElementById('equipmentTable');
    tbody.innerHTML = '';
    
    equipment.forEach(eq => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${eq.name}</td>
            <td>${eq.code}</td>
            <td>${eq.type}</td>
            <td>${eq.capacity} 件/小时</td>
            <td>${(eq.efficiency * 100).toFixed(1)}%</td>
            <td><span class="badge bg-${getEquipmentStatusColor(eq.status)}">${getEquipmentStatusText(eq.status)}</span></td>
            <td>${eq.location || '-'}</td>
            <td>
                <button class="btn btn-sm btn-outline-primary" onclick="editEquipment('${eq.id}')">
                    <i class="bi bi-pencil"></i>
                </button>
                <button class="btn btn-sm btn-outline-danger" onclick="deleteEquipment('${eq.id}')">
                    <i class="bi bi-trash"></i>
                </button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function showCreateEquipmentModal() {
    const modal = new bootstrap.Modal(document.getElementById('commonModal'));
    document.getElementById('modalTitle').textContent = '添加设备';
    document.getElementById('modalBody').innerHTML = `
        <form id="equipmentForm">
            <div class="mb-3">
                <label class="form-label">设备名称</label>
                <input type="text" class="form-control" name="name" required>
            </div>
            <div class="mb-3">
                <label class="form-label">设备编码</label>
                <input type="text" class="form-control" name="code" required>
            </div>
            <div class="mb-3">
                <label class="form-label">设备类型</label>
                <input type="text" class="form-control" name="type" required>
            </div>
            <div class="mb-3">
                <label class="form-label">产能 (件/小时)</label>
                <input type="number" class="form-control" name="capacity" min="1" step="0.1" required>
            </div>
            <div class="mb-3">
                <label class="form-label">效率系数</label>
                <input type="number" class="form-control" name="efficiency" min="0.1" max="1" step="0.1" value="1.0" required>
            </div>
            <div class="mb-3">
                <label class="form-label">设备位置</label>
                <input type="text" class="form-control" name="location">
            </div>
        </form>
    `;
    
    // 设置保存按钮事件
    document.getElementById('modalSave').onclick = saveEquipment;
    
    modal.show();
}

async function saveEquipment() {
    const form = document.getElementById('equipmentForm');
    const formData = new FormData(form);
    const equipmentData = Object.fromEntries(formData);
    
    // 转换数据类型
    equipmentData.capacity = parseFloat(equipmentData.capacity);
    equipmentData.efficiency = parseFloat(equipmentData.efficiency);
    
    try {
        const response = await fetch('/api/equipment', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(equipmentData)
        });
        
        if (response.ok) {
            showToast('设备添加成功', 'success');
            bootstrap.Modal.getInstance(document.getElementById('commonModal')).hide();
            loadEquipment();
        } else {
            throw new Error('添加设备失败');
        }
    } catch (error) {
        console.error('保存设备失败:', error);
        showToast('保存设备失败', 'error');
    }
}

async function editEquipment(equipmentId) {
    try {
        // 获取设备信息
        const response = await fetch(`/api/equipment/${equipmentId}`);
        const equipment = await response.json();
        
        const modal = new bootstrap.Modal(document.getElementById('commonModal'));
        document.getElementById('modalTitle').textContent = '编辑设备';
        document.getElementById('modalBody').innerHTML = `
            <form id="equipmentForm">
                <div class="mb-3">
                    <label class="form-label">设备名称</label>
                    <input type="text" class="form-control" name="name" value="${equipment.name}" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">设备编码</label>
                    <input type="text" class="form-control" name="code" value="${equipment.code}" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">设备类型</label>
                    <input type="text" class="form-control" name="type" value="${equipment.type}" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">产能 (件/小时)</label>
                    <input type="number" class="form-control" name="capacity" value="${equipment.capacity}" min="1" step="0.1" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">效率系数</label>
                    <input type="number" class="form-control" name="efficiency" value="${equipment.efficiency}" min="0.1" max="1" step="0.1" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">设备位置</label>
                    <input type="text" class="form-control" name="location" value="${equipment.location || ''}">
                </div>
            </form>
        `;
        
        // 设置保存按钮事件
        document.getElementById('modalSave').onclick = () => updateEquipment(equipmentId);
        
        modal.show();
    } catch (error) {
        console.error('加载设备信息失败:', error);
        showToast('加载设备信息失败', 'error');
    }
}

async function updateEquipment(equipmentId) {
    const form = document.getElementById('equipmentForm');
    const formData = new FormData(form);
    const equipmentData = Object.fromEntries(formData);
    
    // 转换数据类型
    equipmentData.capacity = parseFloat(equipmentData.capacity);
    equipmentData.efficiency = parseFloat(equipmentData.efficiency);
    
    try {
        const response = await fetch(`/equipment/${equipmentId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(equipmentData)
        });
        
        if (response.ok) {
            showToast('设备更新成功', 'success');
            bootstrap.Modal.getInstance(document.getElementById('commonModal')).hide();
            loadEquipment();
        } else {
            throw new Error('更新设备失败');
        }
    } catch (error) {
        console.error('更新设备失败:', error);
        showToast('更新设备失败', 'error');
    }
}

async function deleteEquipment(equipmentId) {
    if (confirm('确定要删除这个设备吗？')) {
        try {
            const response = await fetch(`/equipment/${equipmentId}`, {
                method: 'DELETE'
            });
            
            if (response.ok) {
                showToast('设备删除成功', 'success');
                loadEquipment();
            } else {
                throw new Error('删除设备失败');
            }
        } catch (error) {
            console.error('删除设备失败:', error);
            showToast('删除设备失败', 'error');
        }
    }
}
</script>
{% endblock %}
        """

        # 排程管理页面
        schedules_html = """
{% extends "base.html" %}

{% block title %}排程管理 - APS生产排程系统{% endblock %}

{% block content %}
<div class="row">
    <div class="col-12">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h1><i class="bi bi-calendar3"></i> 排程管理</h1>
            <button class="btn btn-primary" onclick="createSchedule()">
                <i class="bi bi-plus-circle"></i> 创建排程
            </button>
        </div>
    </div>
</div>

<!-- 排程列表 -->
<div class="row mb-4">
    <div class="col-12">
        <div class="card">
            <div class="card-header">
                <h5 class="mb-0">排程计划列表</h5>
            </div>
            <div class="card-body">
                <div class="table-responsive">
                    <table class="table table-hover">
                        <thead>
                            <tr>
                                <th>排程名称</th>
                                <th>任务数量</th>
                                <th>开始时间</th>
                                <th>结束时间</th>
                                <th>总耗时</th>
                                <th>效率</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="schedulesTable">
                            <!-- 动态加载 -->
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</div>

<!-- 排程详情 -->
<div class="row" id="scheduleDetails" style="display: none;">
    <div class="col-12">
        <div class="card">
            <div class="card-header">
                <h5 class="mb-0">排程详情</h5>
            </div>
            <div class="card-body">
                <div class="table-responsive">
                    <table class="table table-sm">
                        <thead>
                            <tr>
                                <th>任务ID</th>
                                <th>订单号</th>
                                <th>产品</th>
                                <th>设备</th>
                                <th>数量</th>
                                <th>开始时间</th>
                                <th>结束时间</th>
                                <th>状态</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="tasksTable">
                            <!-- 动态加载 -->
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}

{% block scripts %}
<script>
let currentScheduleId = null;

document.addEventListener('DOMContentLoaded', function() {
    loadSchedules();
});

async function loadSchedules() {
    try {
        const response = await fetch('/api/schedules');
        const schedules = await response.json();
        displaySchedules(schedules);
    } catch (error) {
        console.error('加载排程失败:', error);
        showToast('加载排程失败', 'error');
    }
}

function displaySchedules(schedules) {
    const tbody = document.getElementById('schedulesTable');
    tbody.innerHTML = '';
    
    schedules.forEach(schedule => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${schedule.name}</td>
            <td>${schedule.tasks ? schedule.tasks.length : 0}</td>
            <td>${schedule.start_date ? formatDateTime(schedule.start_date) : '-'}</td>
            <td>${schedule.end_date ? formatDateTime(schedule.end_date) : '-'}</td>
            <td>${schedule.total_duration ? formatDuration(schedule.total_duration) : '-'}</td>
            <td>${schedule.efficiency ? (schedule.efficiency * 100).toFixed(1) + '%' : '-'}</td>
            <td>
                <button class="btn btn-sm btn-outline-primary" onclick="viewSchedule('${schedule.id}')">
                    <i class="bi bi-eye"></i> 查看
                </button>
                <button class="btn btn-sm btn-outline-success" onclick="optimizeSchedule('${schedule.id}')">
                    <i class="bi bi-arrow-repeat"></i> 优化
                </button>
                <button class="btn btn-sm btn-outline-danger" onclick="deleteSchedule('${schedule.id}')">
                    <i class="bi bi-trash"></i> 删除
                </button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

async function viewSchedule(scheduleId) {
    try {
        const response = await fetch(`/api/schedules/${scheduleId}`);
        const schedule = await response.json();
        
        currentScheduleId = scheduleId;
        displayScheduleDetails(schedule);
        
        // 显示详情区域
        document.getElementById('scheduleDetails').style.display = 'block';
        
        // 滚动到详情区域
        document.getElementById('scheduleDetails').scrollIntoView({ behavior: 'smooth' });
        
    } catch (error) {
        console.error('加载排程详情失败:', error);
        showToast('加载排程详情失败', 'error');
    }
}

function displayScheduleDetails(schedule) {
    const tbody = document.getElementById('tasksTable');
    tbody.innerHTML = '';
    
    if (schedule.tasks && schedule.tasks.length > 0) {
        schedule.tasks.forEach(task => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${task.id.substring(0, 8)}...</td>
                <td>${task.order_id ? task.order_id.substring(0, 8) + '...' : '-'}</td>
                <td>${task.product_id ? task.product_id.substring(0, 8) + '...' : '-'}</td>
                <td>${task.equipment_id ? task.equipment_id.substring(0, 8) + '...' : '-'}</td>
                <td>${task.quantity}</td>
                <td>${task.start_time ? formatDateTime(task.start_time) : '-'}</td>
                <td>${task.end_time ? formatDateTime(task.end_time) : '-'}</td>
                <td><span class="badge bg-${getTaskStatusColor(task.status)}">${getTaskStatusText(task.status)}</span></td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="updateTaskStatus('${task.id}', 'in_progress')">
                        <i class="bi bi-play"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-success" onclick="updateTaskStatus('${task.id}', 'completed')">
                        <i class="bi bi-check"></i>
                    </button>
                </td>
            `;
            tbody.appendChild(row);
        });
    } else {
        tbody.innerHTML = '<tr><td colspan="9" class="text-center">暂无任务</td></tr>';
    }
}

async function optimizeSchedule(scheduleId) {
    if (confirm('确定要优化这个排程计划吗？')) {
        try {
            showLoadingToast();
            
            const response = await fetch(`/api/schedules/${scheduleId}/optimize`, {
                method: 'POST'
            });
            
            if (response.ok) {
                showToast('排程优化完成', 'success');
                loadSchedules();
                
                // 如果当前正在查看这个排程，刷新详情
                if (currentScheduleId === scheduleId) {
                    viewSchedule(scheduleId);
                }
            } else {
                throw new Error('优化排程失败');
            }
        } catch (error) {
            console.error('优化排程失败:', error);
            showToast('优化排程失败', 'error');
        }
    }
}

async function updateTaskStatus(taskId, status) {
    try {
        const response = await fetch(`/api/tasks/${taskId}/status`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ status: status })
        });
        
        if (response.ok) {
            showToast('任务状态更新成功', 'success');
            
            // 刷新当前排程详情
            if (currentScheduleId) {
                viewSchedule(currentScheduleId);
            }
        } else {
            throw new Error('更新任务状态失败');
        }
    } catch (error) {
        console.error('更新任务状态失败:', error);
        showToast('更新任务状态失败', 'error');
    }
}

async function deleteSchedule(scheduleId) {
    if (confirm('确定要删除这个排程计划吗？')) {
        try {
            const response = await fetch(`/schedules/${scheduleId}`, {
                method: 'DELETE'
            });
            
            if (response.ok) {
                showToast('排程计划删除成功', 'success');
                loadSchedules();
                
                // 如果当前正在查看这个排程，隐藏详情区域
                if (currentScheduleId === scheduleId) {
                    document.getElementById('scheduleDetails').style.display = 'none';
                    currentScheduleId = null;
                }
            } else {
                throw new Error('删除排程计划失败');
            }
        } catch (error) {
            console.error('删除排程计划失败:', error);
            showToast('删除排程计划失败', 'error');
        }
    }
}

function formatDuration(duration) {
    // 简单的持续时间格式化
    if (typeof duration === 'string') {
        return duration;
    }
    return '计算中...';
}

function getTaskStatusText(status) {
    const statusMap = {
        'pending': '待执行',
        'assigned': '已分配',
        'in_progress': '执行中',
        'completed': '已完成',
        'failed': '失败',
        'cancelled': '已取消'
    };
    return statusMap[status] || status;
}

function getTaskStatusColor(status) {
    const colorMap = {
        'pending': 'warning',
        'assigned': 'info',
        'in_progress': 'primary',
        'completed': 'success',
        'failed': 'danger',
        'cancelled': 'secondary'
    };
    return colorMap[status] || 'secondary';
}
</script>
{% endblock %}
        """

        # 写入页面模板
        with open(templates_dir / "equipment.html", "w", encoding="utf-8") as f:
            f.write(equipment_html)

        with open(templates_dir / "schedules.html", "w", encoding="utf-8") as f:
            f.write(schedules_html)

        # 报表分析页面
        reports_html = """
{% extends "base.html" %}

{% block title %}报表分析 - APS生产排程系统{% endblock %}

{% block content %}
<div class="row">
    <div class="col-12">
        <h1 class="mb-4">
            <i class="bi bi-graph-up"></i> 报表分析
        </h1>
    </div>
</div>

<!-- 报表选择 -->
<div class="row mb-4">
    <div class="col-md-3">
        <div class="card">
            <div class="card-body text-center">
                <i class="bi bi-bar-chart fs-1 text-primary mb-3"></i>
                <h5>生产统计</h5>
                <p class="text-muted">生产效率和产能分析</p>
                <button class="btn btn-primary" onclick="showProductionReport()">查看报表</button>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card">
            <div class="card-body text-center">
                <i class="bi bi-pie-chart fs-1 text-success mb-3"></i>
                <h5>设备利用率</h5>
                <p class="text-muted">设备使用情况分析</p>
                <button class="btn btn-success" onclick="showEquipmentReport()">查看报表</button>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card">
            <div class="card-body text-center">
                <i class="bi bi-clock fs-1 text-warning mb-3"></i>
                <h5>交期分析</h5>
                <p class="text-muted">订单交期达成情况</p>
                <button class="btn btn-warning" onclick="showDeliveryReport()">查看报表</button>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card">
            <div class="card-body text-center">
                <i class="bi bi-graph-down fs-1 text-info mb-3"></i>
                <h5>成本分析</h5>
                <p class="text-muted">生产成本和效率分析</p>
                <button class="btn btn-info" onclick="showCostReport()">查看报表</button>
            </div>
        </div>
    </div>
</div>

<!-- 报表内容区域 -->
<div class="row" id="reportContent" style="display: none;">
    <div class="col-12">
        <div class="card">
            <div class="card-header">
                <h5 class="mb-0" id="reportTitle">报表标题</h5>
            </div>
            <div class="card-body">
                <div id="reportBody">
                    <!-- 动态加载报表内容 -->
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}

{% block scripts %}
<script>
function showProductionReport() {
    document.getElementById('reportTitle').textContent = '生产统计报表';
    document.getElementById('reportBody').innerHTML = `
        <div class="row">
            <div class="col-md-6">
                <canvas id="productionChart"></canvas>
            </div>
            <div class="col-md-6">
                <h6>生产指标</h6>
                <ul class="list-group">
                    <li class="list-group-item d-flex justify-content-between">
                        <span>总产量</span>
                        <span class="badge bg-primary">1,250 件</span>
                    </li>
                    <li class="list-group-item d-flex justify-content-between">
                        <span>平均效率</span>
                        <span class="badge bg-success">85.6%</span>
                    </li>
                    <li class="list-group-item d-flex justify-content-between">
                        <span>完成率</span>
                        <span class="badge bg-info">92.3%</span>
                    </li>
                </ul>
            </div>
        </div>
    `;
    showReport();
    loadProductionChart();
}

function showEquipmentReport() {
    document.getElementById('reportTitle').textContent = '设备利用率报表';
    document.getElementById('reportBody').innerHTML = `
        <div class="row">
            <div class="col-md-6">
                <canvas id="equipmentChart"></canvas>
            </div>
            <div class="col-md-6">
                <h6>设备状态</h6>
                <ul class="list-group">
                    <li class="list-group-item d-flex justify-content-between">
                        <span>运行中</span>
                        <span class="badge bg-success">6 台</span>
                    </li>
                    <li class="list-group-item d-flex justify-content-between">
                        <span>空闲</span>
                        <span class="badge bg-secondary">2 台</span>
                    </li>
                    <li class="list-group-item d-flex justify-content-between">
                        <span>维护中</span>
                        <span class="badge bg-warning">1 台</span>
                    </li>
                </ul>
            </div>
        </div>
    `;
    showReport();
    loadEquipmentChart();
}

function showDeliveryReport() {
    document.getElementById('reportTitle').textContent = '交期分析报表';
    document.getElementById('reportBody').innerHTML = `
        <div class="row">
            <div class="col-md-6">
                <canvas id="deliveryChart"></canvas>
            </div>
            <div class="col-md-6">
                <h6>交期统计</h6>
                <ul class="list-group">
                    <li class="list-group-item d-flex justify-content-between">
                        <span>按时交付</span>
                        <span class="badge bg-success">85%</span>
                    </li>
                    <li class="list-group-item d-flex justify-content-between">
                        <span>延期交付</span>
                        <span class="badge bg-warning">12%</span>
                    </li>
                    <li class="list-group-item d-flex justify-content-between">
                        <span>提前交付</span>
                        <span class="badge bg-info">3%</span>
                    </li>
                </ul>
            </div>
        </div>
    `;
    showReport();
    loadDeliveryChart();
}

function showCostReport() {
    document.getElementById('reportTitle').textContent = '成本分析报表';
    document.getElementById('reportBody').innerHTML = `
        <div class="row">
            <div class="col-md-6">
                <canvas id="costChart"></canvas>
            </div>
            <div class="col-md-6">
                <h6>成本构成</h6>
                <ul class="list-group">
                    <li class="list-group-item d-flex justify-content-between">
                        <span>人工成本</span>
                        <span class="badge bg-primary">45%</span>
                    </li>
                    <li class="list-group-item d-flex justify-content-between">
                        <span>设备成本</span>
                        <span class="badge bg-success">30%</span>
                    </li>
                    <li class="list-group-item d-flex justify-content-between">
                        <span>材料成本</span>
                        <span class="badge bg-warning">25%</span>
                    </li>
                </ul>
            </div>
        </div>
    `;
    showReport();
    loadCostChart();
}

function showReport() {
    document.getElementById('reportContent').style.display = 'block';
    document.getElementById('reportContent').scrollIntoView({ behavior: 'smooth' });
}

function loadProductionChart() {
    const ctx = document.getElementById('productionChart').getContext('2d');
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['1月', '2月', '3月', '4月', '5月', '6月'],
            datasets: [{
                label: '产量',
                data: [1200, 1350, 1100, 1500, 1400, 1600],
                borderColor: 'rgb(75, 192, 192)',
                tension: 0.1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });
}

function loadEquipmentChart() {
    const ctx = document.getElementById('equipmentChart').getContext('2d');
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['运行中', '空闲', '维护中'],
            datasets: [{
                data: [6, 2, 1],
                backgroundColor: ['#28a745', '#6c757d', '#ffc107']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });
}

function loadDeliveryChart() {
    const ctx = document.getElementById('deliveryChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['按时', '延期', '提前'],
            datasets: [{
                label: '交付情况',
                data: [85, 12, 3],
                backgroundColor: ['#28a745', '#ffc107', '#17a2b8']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });
}

function loadCostChart() {
    const ctx = document.getElementById('costChart').getContext('2d');
    new Chart(ctx, {
        type: 'pie',
        data: {
            labels: ['人工成本', '设备成本', '材料成本'],
            datasets: [{
                data: [45, 30, 25],
                backgroundColor: ['#007bff', '#28a745', '#ffc107']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });
}
</script>
{% endblock %}
        """

        # 写入报表模板
        with open(templates_dir / "reports.html", "w", encoding="utf-8") as f:
            f.write(reports_html)

    def _create_default_static_files(self):
        """创建默认的静态文件"""
        static_dir = Path(__file__).parent / "static"
        css_dir = static_dir / "css"
        js_dir = static_dir / "js"

        css_dir.mkdir(exist_ok=True)
        js_dir.mkdir(exist_ok=True)

        # CSS样式文件
        css_content = """
/* 自定义样式 */
.card {
    box-shadow: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075);
    border: 1px solid rgba(0, 0, 0, 0.125);
}

.card:hover {
    box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
    transition: box-shadow 0.15s ease-in-out;
}

.navbar-brand {
    font-weight: bold;
}

.table th {
    border-top: none;
    font-weight: 600;
}

.btn {
    border-radius: 0.375rem;
}

.status-badge {
    font-size: 0.75rem;
    padding: 0.25rem 0.5rem;
}

.status-pending { background-color: #ffc107; color: #000; }
.status-confirmed { background-color: #17a2b8; color: #fff; }
.status-in-production { background-color: #28a745; color: #fff; }
.status-completed { background-color: #6c757d; color: #fff; }

.equipment-idle { color: #6c757d; }
.equipment-running { color: #28a745; }
.equipment-maintenance { color: #ffc107; }
.equipment-broken { color: #dc3545; }
        """

        with open(css_dir / "style.css", "w", encoding="utf-8") as f:
            f.write(css_content)

        # JavaScript文件
        js_content = """
// 应用主脚本
document.addEventListener('DOMContentLoaded', function() {
    // 初始化页面
    initializePage();
    
    // 每30秒刷新数据
    setInterval(function() {
        refreshData();
    }, 30000);
});

// 初始化页面
function initializePage() {
    // 根据当前页面加载相应数据
    const path = window.location.pathname;
    
    if (path === '/' || path === '/dashboard') {
        loadRecentOrders();
        loadEquipmentStatus();
    }
}

// 刷新数据
function refreshData() {
    const path = window.location.pathname;
    
    if (path === '/' || path === '/dashboard') {
        loadRecentOrders();
        loadEquipmentStatus();
    }
}

// 加载最近订单
async function loadRecentOrders() {
    try {
        const response = await fetch('/api/orders');
        const orders = await response.json();
        
        const tbody = document.getElementById('recentOrders');
        if (tbody) {
            tbody.innerHTML = '';
            
            // 显示最近5个订单
            orders.slice(0, 5).forEach(order => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${order.order_number}</td>
                    <td>${order.customer_name}</td>
                    <td><span class="badge bg-${getStatusColor(order.status)}">${getStatusText(order.status)}</span></td>
                    <td>${formatDate(order.due_date)}</td>
                `;
                tbody.appendChild(row);
            });
        }
    } catch (error) {
        console.error('加载订单失败:', error);
    }
}

// 加载设备状态
async function loadEquipmentStatus() {
    try {
        const response = await fetch('/api/equipment');
        const equipment = await response.json();
        
        const tbody = document.getElementById('equipmentStatus');
        if (tbody) {
            tbody.innerHTML = '';
            
            equipment.forEach(eq => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${eq.name}</td>
                    <td><span class="badge bg-${getEquipmentStatusColor(eq.status)}">${getEquipmentStatusText(eq.status)}</span></td>
                    <td>${(eq.efficiency * 100).toFixed(1)}%</td>
                `;
                tbody.appendChild(row);
            });
        }
    } catch (error) {
        console.error('加载设备状态失败:', error);
    }
}

// 创建排程
function createSchedule() {
    const modal = new bootstrap.Modal(document.getElementById('commonModal'));
    document.getElementById('modalTitle').textContent = '创建排程计划';
    document.getElementById('modalBody').innerHTML = `
        <form id="scheduleForm">
            <div class="mb-3">
                <label class="form-label">排程计划名称</label>
                <input type="text" class="form-control" name="name" required>
            </div>
            <div class="mb-3">
                <label class="form-label">排程策略</label>
                <select class="form-select" name="strategy">
                    <option value="fifo">先进先出 (FIFO)</option>
                    <option value="priority">优先级</option>
                    <option value="due_date">交期优先</option>
                    <option value="efficiency">效率优先</option>
                </select>
            </div>
            <div class="mb-3">
                <label class="form-label">开始时间</label>
                <input type="datetime-local" class="form-control" name="start_date">
            </div>
            <div class="form-check">
                <input class="form-check-input" type="checkbox" name="optimize" id="optimizeCheck">
                <label class="form-check-label" for="optimizeCheck">
                    启用自动优化
                </label>
            </div>
        </form>
    `;
    
    // 设置保存按钮事件
    document.getElementById('modalSave').onclick = saveSchedule;
    
    modal.show();
}

// 保存排程
async function saveSchedule() {
    const form = document.getElementById('scheduleForm');
    const formData = new FormData(form);
    const scheduleData = Object.fromEntries(formData);
    
    // 处理复选框
    scheduleData.optimize = document.getElementById('optimizeCheck').checked;
    
    try {
        const response = await fetch('/api/schedules', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(scheduleData)
        });
        
        if (response.ok) {
            showToast('排程计划创建成功', 'success');
            bootstrap.Modal.getInstance(document.getElementById('commonModal')).hide();
            // 刷新页面或跳转到排程管理页面
            if (window.location.pathname.includes('/schedules')) {
                location.reload();
            } else {
                window.location.href = '/schedules';
            }
        } else {
            throw new Error('创建排程失败');
        }
    } catch (error) {
        console.error('保存排程失败:', error);
        showToast('保存排程失败', 'error');
    }
}

// 加载演示数据
async function loadDemoData() {
    if (confirm('确定要加载演示数据吗？这将覆盖现有数据。')) {
        try {
            showLoadingToast();
            
            // 这里可以调用API来加载演示数据
            // 或者重新加载页面
            window.location.reload();
            
        } catch (error) {
            console.error('加载演示数据失败:', error);
            showToast('加载演示数据失败', 'error');
        }
    }
}

// 显示加载提示
function showLoadingToast() {
    const toast = new bootstrap.Toast(document.getElementById('loadingToast'));
    toast.show();
}

// 显示提示消息
function showToast(message, type = 'info') {
    // 创建动态toast
    const toastContainer = document.querySelector('.toast-container');
    const toastId = 'toast-' + Date.now();
    
    const toastHtml = `
        <div id="${toastId}" class="toast" role="alert">
            <div class="toast-header">
                <i class="bi bi-${getToastIcon(type)} text-${getToastColor(type)} me-2"></i>
                <strong class="me-auto">系统提示</strong>
                <button type="button" class="btn-close" data-bs-dismiss="toast"></button>
            </div>
            <div class="toast-body">
                ${message}
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    
    const toast = new bootstrap.Toast(document.getElementById(toastId));
    toast.show();
    
    // 自动移除toast元素
    setTimeout(() => {
        const toastElement = document.getElementById(toastId);
        if (toastElement) {
            toastElement.remove();
        }
    }, 5000);
}

// 获取toast图标
function getToastIcon(type) {
    const icons = {
        'success': 'check-circle',
        'error': 'exclamation-triangle',
        'warning': 'exclamation-triangle',
        'info': 'info-circle'
    };
    return icons[type] || 'info-circle';
}

// 获取toast颜色
function getToastColor(type) {
    const colors = {
        'success': 'success',
        'error': 'danger',
        'warning': 'warning',
        'info': 'primary'
    };
    return colors[type] || 'primary';
}

// 辅助函数
function getStatusText(status) {
    const statusMap = {
        'pending': '待处理',
        'confirmed': '已确认',
        'in_production': '生产中',
        'completed': '已完成',
        'cancelled': '已取消'
    };
    return statusMap[status] || status;
}

function getStatusColor(status) {
    const colorMap = {
        'pending': 'warning',
        'confirmed': 'info',
        'in_production': 'success',
        'completed': 'secondary',
        'cancelled': 'danger'
    };
    return colorMap[status] || 'secondary';
}

function getPriorityText(priority) {
    const priorityMap = {
        'urgent': '紧急',
        'high': '高',
        'normal': '普通',
        'low': '低'
    };
    return priorityMap[priority] || priority;
}

function getPriorityColor(priority) {
    const colorMap = {
        'urgent': 'danger',
        'high': 'warning',
        'normal': 'primary',
        'low': 'secondary'
    };
    return colorMap[priority] || 'primary';
}

function getEquipmentStatusText(status) {
    const statusMap = {
        'idle': '空闲',
        'running': '运行中',
        'maintenance': '维护中',
        'broken': '故障',
        'offline': '离线'
    };
    return statusMap[status] || status;
}

function getEquipmentStatusColor(status) {
    const colorMap = {
        'idle': 'secondary',
        'running': 'success',
        'maintenance': 'warning',
        'broken': 'danger',
        'offline': 'dark'
    };
    return colorMap[status] || 'secondary';
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-CN');
}

function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('zh-CN');
}

// 通用API调用函数
async function apiCall(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API调用失败:', error);
        throw error;
    }
}
        """

        with open(js_dir / "app.js", "w", encoding="utf-8") as f:
            f.write(js_content)

    def _register_web_routes(self):
        """注册Web路由"""

        @self.app.get("/", response_class=HTMLResponse)
        async def index(request: Request):
            """主页"""
            try:
                # 获取统计信息
                stats_response = await self.api.get_app().get("/statistics")
                stats = stats_response.body if hasattr(stats_response, "body") else {}

                return self.templates.TemplateResponse(
                    "index.html", {"request": request, "stats": stats}
                )
            except Exception as e:
                # 如果API调用失败，使用默认数据
                return self.templates.TemplateResponse(
                    "index.html",
                    {
                        "request": request,
                        "stats": {
                            "total_orders": 0,
                            "total_equipment": 0,
                            "pending_orders": 0,
                            "active_equipment": 0,
                        },
                    },
                )

        @self.app.get("/dashboard", response_class=HTMLResponse)
        async def dashboard(request: Request):
            """仪表板页面"""
            return self.templates.TemplateResponse(
                "dashboard.html", {"request": request}
            )

        @self.app.get("/orders", response_class=HTMLResponse)
        async def orders_page(request: Request):
            """订单管理页面"""
            return self.templates.TemplateResponse("orders.html", {"request": request})

        @self.app.get("/equipment", response_class=HTMLResponse)
        async def equipment_page(request: Request):
            """设备管理页面"""
            return self.templates.TemplateResponse(
                "equipment.html", {"request": request}
            )

        @self.app.get("/schedules", response_class=HTMLResponse)
        async def schedules_page(request: Request):
            """排程管理页面"""
            return self.templates.TemplateResponse(
                "schedules.html", {"request": request}
            )

        @self.app.get("/reports", response_class=HTMLResponse)
        async def reports_page(request: Request):
            """报表分析页面"""
            return self.templates.TemplateResponse("reports.html", {"request": request})

    def get_app(self) -> FastAPI:
        """获取FastAPI应用实例"""
        return self.app


def create_web_ui(api: SchedulingAPI) -> SchedulingWebUI:
    """创建Web界面的便捷函数"""
    return SchedulingWebUI(api)
