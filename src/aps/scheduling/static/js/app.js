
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
        