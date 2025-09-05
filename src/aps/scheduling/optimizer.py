"""
排程优化器

提供高级的排程优化算法，包括遗传算法、约束规划等。
"""

import math
import random
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

from loguru import logger

from ..exceptions import APSRuntimeError
from .models import Equipment, Order, Priority, Schedule, Task


class ScheduleOptimizer:
    """
    排程优化器

    提供多种优化算法来改进排程计划的质量和效率。
    """

    def __init__(self, max_iterations: int = 100, population_size: int = 50):
        """
        初始化优化器

        Args:
            max_iterations: 最大迭代次数
            population_size: 种群大小
        """
        self.max_iterations = max_iterations
        self.population_size = population_size

    async def optimize_with_genetic_algorithm(
        self, schedule: Schedule, equipment_list: List[Equipment], orders: List[Order]
    ) -> Schedule:
        """
        使用遗传算法优化排程

        Args:
            schedule: 原始排程计划
            equipment_list: 设备列表
            orders: 订单列表

        Returns:
            优化后的排程计划
        """
        logger.info("开始使用遗传算法优化排程")

        # 初始化种群
        population = await self._initialize_population(schedule, equipment_list)

        best_schedule = None
        best_fitness = float("inf")

        for generation in range(self.max_iterations):
            # 评估适应度
            fitness_scores = []
            for individual in population:
                fitness = await self._calculate_fitness(individual, orders)
                fitness_scores.append((individual, fitness))

                if fitness < best_fitness:
                    best_fitness = fitness
                    best_schedule = individual

            # 选择、交叉、变异
            population = await self._evolve_population(fitness_scores)

            if generation % 10 == 0:
                logger.info(f"第 {generation} 代，最佳适应度: {best_fitness:.2f}")

        logger.info(f"遗传算法优化完成，最佳适应度: {best_fitness:.2f}")
        return best_schedule or schedule

    async def _initialize_population(
        self, base_schedule: Schedule, equipment_list: List[Equipment]
    ) -> List[Schedule]:
        """初始化种群"""
        population = []

        for _ in range(self.population_size):
            # 创建变异的排程计划
            mutated_schedule = await self._mutate_schedule(
                base_schedule, equipment_list
            )
            population.append(mutated_schedule)

        return population

    async def _mutate_schedule(
        self, schedule: Schedule, equipment_list: List[Equipment]
    ) -> Schedule:
        """变异排程计划"""
        # 复制原始排程
        mutated_tasks = []
        for task in schedule.tasks:
            new_task = task.model_copy()
            mutated_tasks.append(new_task)

        # 随机变异操作
        mutation_type = random.choice(["swap", "reassign", "reschedule"])

        if mutation_type == "swap" and len(mutated_tasks) > 1:
            # 交换两个任务的位置
            i, j = random.sample(range(len(mutated_tasks)), 2)
            mutated_tasks[i], mutated_tasks[j] = mutated_tasks[j], mutated_tasks[i]

        elif mutation_type == "reassign" and equipment_list:
            # 重新分配设备
            task = random.choice(mutated_tasks)
            new_equipment = random.choice(equipment_list)
            task.equipment_id = new_equipment.id

        elif mutation_type == "reschedule":
            # 重新安排时间
            task = random.choice(mutated_tasks)
            if task.start_time:
                # 随机调整开始时间（±2小时）
                offset = timedelta(hours=random.uniform(-2, 2))
                task.start_time += offset
                if task.end_time:
                    task.end_time = task.start_time + task.estimated_duration

        # 重新计算时间
        await self._reschedule_tasks(mutated_tasks, schedule.start_date)

        return Schedule(
            name=f"{schedule.name}_mutated",
            tasks=mutated_tasks,
            start_date=schedule.start_date,
            end_date=self._calculate_end_date(mutated_tasks),
            total_duration=self._calculate_total_duration(mutated_tasks),
        )

    async def _reschedule_tasks(self, tasks: List[Task], start_date: datetime):
        """重新安排任务时间"""
        current_time = start_date

        for task in tasks:
            task.start_time = current_time
            task.end_time = current_time + task.estimated_duration
            current_time = task.end_time

    def _calculate_end_date(self, tasks: List[Task]) -> Optional[datetime]:
        """计算结束时间"""
        if not tasks:
            return None

        end_times = [task.end_time for task in tasks if task.end_time]
        return max(end_times) if end_times else None

    def _calculate_total_duration(self, tasks: List[Task]) -> Optional[timedelta]:
        """计算总耗时"""
        if not tasks:
            return None

        total_seconds = sum(task.estimated_duration.total_seconds() for task in tasks)
        return timedelta(seconds=total_seconds)

    async def _calculate_fitness(
        self, schedule: Schedule, orders: List[Order]
    ) -> float:
        """计算适应度（越小越好）"""
        if not schedule.tasks:
            return float("inf")

        # 计算多个目标函数
        makespan = self._calculate_makespan(schedule)
        tardiness = await self._calculate_tardiness(schedule, orders)
        equipment_utilization = self._calculate_equipment_utilization(schedule)

        # 加权组合适应度
        fitness = (
            0.4 * makespan  # 完工时间
            + 0.4 * tardiness  # 延期惩罚
            + 0.2 * (1 - equipment_utilization)  # 设备利用率
        )

        return fitness

    def _calculate_makespan(self, schedule: Schedule) -> float:
        """计算完工时间"""
        if not schedule.end_date or not schedule.start_date:
            return 0.0

        duration = schedule.end_date - schedule.start_date
        return duration.total_seconds() / 3600  # 转换为小时

    async def _calculate_tardiness(
        self, schedule: Schedule, orders: List[Order]
    ) -> float:
        """计算延期惩罚"""
        total_tardiness = 0.0

        for task in schedule.tasks:
            order = next((o for o in orders if o.id == task.order_id), None)
            if not order or not task.end_time:
                continue

            if task.end_time > order.due_date:
                tardiness = (task.end_time - order.due_date).total_seconds() / 3600
                # 根据优先级调整惩罚权重
                priority_weight = {
                    Priority.URGENT: 3.0,
                    Priority.HIGH: 2.0,
                    Priority.NORMAL: 1.0,
                    Priority.LOW: 0.5,
                }
                total_tardiness += tardiness * priority_weight.get(order.priority, 1.0)

        return total_tardiness

    def _calculate_equipment_utilization(self, schedule: Schedule) -> float:
        """计算设备利用率"""
        if not schedule.tasks:
            return 0.0

        # 简化的设备利用率计算
        total_work_time = sum(
            task.estimated_duration.total_seconds() for task in schedule.tasks
        )

        if not schedule.end_date or not schedule.start_date:
            return 0.0

        total_time = (schedule.end_date - schedule.start_date).total_seconds()
        return min(total_work_time / total_time, 1.0) if total_time > 0 else 0.0

    async def _evolve_population(
        self, fitness_scores: List[Tuple[Schedule, float]]
    ) -> List[Schedule]:
        """进化种群"""
        # 按适应度排序
        fitness_scores.sort(key=lambda x: x[1])

        # 选择前50%作为精英
        elite_size = self.population_size // 2
        elite = [individual for individual, _ in fitness_scores[:elite_size]]

        # 生成新个体
        new_population = elite.copy()

        while len(new_population) < self.population_size:
            # 选择父代
            parent1 = self._tournament_selection(fitness_scores)
            parent2 = self._tournament_selection(fitness_scores)

            # 交叉
            if random.random() < 0.8:  # 交叉概率
                child1, child2 = await self._crossover(parent1, parent2)
                new_population.extend([child1, child2])
            else:
                new_population.extend([parent1, parent2])

        # 变异
        for i in range(len(new_population)):
            if random.random() < 0.1:  # 变异概率
                new_population[i] = await self._mutate_individual(new_population[i])

        return new_population[: self.population_size]

    def _tournament_selection(
        self, fitness_scores: List[Tuple[Schedule, float]], tournament_size: int = 3
    ) -> Schedule:
        """锦标赛选择"""
        tournament = random.sample(
            fitness_scores, min(tournament_size, len(fitness_scores))
        )
        winner = min(tournament, key=lambda x: x[1])
        return winner[0]

    async def _crossover(
        self, parent1: Schedule, parent2: Schedule
    ) -> Tuple[Schedule, Schedule]:
        """交叉操作"""
        # 简化的交叉：随机选择任务
        tasks1 = parent1.tasks.copy()
        tasks2 = parent2.tasks.copy()

        # 随机交换部分任务
        if len(tasks1) > 1 and len(tasks2) > 1:
            crossover_point = random.randint(1, min(len(tasks1), len(tasks2)) - 1)
            tasks1[crossover_point:], tasks2[crossover_point:] = (
                tasks2[crossover_point:],
                tasks1[crossover_point:],
            )

        # 重新安排时间
        await self._reschedule_tasks(tasks1, parent1.start_date)
        await self._reschedule_tasks(tasks2, parent2.start_date)

        child1 = Schedule(
            name=f"{parent1.name}_child1",
            tasks=tasks1,
            start_date=parent1.start_date,
            end_date=self._calculate_end_date(tasks1),
            total_duration=self._calculate_total_duration(tasks1),
        )

        child2 = Schedule(
            name=f"{parent2.name}_child2",
            tasks=tasks2,
            start_date=parent2.start_date,
            end_date=self._calculate_end_date(tasks2),
            total_duration=self._calculate_total_duration(tasks2),
        )

        return child1, child2

    async def _mutate_individual(self, individual: Schedule) -> Schedule:
        """个体变异"""
        # 简化的变异：随机交换两个任务
        tasks = individual.tasks.copy()

        if len(tasks) > 1:
            i, j = random.sample(range(len(tasks)), 2)
            tasks[i], tasks[j] = tasks[j], tasks[i]

            # 重新安排时间
            await self._reschedule_tasks(tasks, individual.start_date)

        return Schedule(
            name=f"{individual.name}_mutated",
            tasks=tasks,
            start_date=individual.start_date,
            end_date=self._calculate_end_date(tasks),
            total_duration=self._calculate_total_duration(tasks),
        )

    async def optimize_with_constraint_programming(
        self, schedule: Schedule, constraints: Dict[str, Any]
    ) -> Schedule:
        """
        使用约束规划优化排程

        Args:
            schedule: 原始排程计划
            constraints: 约束条件

        Returns:
            优化后的排程计划
        """
        logger.info("开始使用约束规划优化排程")

        # 这里可以实现更复杂的约束规划算法
        # 例如：使用OR-Tools、CP-SAT等

        # 简化实现：应用基本约束
        optimized_tasks = await self._apply_constraints(schedule.tasks, constraints)

        # 重新计算时间
        await self._reschedule_tasks(optimized_tasks, schedule.start_date)

        optimized_schedule = Schedule(
            name=f"{schedule.name}_optimized",
            tasks=optimized_tasks,
            start_date=schedule.start_date,
            end_date=self._calculate_end_date(optimized_tasks),
            total_duration=self._calculate_total_duration(optimized_tasks),
        )

        logger.info("约束规划优化完成")
        return optimized_schedule

    async def _apply_constraints(
        self, tasks: List[Task], constraints: Dict[str, Any]
    ) -> List[Task]:
        """应用约束条件"""
        optimized_tasks = tasks.copy()

        # 应用优先级约束
        if "priority_order" in constraints:
            priority_order = constraints["priority_order"]
            optimized_tasks.sort(
                key=lambda x: priority_order.get(x.priority, 2), reverse=True
            )

        # 应用设备约束
        if "equipment_constraints" in constraints:
            equipment_constraints = constraints["equipment_constraints"]
            for task in optimized_tasks:
                if task.equipment_id in equipment_constraints:
                    # 应用设备特定约束
                    pass

        return optimized_tasks
