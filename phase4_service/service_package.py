#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段4：卖方服务包 + 本地对接员
服务包管理和本地对接工具
用于提供「菌种+模型+工艺+现场+维护」整套系统
"""

import time
import datetime
import json
import csv

class ServicePackage:
    def __init__(self):
        self.clients = {}
        self.service_records = []
    
    def add_client(self, client_name, contact_person, contact_info):
        """添加客户"""
        client = {
            'name': client_name,
            'contact_person': contact_person,
            'contact_info': contact_info,
            'services': [],
            'batch_records': [],
            'abnormal_records': []
        }
        self.clients[client_name] = client
        print(f"已添加客户: {client_name}")
        return client
    
    def add_service(self, client_name, service_type, start_date, end_date, price):
        """添加服务"""
        if client_name not in self.clients:
            print(f"客户 {client_name} 不存在")
            return None
        
        service = {
            'service_type': service_type,
            'start_date': start_date,
            'end_date': end_date,
            'price': price,
            'status': 'active',
            'id': f"S{int(time.time())}"
        }
        
        self.clients[client_name]['services'].append(service)
        print(f"已为 {client_name} 添加服务: {service_type}")
        return service
    
    def record_batch(self, client_name, batch_id, date, strain_used, temperature, duration, pH, quality_score):
        """记录批次信息"""
        if client_name not in self.clients:
            print(f"客户 {client_name} 不存在")
            return None
        
        batch_record = {
            'batch_id': batch_id,
            'date': date,
            'strain_used': strain_used,
            'temperature': temperature,
            'duration': duration,
            'pH': pH,
            'quality_score': quality_score,
            'status': 'normal' if quality_score >= 7 else 'abnormal'
        }
        
        self.clients[client_name]['batch_records'].append(batch_record)
        
        if batch_record['status'] == 'abnormal':
            self.record_abnormal(client_name, batch_id, f"质量评分过低: {quality_score}")
        
        print(f"已记录 {client_name} 的批次: {batch_id}")
        return batch_record
    
    def record_abnormal(self, client_name, batch_id, issue_description):
        """记录异常情况"""
        if client_name not in self.clients:
            print(f"客户 {client_name} 不存在")
            return None
        
        abnormal_record = {
            'batch_id': batch_id,
            'date': datetime.datetime.now().strftime('%Y-%m-%d'),
            'issue_description': issue_description,
            'status': 'unresolved',
            'resolution': None
        }
        
        self.clients[client_name]['abnormal_records'].append(abnormal_record)
        print(f"已记录 {client_name} 的异常: {batch_id}")
        return abnormal_record
    
    def resolve_abnormal(self, client_name, batch_id, resolution):
        """解决异常情况"""
        if client_name not in self.clients:
            print(f"客户 {client_name} 不存在")
            return None
        
        for record in self.clients[client_name]['abnormal_records']:
            if record['batch_id'] == batch_id and record['status'] == 'unresolved':
                record['status'] = 'resolved'
                record['resolution'] = resolution
                print(f"已解决 {client_name} 的异常: {batch_id}")
                return record
        
        print(f"未找到 {client_name} 的未解决异常: {batch_id}")
        return None
    
    def generate_monthly_report(self, client_name, month, year):
        """生成月度报告"""
        if client_name not in self.clients:
            print(f"客户 {client_name} 不存在")
            return None
        
        client = self.clients[client_name]
        
        # 筛选当月批次
        monthly_batches = []
        for batch in client['batch_records']:
            batch_date = datetime.datetime.strptime(batch['date'], '%Y-%m-%d')
            if batch_date.month == month and batch_date.year == year:
                monthly_batches.append(batch)
        
        # 筛选当月异常
        monthly_abnormal = []
        for abnormal in client['abnormal_records']:
            abnormal_date = datetime.datetime.strptime(abnormal['date'], '%Y-%m-%d')
            if abnormal_date.month == month and abnormal_date.year == year:
                monthly_abnormal.append(abnormal)
        
        # 计算统计信息
        total_batches = len(monthly_batches)
        normal_batches = len([b for b in monthly_batches if b['status'] == 'normal'])
        abnormal_batches = len([b for b in monthly_batches if b['status'] == 'abnormal'])
        
        avg_quality = 0
        if monthly_batches:
            avg_quality = sum([b['quality_score'] for b in monthly_batches]) / total_batches
        
        report = {
            'client': client_name,
            'month': month,
            'year': year,
            'total_batches': total_batches,
            'normal_batches': normal_batches,
            'abnormal_batches': abnormal_batches,
            'avg_quality': avg_quality,
            'batches': monthly_batches,
            'abnormal_records': monthly_abnormal
        }
        
        print(f"已生成 {client_name} {year}年{month}月的月度报告")
        print(f"  总批次: {total_batches}")
        print(f"  正常批次: {normal_batches}")
        print(f"  异常批次: {abnormal_batches}")
        print(f"  平均质量评分: {avg_quality:.2f}")
        
        return report
    
    def export_report(self, client_name, report, filename):
        """导出报告"""
        if client_name not in self.clients:
            print(f"客户 {client_name} 不存在")
            return
        
        # 导出为CSV
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['批次ID', '日期', '使用菌种', '温度', '时间', 'pH', '质量评分', '状态']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for batch in report['batches']:
                row = {
                    '批次ID': batch['batch_id'],
                    '日期': batch['date'],
                    '使用菌种': batch['strain_used'],
                    '温度': batch['temperature'],
                    '时间': batch['duration'],
                    'pH': batch['pH'],
                    '质量评分': batch['quality_score'],
                    '状态': batch['status']
                }
                writer.writerow(row)
        
        print(f"报告已导出到 {filename}")
    
    def simulate_local_operator(self, client_name):
        """模拟本地对接员工作"""
        if client_name not in self.clients:
            print(f"客户 {client_name} 不存在")
            return
        
        print(f"\n===== {client_name} 本地对接员工作模拟 =====")
        
        # 日常巡检
        print("1. 日常巡检")
        print("   - 检查发酵设备温度")
        print("   - 检查菌种活化情况")
        print("   - 检查原料质量")
        
        # 数据记录
        print("2. 数据记录")
        print("   - 记录批次信息")
        print("   - 记录环境参数")
        print("   - 记录质量指标")
        
        # 异常处理
        print("3. 异常处理")
        print("   - 识别异常情况")
        print("   - 采取应急措施")
        print("   - 上报并记录")
        
        # 培训指导
        print("4. 培训指导")
        print("   - 培训产线员工")
        print("   - 指导操作流程")
        print("   - 解答技术问题")
        
        # 定期报告
        print("5. 定期报告")
        print("   - 生成月度报告")
        print("   - 分析趋势")
        print("   - 提出改进建议")
        
        print("\n===== 模拟完成 =====")
    
    def calculate_service_fee(self, client_name):
        """计算服务费用"""
        if client_name not in self.clients:
            print(f"客户 {client_name} 不存在")
            return None
        
        client = self.clients[client_name]
        total_fee = 0
        
        for service in client['services']:
            if service['status'] == 'active':
                total_fee += service['price']
        
        print(f"{client_name} 的当前服务费用: {total_fee} 元")
        return total_fee


def main():
    print("===== 阶段4：卖方服务包 + 本地对接员 =====\n")
    print("本工具用于提供「菌种+模型+工艺+现场+维护」整套系统\n")
    
    # 创建服务包实例
    service = ServicePackage()
    
    # 添加客户
    print("步骤1: 添加客户")
    service.add_client("君乐宝", "张经理", "13800138000")
    
    # 添加服务
    print("\n步骤2: 添加服务")
    service.add_service("君乐宝", "年度技术服务", "2026-01-01", "2026-12-31", 120000)
    
    # 记录批次
    print("\n步骤3: 记录批次")
    service.record_batch("君乐宝", "B2026022801", "2026-02-28", "超级酸奶菌1号", 42, 6, 4.5, 9)
    service.record_batch("君乐宝", "B2026022802", "2026-02-28", "超级酸奶菌1号", 41, 6.5, 4.6, 8)
    service.record_batch("君乐宝", "B2026022803", "2026-02-28", "超级酸奶菌1号", 43, 5.5, 4.3, 6)  # 异常批次
    
    # 解决异常
    print("\n步骤4: 解决异常")
    service.resolve_abnormal("君乐宝", "B2026022803", "调整发酵温度至42°C，延长发酵时间至6小时")
    
    # 生成月度报告
    print("\n步骤5: 生成月度报告")
    report = service.generate_monthly_report("君乐宝", 2, 2026)
    
    # 导出报告
    print("\n步骤6: 导出报告")
    service.export_report("君乐宝", report, "君乐宝_202602月度报告.csv")
    
    # 模拟本地对接员
    print("\n步骤7: 模拟本地对接员工作")
    service.simulate_local_operator("君乐宝")
    
    # 计算服务费用
    print("\n步骤8: 计算服务费用")
    service.calculate_service_fee("君乐宝")
    
    print("\n===== 服务完成 =====")
    print("卖方服务包和本地对接员工作流程已模拟完成")

if __name__ == "__main__":
    main()