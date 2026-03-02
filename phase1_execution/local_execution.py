#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段1：底层劳动力补齐
本地执行层工具
用于日常对照实验和数据收集
"""

import time
import datetime
import csv
import json

class LocalExecution:
    def __init__(self):
        self.experiments = []
        self.data = {}
    
    def setup_experiment(self, name, temperature, milk_amount=500, strain=None):
        """设置实验参数"""
        experiment = {
            'name': name,
            'temperature': temperature,
            'milk_amount': milk_amount,
            'strain': strain,
            'start_time': None,
            'end_time': None,
            'measurements': [],
            'environmental_data': [],  # 环境数据，如温度波动、搅拌情况等
            'raw_material_info': {}  # 原料信息
        }
        self.experiments.append(experiment)
        self.data[name] = experiment
        return experiment
    
    def record_raw_material(self, experiment_name, milk_brand, milk_batch, strain_brand, strain_batch):
        """记录原料信息"""
        if experiment_name in self.data:
            self.data[experiment_name]['raw_material_info'] = {
                'milk_brand': milk_brand,
                'milk_batch': milk_batch,
                'strain_brand': strain_brand,
                'strain_batch': strain_batch
            }
            print(f"记录 {experiment_name} 的原料信息")
        else:
            print(f"实验 {experiment_name} 不存在")
    
    def record_environmental_data(self, experiment_name, time_point, temperature_fluctuation, stirring, activation_status):
        """记录环境数据"""
        if experiment_name in self.data:
            env_data = {
                'time': time_point,
                'temperature_fluctuation': temperature_fluctuation,  # 温度波动范围
                'stirring': stirring,  # 搅拌情况
                'activation_status': activation_status  # 菌种活化状态
            }
            self.data[experiment_name]['environmental_data'].append(env_data)
            print(f"记录 {experiment_name} 在 {time_point} 小时的环境数据")
        else:
            print(f"实验 {experiment_name} 不存在")
    
    def record_measurement(self, experiment_name, time_point, pH=None, titratable_acidity=None, viscosity=None, flavor=None):
        """记录测量数据"""
        if experiment_name in self.data:
            measurement = {
                'time': time_point,
                'pH': pH,
                'titratable_acidity': titratable_acidity,  # 滴定酸度
                'viscosity': viscosity,  # 粘度
                'flavor': flavor  # 风味评分
            }
            self.data[experiment_name]['measurements'].append(measurement)
            print(f"记录 {experiment_name} 在 {time_point} 小时的数据: pH={pH}, 滴定酸度={titratable_acidity}, 粘度={viscosity}, 风味={flavor}")
        else:
            print(f"实验 {experiment_name} 不存在")
    
    def start_experiment(self, experiment_name):
        """开始实验"""
        if experiment_name in self.data:
            self.data[experiment_name]['start_time'] = datetime.datetime.now()
            print(f"实验 {experiment_name} 已开始，温度: {self.data[experiment_name]['temperature']}°C")
        else:
            print(f"实验 {experiment_name} 不存在")
    
    def end_experiment(self, experiment_name):
        """结束实验"""
        if experiment_name in self.data:
            self.data[experiment_name]['end_time'] = datetime.datetime.now()
            print(f"实验 {experiment_name} 已结束")
        else:
            print(f"实验 {experiment_name} 不存在")
    
    def export_to_csv(self, experiment_name, filename):
        """导出数据到CSV文件"""
        if experiment_name not in self.data:
            print(f"实验 {experiment_name} 不存在")
            return
        
        exp = self.data[experiment_name]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['时间', 'pH', '滴定酸度', '粘度', '风味', '温度波动', '搅拌情况', '活化状态']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            # 合并测量数据和环境数据
            measurements_dict = {m['time']: m for m in exp['measurements']}
            env_data_dict = {e['time']: e for e in exp['environmental_data']}
            
            all_times = sorted(set(list(measurements_dict.keys()) + list(env_data_dict.keys())))
            
            for t in all_times:
                row = {
                    '时间': t,
                    'pH': measurements_dict.get(t, {}).get('pH', ''),
                    '滴定酸度': measurements_dict.get(t, {}).get('titratable_acidity', ''),
                    '粘度': measurements_dict.get(t, {}).get('viscosity', ''),
                    '风味': measurements_dict.get(t, {}).get('flavor', ''),
                    '温度波动': env_data_dict.get(t, {}).get('temperature_fluctuation', ''),
                    '搅拌情况': env_data_dict.get(t, {}).get('stirring', ''),
                    '活化状态': env_data_dict.get(t, {}).get('activation_status', '')
                }
                writer.writerow(row)
        
        print(f"实验 {experiment_name} 的数据已导出到 {filename}")
    
    def export_to_json(self, experiment_name, filename):
        """导出数据到JSON文件"""
        if experiment_name not in self.data:
            print(f"实验 {experiment_name} 不存在")
            return
        
        exp = self.data[experiment_name]
        
        # 转换为可序列化的格式
        export_data = {
            'name': exp['name'],
            'temperature': exp['temperature'],
            'milk_amount': exp['milk_amount'],
            'strain': exp['strain'],
            'start_time': exp['start_time'].isoformat() if exp['start_time'] else None,
            'end_time': exp['end_time'].isoformat() if exp['end_time'] else None,
            'raw_material_info': exp['raw_material_info'],
            'measurements': exp['measurements'],
            'environmental_data': exp['environmental_data']
        }
        
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(export_data, jsonfile, ensure_ascii=False, indent=2)
        
        print(f"实验 {experiment_name} 的数据已导出到 {filename}")
    
    def generate_report(self, experiment_name):
        """生成实验报告"""
        if experiment_name not in self.data:
            print(f"实验 {experiment_name} 不存在")
            return
        
        exp = self.data[experiment_name]
        
        print(f"\n===== {experiment_name} 实验报告 =====")
        print(f"实验温度: {exp['temperature']}°C")
        print(f"牛奶量: {exp['milk_amount']}ml")
        print(f"菌种: {exp['strain']}")
        
        if exp['raw_material_info']:
            print("\n原料信息:")
            print(f"  牛奶品牌: {exp['raw_material_info'].get('milk_brand', '未知')}")
            print(f"  牛奶批次: {exp['raw_material_info'].get('milk_batch', '未知')}")
            print(f"  菌种品牌: {exp['raw_material_info'].get('strain_brand', '未知')}")
            print(f"  菌种批次: {exp['raw_material_info'].get('strain_batch', '未知')}")
        
        print("\n测量数据:")
        for m in exp['measurements']:
            print(f"  时间: {m['time']}h, pH: {m['pH']}, 滴定酸度: {m['titratable_acidity']}, 粘度: {m['viscosity']}, 风味: {m['flavor']}")
        
        print("\n环境数据:")
        for e in exp['environmental_data']:
            print(f"  时间: {e['time']}h, 温度波动: {e['temperature_fluctuation']}, 搅拌情况: {e['stirring']}, 活化状态: {e['activation_status']}")
        
        print("\n===== 报告结束 =====")


def main():
    print("===== 阶段1：底层劳动力补齐 =====\n")
    print("本工具用于日常对照实验和数据收集\n")
    
    # 创建执行实例
    execution = LocalExecution()
    
    # 设置实验
    print("步骤1: 设置实验参数")
    execution.setup_experiment("对照实验1", 42, strain="保加利亚乳杆菌")
    
    # 记录原料信息
    print("\n步骤2: 记录原料信息")
    execution.record_raw_material("对照实验1", "君乐宝", "2026022801", "商用菌粉", "20260201")
    
    # 开始实验
    print("\n步骤3: 开始实验")
    execution.start_experiment("对照实验1")
    
    # 记录数据
    print("\n步骤4: 记录数据")
    print("在发酵过程中，每隔1小时记录一次数据")
    
    # 模拟数据记录
    print("\n模拟数据记录中...")
    time.sleep(1)
    
    # 记录环境数据
    execution.record_environmental_data("对照实验1", 0, "±0.5°C", "未搅拌", "已活化")
    execution.record_environmental_data("对照实验1", 1, "±0.3°C", "轻微搅拌", "正常")
    execution.record_environmental_data("对照实验1", 2, "±0.4°C", "轻微搅拌", "正常")
    execution.record_environmental_data("对照实验1", 3, "±0.2°C", "轻微搅拌", "正常")
    execution.record_environmental_data("对照实验1", 4, "±0.3°C", "轻微搅拌", "正常")
    execution.record_environmental_data("对照实验1", 5, "±0.2°C", "轻微搅拌", "正常")
    execution.record_environmental_data("对照实验1", 6, "±0.3°C", "轻微搅拌", "正常")
    
    # 记录测量数据
    execution.record_measurement("对照实验1", 0, pH=6.5, titratable_acidity=10, viscosity=100, flavor=1)
    execution.record_measurement("对照实验1", 1, pH=6.3, titratable_acidity=15, viscosity=150, flavor=2)
    execution.record_measurement("对照实验1", 2, pH=6.0, titratable_acidity=25, viscosity=250, flavor=3)
    execution.record_measurement("对照实验1", 3, pH=5.7, titratable_acidity=35, viscosity=350, flavor=4)
    execution.record_measurement("对照实验1", 4, pH=5.4, titratable_acidity=45, viscosity=450, flavor=5)
    execution.record_measurement("对照实验1", 5, pH=5.1, titratable_acidity=55, viscosity=550, flavor=6)
    execution.record_measurement("对照实验1", 6, pH=4.8, titratable_acidity=65, viscosity=650, flavor=7)
    
    # 结束实验
    execution.end_experiment("对照实验1")
    
    # 生成报告
    print("\n步骤5: 生成报告")
    execution.generate_report("对照实验1")
    
    # 导出数据
    print("\n步骤6: 导出数据")
    execution.export_to_csv("对照实验1", "对照实验1数据.csv")
    execution.export_to_json("对照实验1", "对照实验1数据.json")
    
    print("\n===== 执行完成 =====")
    print("数据已准备就绪，可以用于后续的白盒分析")

if __name__ == "__main__":
    main()