# 排程创建问题修复

## 🔍 问题诊断

在使用Web UI创建排程记录时，总是提示"没有待排程的订单"的问题。

## 🛠️ 问题原因

1. **演示数据状态分布问题**: 演示数据生成时，订单状态分布可能导致没有足够的待排程订单
2. **排程器状态检查**: 排程器只接受 `PENDING` 和 `CONFIRMED` 状态的订单
3. **错误信息不够详细**: 原始错误信息没有提供足够的诊断信息

## 🔧 修复内容

### 1. 优化演示数据生成
**文件**: `src/aps/scheduling/demo_data.py`

- **修改前**: 订单状态分布为 [30%, 50%, 20%] (PENDING, CONFIRMED, IN_PRODUCTION)
- **修改后**: 
  - 前10个订单确保是待排程状态 (PENDING 或 CONFIRMED)
  - 其余订单状态分布为 [40%, 50%, 10%]

```python
# 随机状态 - 确保有足够的待排程订单
if i < 10:  # 前10个订单确保是待排程状态
    status = random.choices(
        [OrderStatus.PENDING, OrderStatus.CONFIRMED],
        weights=[50, 50]
    )[0]
else:
    status = random.choices(
        [OrderStatus.PENDING, OrderStatus.CONFIRMED, OrderStatus.IN_PRODUCTION],
        weights=[40, 50, 10]  # 增加待排程订单的比例
    )[0]
```

### 2. 改进API错误处理
**文件**: `src/aps/scheduling/api.py`

- **增加详细错误信息**: 显示当前订单状态分布
- **提前检查**: 在调用排程器之前检查待排程订单
- **友好提示**: 提供具体的解决建议

```python
# 检查是否有待排程的订单
pending_orders = [o for o in self.production_plan.orders 
                if o.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED]]

if not pending_orders:
    # 统计订单状态
    status_count = {}
    for order in self.production_plan.orders:
        status = order.status
        status_count[status] = status_count.get(status, 0) + 1
    
    error_msg = f"没有待排程的订单。当前订单状态分布: {status_count}。请确保有状态为'pending'或'confirmed'的订单。"
    logger.warning(error_msg)
    raise HTTPException(status_code=400, detail=error_msg)
```

## ✅ 修复后的功能

### 排程创建功能
1. **订单状态检查**: 自动检查是否有足够的待排程订单
2. **详细错误信息**: 提供订单状态分布和解决建议
3. **演示数据优化**: 确保有足够的待排程订单用于测试
4. **友好提示**: 清晰的错误信息和操作指导

### 订单状态说明
- **PENDING (待处理)**: 可以排程
- **CONFIRMED (已确认)**: 可以排程  
- **IN_PRODUCTION (生产中)**: 不能排程
- **COMPLETED (已完成)**: 不能排程
- **CANCELLED (已取消)**: 不能排程

## 🚀 使用方法

### 启动服务
```bash
# 启动带演示数据的Web服务
aps scheduling run --demo

# 或使用自定义端口
aps scheduling run --demo --port 8080
```

### 创建排程
1. **访问排程页面**: http://localhost:8000/schedules
2. **点击"创建排程"按钮**
3. **填写排程信息**:
   - 排程计划名称
   - 排程策略 (FIFO, 优先级, 交期优先, 效率优先)
   - 开始时间 (可选)
   - 是否启用自动优化
4. **点击保存**

### 排程策略说明
- **FIFO (先进先出)**: 按订单创建时间排序
- **优先级**: 按订单优先级排序
- **交期优先**: 按订单交期排序
- **效率优先**: 按生产效率排序

## 🔧 技术细节

### 排程器逻辑
```python
# 获取待排程的订单
pending_orders = [o for o in self.plan.orders 
                 if o.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED]]

if not pending_orders:
    raise APSRuntimeError("没有待排程的订单")
```

### API接口
- **POST /api/schedules**: 创建排程计划
- **GET /api/schedules**: 获取所有排程计划
- **GET /api/schedules/{id}**: 获取单个排程计划
- **POST /api/schedules/{id}/optimize**: 优化排程计划

## 📋 测试验证

### 1. 演示数据测试
```bash
python3 test_schedule_creation.py
```

### 2. Web界面测试
```bash
# 启动服务
aps scheduling run --demo

# 访问排程页面
curl http://localhost:8000/schedules
```

### 3. API接口测试
```bash
# 创建排程
curl -X POST http://localhost:8000/api/schedules \
  -H "Content-Type: application/json" \
  -d '{
    "name": "测试排程",
    "strategy": "fifo",
    "optimize": false
  }'
```

## 🎯 预期结果

修复后，排程创建功能应该能够：
1. ✅ 正常检测待排程订单
2. ✅ 成功创建排程计划
3. ✅ 提供详细的错误信息
4. ✅ 支持多种排程策略
5. ✅ 提供友好的用户界面

## 🔄 后续优化建议

1. **订单状态管理**: 添加订单状态变更功能
2. **排程预览**: 创建排程前显示预览
3. **排程模板**: 保存常用的排程配置
4. **批量排程**: 支持批量创建排程计划
5. **排程冲突检测**: 检测设备时间冲突
6. **排程优化**: 提供更多优化算法选项
