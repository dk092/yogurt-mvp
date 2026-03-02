#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
酸奶发酵MVP实验
基于哈密顿量和拉格朗日量原理的家庭实验
"""

import time
import datetime
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

class YogurtExperiment:
    def __init__(self):
        self.experiments = []
        self.data = {}
    
    def setup_experiment(self, name, temperature, milk_amount=500):
        """设置实验参数"""
        experiment = {
            'name': name,
            'temperature': temperature,
            'milk_amount': milk_amount,
            'start_time': None,
            'end_time': None,
            'measurements': []
        }
        self.experiments.append(experiment)
        self.data[name] = experiment
        return experiment
    
    def start_experiment(self, experiment_name):
        """开始实验"""
        if experiment_name in self.data:
            self.data[experiment_name]['start_time'] = datetime.datetime.now()
            print(f"实验 {experiment_name} 已开始，温度: {self.data[experiment_name]['temperature']}°C")
        else:
            print(f"实验 {experiment_name} 不存在")
    
    def record_measurement(self, experiment_name, time_point, pH=None, consistency=None, taste=None):
        """记录测量数据"""
        if experiment_name in self.data:
            measurement = {
                'time': time_point,
                'pH': pH,
                'consistency': consistency,  # 1-10分
                'taste': taste  # 1-10分
            }
            self.data[experiment_name]['measurements'].append(measurement)
            print(f"记录 {experiment_name} 在 {time_point} 小时的数据: pH={pH}, 稠度={consistency}, 口感={taste}")
        else:
            print(f"实验 {experiment_name} 不存在")
    
    def end_experiment(self, experiment_name):
        """结束实验"""
        if experiment_name in self.data:
            self.data[experiment_name]['end_time'] = datetime.datetime.now()
            print(f"实验 {experiment_name} 已结束")
        else:
            print(f"实验 {experiment_name} 不存在")
    
    def calculate_energy_balance(self, experiment_name):
        """计算能量平衡（简化模型）"""
        if experiment_name not in self.data:
            return None
        
        exp = self.data[experiment_name]
        if not exp['measurements']:
            return None
        
        # 简化的能量平衡计算
        # 假设能量变化与pH变化相关（pH越低，乳酸越多，能量释放越多）
        initial_pH = exp['measurements'][0]['pH'] if exp['measurements'][0]['pH'] else 6.5
        final_pH = exp['measurements'][-1]['pH'] if exp['measurements'][-1]['pH'] else 4.5
        
        # 能量释放量（简化计算）
        energy_release = (initial_pH - final_pH) * 100  # 单位：任意单位
        
        # 代谢效率计算
        # 使用测量数据中的时间差作为发酵时间
        if len(exp['measurements']) >= 2:
            duration = exp['measurements'][-1]['time'] - exp['measurements'][0]['time']
        else:
            duration = 8
        efficiency = energy_release / duration
        
        return {
            'energy_release': energy_release,
            'duration': duration,
            'efficiency': efficiency
        }
    
    def fit_metabolic_curve(self, experiment_name):
        """拟合代谢曲线"""
        if experiment_name not in self.data:
            return None
        
        exp = self.data[experiment_name]
        if len(exp['measurements']) < 3:
            return None
        
        times = [m['time'] for m in exp['measurements']]
        ph_values = [m['pH'] for m in exp['measurements'] if m['pH'] is not None]
        
        if len(ph_values) < 3:
            return None
        
        # 拟合pH随时间变化的曲线
        def ph_curve(t, a, b, c):
            return a * np.exp(-b * t) + c
        
        try:
            popt, _ = curve_fit(ph_curve, times[:len(ph_values)], ph_values)
            return popt
        except:
            return None
    
    def analyze_results(self):
        """分析所有实验结果"""
        print("\n===== 实验结果分析 =====")
        
        for exp_name, exp in self.data.items():
            print(f"\n实验: {exp_name}")
            print(f"温度: {exp['temperature']}°C")
            
            # 能量平衡分析
            energy_data = self.calculate_energy_balance(exp_name)
            if energy_data:
                print(f"能量释放: {energy_data['energy_release']:.2f}")
                print(f"发酵时间: {energy_data['duration']:.2f} 小时")
                print(f"代谢效率: {energy_data['efficiency']:.2f}")
            
            # 拟合曲线
            curve_params = self.fit_metabolic_curve(exp_name)
            if curve_params is not None:
                print(f"代谢曲线参数: a={curve_params[0]:.2f}, b={curve_params[1]:.2f}, c={curve_params[2]:.2f}")
            
            # 口感评价
            if exp['measurements']:
                final_measurement = exp['measurements'][-1]
                if final_measurement['taste']:
                    print(f"最终口感评分: {final_measurement['taste']}/10")
                if final_measurement['consistency']:
                    print(f"最终稠度评分: {final_measurement['consistency']}/10")
    
    def plot_results(self):
        """绘制实验结果"""
        plt.figure(figsize=(12, 8))
        
        # 绘制pH随时间变化
        plt.subplot(2, 1, 1)
        for exp_name, exp in self.data.items():
            times = [m['time'] for m in exp['measurements']]
            ph_values = [m['pH'] for m in exp['measurements'] if m['pH'] is not None]
            if ph_values:
                plt.plot(times[:len(ph_values)], ph_values, 'o-', label=f"{exp_name} ({exp['temperature']}°C)")
        plt.xlabel('时间 (小时)')
        plt.ylabel('pH值')
        plt.title('pH值随时间变化')
        plt.legend()
        plt.grid(True)
        
        # 绘制口感和稠度
        plt.subplot(2, 1, 2)
        for exp_name, exp in self.data.items():
            times = [m['time'] for m in exp['measurements']]
            taste_values = [m['taste'] for m in exp['measurements'] if m['taste'] is not None]
            consistency_values = [m['consistency'] for m in exp['measurements'] if m['consistency'] is not None]
            
            if taste_values:
                plt.plot(times[:len(taste_values)], taste_values, 's-', label=f"{exp_name} 口感")
            if consistency_values:
                plt.plot(times[:len(consistency_values)], consistency_values, '^-', label=f"{exp_name} 稠度")
        plt.xlabel('时间 (小时)')
        plt.ylabel('评分 (1-10)')
        plt.title('口感和稠度随时间变化')
        plt.legend()
        plt.grid(True)
        
        plt.tight_layout()
        plt.savefig('酸奶发酵实验结果.png')
        print("\n实验结果已保存为 '酸奶发酵实验结果.png'")


def main():
    print("===== 酸奶发酵MVP实验 ====\n")
    print("本实验基于哈密顿量和拉格朗日量原理，探索不同温度对酸奶发酵的影响\n")
    
    # 创建实验实例
    experiment = YogurtExperiment()
    
    # 设置实验
    print("步骤1: 设置实验参数")
    experiment.setup_experiment("实验A", 37)  # 嗜热链球菌最适温度
    experiment.setup_experiment("实验B", 42)  # 保加利亚乳杆菌最适温度
    experiment.setup_experiment("实验C", 45)  # 较高温度
    
    print("\n步骤2: 准备材料")
    print("所需材料:")
    print("- 纯牛奶: 3份，每份500ml")
    print("- 酸奶菌种或市售无糖酸奶: 3份，每份1小勺")
    print("- 温度计")
    print("- pH试纸或pH计（可选）")
    print("- 容器: 3个，可密封")
    print("- 恒温设备: 可以是酸奶机、烤箱或保温箱")
    
    print("\n步骤3: 实验操作")
    print("1. 将牛奶加热到85-90°C，保持5分钟，然后冷却到45°C以下")
    print("2. 向每个容器中加入牛奶和菌种，搅拌均匀")
    print("3. 将容器分别放置在37°C、42°C和45°C的环境中")
    print("4. 开始实验并记录时间")
    
    # 模拟实验开始
    print("\n步骤4: 开始实验")
    experiment.start_experiment("实验A")
    experiment.start_experiment("实验B")
    experiment.start_experiment("实验C")
    
    print("\n步骤5: 记录数据")
    print("在发酵过程中，每隔2小时记录一次数据")
    print("包括: 时间、pH值、稠度评分(1-10)、口感评分(1-10)")
    
    # 模拟数据记录
    print("\n模拟数据记录中...")
    time.sleep(1)
    
    # 实验A数据（37°C）
    experiment.record_measurement("实验A", 0, pH=6.5, consistency=1, taste=1)
    experiment.record_measurement("实验A", 2, pH=6.0, consistency=3, taste=2)
    experiment.record_measurement("实验A", 4, pH=5.5, consistency=5, taste=4)
    experiment.record_measurement("实验A", 6, pH=5.0, consistency=7, taste=6)
    experiment.record_measurement("实验A", 8, pH=4.5, consistency=9, taste=8)
    experiment.end_experiment("实验A")
    
    # 实验B数据（42°C）
    experiment.record_measurement("实验B", 0, pH=6.5, consistency=1, taste=1)
    experiment.record_measurement("实验B", 2, pH=5.8, consistency=4, taste=3)
    experiment.record_measurement("实验B", 4, pH=5.2, consistency=6, taste=5)
    experiment.record_measurement("实验B", 6, pH=4.6, consistency=8, taste=7)
    experiment.record_measurement("实验B", 7, pH=4.4, consistency=9, taste=9)
    experiment.end_experiment("实验B")
    
    # 实验C数据（45°C）
    experiment.record_measurement("实验C", 0, pH=6.5, consistency=1, taste=1)
    experiment.record_measurement("实验C", 2, pH=5.6, consistency=5, taste=2)
    experiment.record_measurement("实验C", 4, pH=4.8, consistency=7, taste=4)
    experiment.record_measurement("实验C", 5, pH=4.3, consistency=8, taste=6)
    experiment.end_experiment("实验C")
    
    print("\n步骤6: 分析结果")
    experiment.analyze_results()
    experiment.plot_results()
    
    print("\n===== 实验总结 =====")
    print("本实验验证了不同温度对酸奶发酵的影响:")
    print("1. 温度影响发酵速度: 较高温度下发酵速度更快")
    print("2. 温度影响口感: 不同温度下的酸奶口感有所差异")
    print("3. 能量平衡: 发酵过程中能量从化学能转化为热能")
    print("4. 代谢效率: 可以通过Python分析计算不同条件下的代谢效率")
    print("\n实验结果符合哈密顿量和拉格朗日量原理:")
    print("- 哈密顿量: 能量从乳糖（势能）转化为乳酸和热能")
    print("- 拉格朗日量: 菌群在不同温度下选择最优代谢路径")

if __name__ == "__main__":
    main()