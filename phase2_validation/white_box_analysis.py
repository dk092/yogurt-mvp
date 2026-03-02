#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段2：黑盒+白盒双验证
白盒分析工具
用于分析代谢通路、酶效率和能量结构
"""

import time
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

class WhiteBoxAnalysis:
    def __init__(self):
        self.data = {}
    
    def load_experiment_data(self, experiment_name, measurements, environmental_data):
        """加载实验数据"""
        self.data[experiment_name] = {
            'measurements': measurements,
            'environmental_data': environmental_data,
            'analysis_results': {}
        }
        print(f"已加载 {experiment_name} 的实验数据")
    
    def calculate_lactose_consumption(self, experiment_name, initial_lactose=50):
        """计算乳糖消耗曲线"""
        if experiment_name not in self.data:
            print(f"实验 {experiment_name} 不存在")
            return None
        
        measurements = self.data[experiment_name]['measurements']
        times = [m['time'] for m in measurements]
        ph_values = [m['pH'] for m in measurements if m['pH'] is not None]
        
        if not ph_values:
            print(f"实验 {experiment_name} 没有pH数据")
            return None
        
        # 假设pH与乳酸浓度成反比，乳酸浓度与乳糖消耗成正比
        # 简化模型：乳糖消耗 = 初始乳糖 * (1 - exp(-k*t))
        def lactose_curve(t, k):
            return initial_lactose * (1 - np.exp(-k * np.array(t)))
        
        # 根据pH计算乳糖消耗
        # 假设pH从6.5到4.5对应乳糖从100%消耗到0%
        lactose_consumption = []
        for m in measurements:
            if m['pH'] is not None:
                # pH=6.5对应0%消耗，pH=4.5对应100%消耗
                consumption = (6.5 - m['pH']) / 2.0 * 100
                lactose_consumption.append(consumption)
            else:
                lactose_consumption.append(None)
        
        # 拟合曲线
        valid_times = []
        valid_consumption = []
        for t, c in zip(times, lactose_consumption):
            if c is not None:
                valid_times.append(t)
                valid_consumption.append(c)
        
        if len(valid_times) >= 3:
            try:
                popt, _ = curve_fit(lactose_curve, valid_times, valid_consumption)
                k = popt[0]
                
                # 生成拟合曲线
                fit_times = np.linspace(0, max(times), 100)
                fit_consumption = lactose_curve(fit_times, k)
                
                self.data[experiment_name]['analysis_results']['lactose_consumption'] = {
                    'times': valid_times,
                    'consumption': valid_consumption,
                    'fit_times': fit_times.tolist(),
                    'fit_consumption': fit_consumption.tolist(),
                    'rate_constant': k
                }
                
                print(f"已计算 {experiment_name} 的乳糖消耗曲线，速率常数: {k:.4f}")
                return k
            except:
                print(f"拟合乳糖消耗曲线失败")
                return None
        else:
            print(f"数据点不足，无法拟合乳糖消耗曲线")
            return None
    
    def calculate_energy_balance(self, experiment_name):
        """计算能量平衡（哈密顿量）"""
        if experiment_name not in self.data:
            print(f"实验 {experiment_name} 不存在")
            return None
        
        measurements = self.data[experiment_name]['measurements']
        
        # 简化的能量平衡计算
        # 假设能量变化与pH变化相关（pH越低，乳酸越多，能量释放越多）
        initial_pH = measurements[0]['pH'] if measurements[0]['pH'] is not None else 6.5
        final_pH = measurements[-1]['pH'] if measurements[-1]['pH'] is not None else 4.5
        
        # 能量释放量（简化计算）
        energy_release = (initial_pH - final_pH) * 100  # 单位：任意单位
        
        # 代谢效率计算
        if len(measurements) >= 2:
            duration = measurements[-1]['time'] - measurements[0]['time']
        else:
            duration = 6
        efficiency = energy_release / duration
        
        self.data[experiment_name]['analysis_results']['energy_balance'] = {
            'energy_release': energy_release,
            'duration': duration,
            'efficiency': efficiency
        }
        
        print(f"已计算 {experiment_name} 的能量平衡，能量释放: {energy_release:.2f}, 效率: {efficiency:.2f}")
        return {'energy_release': energy_release, 'efficiency': efficiency}
    
    def calculate_metabolic_heat(self, experiment_name):
        """计算代谢热（哈密顿量的一部分）"""
        if experiment_name not in self.data:
            print(f"实验 {experiment_name} 不存在")
            return None
        
        # 简化模型：代谢热与能量释放成正比
        if 'energy_balance' in self.data[experiment_name]['analysis_results']:
            energy_release = self.data[experiment_name]['analysis_results']['energy_balance']['energy_release']
            metabolic_heat = energy_release * 0.8  # 假设80%的能量转化为热
            
            self.data[experiment_name]['analysis_results']['metabolic_heat'] = metabolic_heat
            print(f"已计算 {experiment_name} 的代谢热: {metabolic_heat:.2f}")
            return metabolic_heat
        else:
            print(f"请先计算能量平衡")
            return None
    
    def calculate_minimal_action_path(self, experiment_name):
        """计算最小作用量路径（拉格朗日量）"""
        if experiment_name not in self.data:
            print(f"实验 {experiment_name} 不存在")
            return None
        
        measurements = self.data[experiment_name]['measurements']
        times = [m['time'] for m in measurements]
        ph_values = [m['pH'] for m in measurements if m['pH'] is not None]
        
        if not ph_values:
            print(f"实验 {experiment_name} 没有pH数据")
            return None
        
        # 简化模型：计算作用量 S = ∫L dt，其中 L = 代谢耗散 - 可用自由能
        # 假设代谢耗散与pH变化率成正比，可用自由能与pH成正比
        action = 0
        for i in range(1, len(measurements)):
            if measurements[i]['pH'] is not None and measurements[i-1]['pH'] is not None:
                dt = measurements[i]['time'] - measurements[i-1]['time']
                dpH = measurements[i]['pH'] - measurements[i-1]['pH']
                
                # 代谢耗散（与pH变化率的平方成正比）
                dissipation = (dpH / dt) ** 2
                
                # 可用自由能（与pH成正比）
                free_energy = measurements[i]['pH']
                
                # 拉格朗日量
                L = dissipation - free_energy
                
                # 作用量
                action += L * dt
        
        self.data[experiment_name]['analysis_results']['minimal_action'] = action
        print(f"已计算 {experiment_name} 的最小作用量: {action:.2f}")
        return action
    
    def analyze_protein_gelation(self, experiment_name):
        """分析蛋白凝胶过程（熵驱动）"""
        if experiment_name not in self.data:
            print(f"实验 {experiment_name} 不存在")
            return None
        
        measurements = self.data[experiment_name]['measurements']
        viscosities = [m['viscosity'] for m in measurements if m['viscosity'] is not None]
        times = [m['time'] for m in measurements if m['viscosity'] is not None]
        
        if not viscosities:
            print(f"实验 {experiment_name} 没有粘度数据")
            return None
        
        # 假设粘度与蛋白凝胶程度成正比，凝胶过程是熵驱动的
        # 计算熵变
        initial_viscosity = viscosities[0]
        final_viscosity = viscosities[-1]
        
        # 简化模型：熵变与粘度变化的对数成正比
        entropy_change = np.log(final_viscosity / initial_viscosity) * 10
        
        self.data[experiment_name]['analysis_results']['protein_gelation'] = {
            'entropy_change': entropy_change,
            'initial_viscosity': initial_viscosity,
            'final_viscosity': final_viscosity
        }
        
        print(f"已分析 {experiment_name} 的蛋白凝胶过程，熵变: {entropy_change:.2f}")
        return entropy_change
    
    def generate_white_box_report(self, experiment_name):
        """生成白盒分析报告"""
        if experiment_name not in self.data:
            print(f"实验 {experiment_name} 不存在")
            return
        
        results = self.data[experiment_name]['analysis_results']
        
        print(f"\n===== {experiment_name} 白盒分析报告 =====")
        
        if 'lactose_consumption' in results:
            print("\n乳糖消耗分析:")
            print(f"  速率常数: {results['lactose_consumption']['rate_constant']:.4f}")
            print(f"  最终消耗率: {results['lactose_consumption']['consumption'][-1]:.2f}%")
        
        if 'energy_balance' in results:
            print("\n能量平衡分析:")
            print(f"  能量释放: {results['energy_balance']['energy_release']:.2f}")
            print(f"  发酵时间: {results['energy_balance']['duration']:.2f} 小时")
            print(f"  代谢效率: {results['energy_balance']['efficiency']:.2f}")
        
        if 'metabolic_heat' in results:
            print("\n代谢热分析:")
            print(f"  代谢热: {results['metabolic_heat']:.2f}")
        
        if 'minimal_action' in results:
            print("\n最小作用量分析:")
            print(f"  作用量: {results['minimal_action']:.2f}")
        
        if 'protein_gelation' in results:
            print("\n蛋白凝胶分析:")
            print(f"  熵变: {results['protein_gelation']['entropy_change']:.2f}")
            print(f"  初始粘度: {results['protein_gelation']['initial_viscosity']}")
            print(f"  最终粘度: {results['protein_gelation']['final_viscosity']}")
        
        print("\n===== 报告结束 =====")
    
    def plot_analysis_results(self, experiment_name):
        """绘制分析结果"""
        if experiment_name not in self.data:
            print(f"实验 {experiment_name} 不存在")
            return
        
        results = self.data[experiment_name]['analysis_results']
        measurements = self.data[experiment_name]['measurements']
        times = [m['time'] for m in measurements]
        
        plt.figure(figsize=(15, 12))
        
        # 绘制乳糖消耗曲线
        if 'lactose_consumption' in results:
            plt.subplot(3, 2, 1)
            plt.plot(results['lactose_consumption']['times'], results['lactose_consumption']['consumption'], 'o-', label='实际消耗')
            plt.plot(results['lactose_consumption']['fit_times'], results['lactose_consumption']['fit_consumption'], '-', label='拟合曲线')
            plt.xlabel('时间 (小时)')
            plt.ylabel('乳糖消耗 (%)')
            plt.title('乳糖消耗曲线')
            plt.legend()
            plt.grid(True)
        
        # 绘制pH变化曲线
        plt.subplot(3, 2, 2)
        ph_values = [m['pH'] for m in measurements if m['pH'] is not None]
        ph_times = [m['time'] for m in measurements if m['pH'] is not None]
        if ph_values:
            plt.plot(ph_times, ph_values, 'o-')
            plt.xlabel('时间 (小时)')
            plt.ylabel('pH值')
            plt.title('pH值变化曲线')
            plt.grid(True)
        
        # 绘制粘度变化曲线
        plt.subplot(3, 2, 3)
        viscosity_values = [m['viscosity'] for m in measurements if m['viscosity'] is not None]
        viscosity_times = [m['time'] for m in measurements if m['viscosity'] is not None]
        if viscosity_values:
            plt.plot(viscosity_times, viscosity_values, 'o-')
            plt.xlabel('时间 (小时)')
            plt.ylabel('粘度')
            plt.title('粘度变化曲线')
            plt.grid(True)
        
        # 绘制滴定酸度变化曲线
        plt.subplot(3, 2, 4)
        acidity_values = [m['titratable_acidity'] for m in measurements if m['titratable_acidity'] is not None]
        acidity_times = [m['time'] for m in measurements if m['titratable_acidity'] is not None]
        if acidity_values:
            plt.plot(acidity_times, acidity_values, 'o-')
            plt.xlabel('时间 (小时)')
            plt.ylabel('滴定酸度')
            plt.title('滴定酸度变化曲线')
            plt.grid(True)
        
        # 绘制风味评分曲线
        plt.subplot(3, 2, 5)
        flavor_values = [m['flavor'] for m in measurements if m['flavor'] is not None]
        flavor_times = [m['time'] for m in measurements if m['flavor'] is not None]
        if flavor_values:
            plt.plot(flavor_times, flavor_values, 'o-')
            plt.xlabel('时间 (小时)')
            plt.ylabel('风味评分')
            plt.title('风味评分变化曲线')
            plt.grid(True)
        
        plt.tight_layout()
        plt.savefig(f'{experiment_name}_白盒分析结果.png')
        print(f"\n分析结果已保存为 '{experiment_name}_白盒分析结果.png'")


def main():
    print("===== 阶段2：黑盒+白盒双验证 =====\n")
    print("本工具用于分析代谢通路、酶效率和能量结构\n")
    
    # 创建分析实例
    analysis = WhiteBoxAnalysis()
    
    # 模拟实验数据
    measurements = [
        {'time': 0, 'pH': 6.5, 'titratable_acidity': 10, 'viscosity': 100, 'flavor': 1},
        {'time': 1, 'pH': 6.3, 'titratable_acidity': 15, 'viscosity': 150, 'flavor': 2},
        {'time': 2, 'pH': 6.0, 'titratable_acidity': 25, 'viscosity': 250, 'flavor': 3},
        {'time': 3, 'pH': 5.7, 'titratable_acidity': 35, 'viscosity': 350, 'flavor': 4},
        {'time': 4, 'pH': 5.4, 'titratable_acidity': 45, 'viscosity': 450, 'flavor': 5},
        {'time': 5, 'pH': 5.1, 'titratable_acidity': 55, 'viscosity': 550, 'flavor': 6},
        {'time': 6, 'pH': 4.8, 'titratable_acidity': 65, 'viscosity': 650, 'flavor': 7}
    ]
    
    environmental_data = [
        {'time': 0, 'temperature_fluctuation': "±0.5°C", 'stirring': "未搅拌", 'activation_status': "已活化"},
        {'time': 1, 'temperature_fluctuation': "±0.3°C", 'stirring': "轻微搅拌", 'activation_status': "正常"},
        {'time': 2, 'temperature_fluctuation': "±0.4°C", 'stirring': "轻微搅拌", 'activation_status': "正常"},
        {'time': 3, 'temperature_fluctuation': "±0.2°C", 'stirring': "轻微搅拌", 'activation_status': "正常"},
        {'time': 4, 'temperature_fluctuation': "±0.3°C", 'stirring': "轻微搅拌", 'activation_status': "正常"},
        {'time': 5, 'temperature_fluctuation': "±0.2°C", 'stirring': "轻微搅拌", 'activation_status': "正常"},
        {'time': 6, 'temperature_fluctuation': "±0.3°C", 'stirring': "轻微搅拌", 'activation_status': "正常"}
    ]
    
    # 加载数据
    print("步骤1: 加载实验数据")
    analysis.load_experiment_data("对照实验1", measurements, environmental_data)
    
    # 分析数据
    print("\n步骤2: 分析数据")
    analysis.calculate_lactose_consumption("对照实验1")
    analysis.calculate_energy_balance("对照实验1")
    analysis.calculate_metabolic_heat("对照实验1")
    analysis.calculate_minimal_action_path("对照实验1")
    analysis.analyze_protein_gelation("对照实验1")
    
    # 生成报告
    print("\n步骤3: 生成报告")
    analysis.generate_white_box_report("对照实验1")
    
    # 绘制结果
    print("\n步骤4: 绘制分析结果")
    analysis.plot_analysis_results("对照实验1")
    
    print("\n===== 分析完成 =====")
    print("白盒分析结果已生成，可以与黑盒数据结合进行综合评估")

if __name__ == "__main__":
    main()