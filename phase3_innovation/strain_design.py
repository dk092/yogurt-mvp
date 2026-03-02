#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段3：全新菌种 + 核心改造
菌种设计和代谢路径优化工具
用于设计新的代谢模式和重构能量结构
"""

import time
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize

class StrainDesign:
    def __init__(self):
        self.models = {}
    
    def create_metabolic_model(self, model_name, base_strain="保加利亚乳杆菌"):
        """创建代谢模型"""
        # 基础代谢参数
        model = {
            'name': model_name,
            'base_strain': base_strain,
            'parameters': {
                'growth_rate': 0.3,  # 生长速率
                'lactose_uptake': 0.2,  # 乳糖摄取速率
                'lactate_production': 0.15,  # 乳酸产生速率
                'energy_efficiency': 0.6,  # 能量效率
                'heat_production': 0.8,  # 产热系数
                'flavor_production': 0.1,  # 风味物质产生速率
                'optimal_temperature': 42,  # 最适温度
            },
            'pathways': {
                'lactose_metabolism': 1.0,  # 乳糖代谢路径活性
                'glycolysis': 1.0,  # 糖酵解路径活性
                'TCA_cycle': 0.5,  # 三羧酸循环路径活性
                'pentose_phosphate': 0.3,  # 戊糖磷酸途径活性
            },
            'objectives': {
                'minimize_time': 0.3,  # 最小化发酵时间权重
                'maximize_efficiency': 0.3,  # 最大化能量效率权重
                'maximize_flavor': 0.2,  # 最大化风味权重
                'minimize_heat': 0.2,  # 最小化产热权重
            }
        }
        
        self.models[model_name] = model
        print(f"已创建 {model_name} 代谢模型，基于 {base_strain}")
        return model
    
    def optimize_metabolic_pathway(self, model_name):
        """优化代谢路径"""
        if model_name not in self.models:
            print(f"模型 {model_name} 不存在")
            return None
        
        model = self.models[model_name]
        
        # 定义目标函数（最小化）
        def objective(params):
            # params: [lactose_metabolism, glycolysis, TCA_cycle, pentose_phosphate]
            lactose_metabolism, glycolysis, TCA_cycle, pentose_phosphate = params
            
            # 计算各项指标
            fermentation_time = 1.0 / (lactose_metabolism * model['parameters']['lactose_uptake'])
            energy_efficiency = glycolysis * model['parameters']['energy_efficiency']
            flavor_score = pentose_phosphate * model['parameters']['flavor_production'] * 10
            heat_production = TCA_cycle * model['parameters']['heat_production']
            
            # 计算加权目标函数
            objective_value = (
                model['objectives']['minimize_time'] * fermentation_time +
                model['objectives']['maximize_efficiency'] * (1 - energy_efficiency) +
                model['objectives']['maximize_flavor'] * (10 - flavor_score) +
                model['objectives']['minimize_heat'] * heat_production
            )
            
            return objective_value
        
        # 初始参数
        initial_params = [
            model['pathways']['lactose_metabolism'],
            model['pathways']['glycolysis'],
            model['pathways']['TCA_cycle'],
            model['pathways']['pentose_phosphate']
        ]
        
        # 参数边界
        bounds = [(0.1, 2.0), (0.1, 2.0), (0.1, 2.0), (0.1, 2.0)]
        
        # 优化
        result = minimize(objective, initial_params, bounds=bounds)
        
        if result.success:
            optimized_params = result.x
            
            # 更新模型参数
            model['pathways']['lactose_metabolism'] = optimized_params[0]
            model['pathways']['glycolysis'] = optimized_params[1]
            model['pathways']['TCA_cycle'] = optimized_params[2]
            model['pathways']['pentose_phosphate'] = optimized_params[3]
            
            # 计算优化后的指标
            optimized_time = 1.0 / (optimized_params[0] * model['parameters']['lactose_uptake'])
            optimized_efficiency = optimized_params[1] * model['parameters']['energy_efficiency']
            optimized_flavor = optimized_params[3] * model['parameters']['flavor_production'] * 10
            optimized_heat = optimized_params[2] * model['parameters']['heat_production']
            
            model['optimized_results'] = {
                'fermentation_time': optimized_time,
                'energy_efficiency': optimized_efficiency,
                'flavor_score': optimized_flavor,
                'heat_production': optimized_heat,
                'pathway_activity': {
                    'lactose_metabolism': optimized_params[0],
                    'glycolysis': optimized_params[1],
                    'TCA_cycle': optimized_params[2],
                    'pentose_phosphate': optimized_params[3]
                }
            }
            
            print(f"已优化 {model_name} 的代谢路径")
            print(f"  发酵时间: {optimized_time:.2f} 小时")
            print(f"  能量效率: {optimized_efficiency:.2f}")
            print(f"  风味评分: {optimized_flavor:.2f}")
            print(f"  产热系数: {optimized_heat:.2f}")
            
            return model['optimized_results']
        else:
            print(f"优化失败: {result.message}")
            return None
    
    def design_new_strain(self, strain_name, base_models):
        """设计新菌种"""
        # 基于多个基础模型创建新菌种
        new_strain = {
            'name': strain_name,
            'base_models': base_models,
            'parameters': {},
            'pathways': {},
            'features': []
        }
        
        # 合并基础模型参数
        if base_models:
            # 简单平均
            for model_name in base_models:
                if model_name in self.models:
                    model = self.models[model_name]
                    for param, value in model['parameters'].items():
                        if param not in new_strain['parameters']:
                            new_strain['parameters'][param] = []
                        new_strain['parameters'][param].append(value)
                    
                    for pathway, activity in model['pathways'].items():
                        if pathway not in new_strain['pathways']:
                            new_strain['pathways'][pathway] = []
                        new_strain['pathways'][pathway].append(activity)
            
            # 计算平均值
            for param, values in new_strain['parameters'].items():
                new_strain['parameters'][param] = np.mean(values)
            
            for pathway, activities in new_strain['pathways'].items():
                new_strain['pathways'][pathway] = np.mean(activities)
        
        # 添加新特性
        new_strain['features'] = [
            "优化的乳糖代谢路径",
            "增强的能量利用效率",
            "平衡的风味产生",
            "可控的产热水平"
        ]
        
        print(f"已设计新菌种 {strain_name}")
        print(f"  基于模型: {', '.join(base_models)}")
        print(f"  特性: {', '.join(new_strain['features'])}")
        
        return new_strain
    
    def simulate_fermentation(self, model_name, time_points=10):
        """模拟发酵过程"""
        if model_name not in self.models:
            print(f"模型 {model_name} 不存在")
            return None
        
        model = self.models[model_name]
        
        # 模拟时间点
        times = np.linspace(0, 8, time_points)
        
        # 计算各项指标
        lactose_consumption = []
        lactate_production = []
        energy_production = []
        flavor_production = []
        heat_generation = []
        
        for t in times:
            # 乳糖消耗
            lactose = 100 * (1 - np.exp(-model['pathways']['lactose_metabolism'] * model['parameters']['lactose_uptake'] * t))
            lactose_consumption.append(lactose)
            
            # 乳酸产生
            lactate = lactose * 0.9  # 假设90%的乳糖转化为乳酸
            lactate_production.append(lactate)
            
            # 能量产生
            energy = lactate * model['pathways']['glycolysis'] * model['parameters']['energy_efficiency']
            energy_production.append(energy)
            
            # 风味产生
            flavor = t * model['pathways']['pentose_phosphate'] * model['parameters']['flavor_production'] * 10
            flavor_production.append(flavor)
            
            # 热量产生
            heat = t * model['pathways']['TCA_cycle'] * model['parameters']['heat_production']
            heat_generation.append(heat)
        
        simulation_results = {
            'times': times.tolist(),
            'lactose_consumption': lactose_consumption,
            'lactate_production': lactate_production,
            'energy_production': energy_production,
            'flavor_production': flavor_production,
            'heat_generation': heat_generation
        }
        
        model['simulation_results'] = simulation_results
        print(f"已模拟 {model_name} 的发酵过程")
        return simulation_results
    
    def plot_simulation_results(self, model_name):
        """绘制模拟结果"""
        if model_name not in self.models:
            print(f"模型 {model_name} 不存在")
            return
        
        model = self.models[model_name]
        if 'simulation_results' not in model:
            print(f"模型 {model_name} 没有模拟结果")
            return
        
        results = model['simulation_results']
        
        plt.figure(figsize=(15, 10))
        
        # 绘制乳糖消耗和乳酸产生
        plt.subplot(2, 2, 1)
        plt.plot(results['times'], results['lactose_consumption'], 'o-', label='乳糖消耗 (%)')
        plt.plot(results['times'], results['lactate_production'], 's-', label='乳酸产生 (%)')
        plt.xlabel('时间 (小时)')
        plt.ylabel('百分比')
        plt.title('乳糖消耗和乳酸产生')
        plt.legend()
        plt.grid(True)
        
        # 绘制能量产生
        plt.subplot(2, 2, 2)
        plt.plot(results['times'], results['energy_production'], 'o-')
        plt.xlabel('时间 (小时)')
        plt.ylabel('能量产生')
        plt.title('能量产生')
        plt.grid(True)
        
        # 绘制风味产生
        plt.subplot(2, 2, 3)
        plt.plot(results['times'], results['flavor_production'], 'o-')
        plt.xlabel('时间 (小时)')
        plt.ylabel('风味评分')
        plt.title('风味产生')
        plt.grid(True)
        
        # 绘制热量产生
        plt.subplot(2, 2, 4)
        plt.plot(results['times'], results['heat_generation'], 'o-')
        plt.xlabel('时间 (小时)')
        plt.ylabel('热量产生')
        plt.title('热量产生')
        plt.grid(True)
        
        plt.tight_layout()
        plt.savefig(f'{model_name}_发酵模拟结果.png')
        print(f"模拟结果已保存为 '{model_name}_发酵模拟结果.png'")
    
    def generate_strain_report(self, model_name):
        """生成菌种报告"""
        if model_name not in self.models:
            print(f"模型 {model_name} 不存在")
            return
        
        model = self.models[model_name]
        
        print(f"\n===== {model_name} 菌种报告 =====")
        print(f"基础菌株: {model['base_strain']}")
        
        print("\n基础参数:")
        for param, value in model['parameters'].items():
            print(f"  {param}: {value}")
        
        print("\n代谢路径活性:")
        for pathway, activity in model['pathways'].items():
            print(f"  {pathway}: {activity:.2f}")
        
        if 'optimized_results' in model:
            print("\n优化结果:")
            results = model['optimized_results']
            print(f"  发酵时间: {results['fermentation_time']:.2f} 小时")
            print(f"  能量效率: {results['energy_efficiency']:.2f}")
            print(f"  风味评分: {results['flavor_score']:.2f}")
            print(f"  产热系数: {results['heat_production']:.2f}")
        
        print("\n===== 报告结束 =====")


def main():
    print("===== 阶段3：全新菌种 + 核心改造 =====\n")
    print("本工具用于设计新的代谢模式和重构能量结构\n")
    
    # 创建菌种设计实例
    design = StrainDesign()
    
    # 创建基础模型
    print("步骤1: 创建基础代谢模型")
    design.create_metabolic_model("模型A", "保加利亚乳杆菌")
    design.create_metabolic_model("模型B", "嗜热链球菌")
    
    # 优化代谢路径
    print("\n步骤2: 优化代谢路径")
    design.optimize_metabolic_pathway("模型A")
    
    # 模拟发酵
    print("\n步骤3: 模拟发酵过程")
    design.simulate_fermentation("模型A")
    
    # 绘制模拟结果
    print("\n步骤4: 绘制模拟结果")
    design.plot_simulation_results("模型A")
    
    # 设计新菌种
    print("\n步骤5: 设计新菌种")
    new_strain = design.design_new_strain("超级酸奶菌1号", ["模型A", "模型B"])
    
    # 生成报告
    print("\n步骤6: 生成菌种报告")
    design.generate_strain_report("模型A")
    
    print("\n===== 设计完成 =====")
    print("全新菌种设计已完成，可以进行实验室验证和放大生产")

if __name__ == "__main__":
    main()