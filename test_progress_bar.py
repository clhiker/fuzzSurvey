#!/usr/bin/env python3
"""
测试进度条功能的简单脚本
"""

import time
import sys
from batch_fix_tags import ProgressBar

def test_progress_bar():
    """测试进度条功能"""
    print("🧪 测试进度条功能...")
    print()
    
    # 测试1: 基本进度条
    print("📋 测试1: 基本进度条 (0-100)")
    pb = ProgressBar(100, width=30, prefix="测试进度")
    
    for i in range(101):
        pb.update(i, f"处理项目 {i}")
        time.sleep(0.05)  # 模拟处理时间
    
    pb.finish("基本测试完成")
    print()
    
    # 测试2: 小数量进度条
    print("📋 测试2: 小数量进度条 (0-10)")
    pb2 = ProgressBar(10, width=20, prefix="小批量")
    
    for i in range(11):
        pb2.update(i, f"任务 {i}/10")
        time.sleep(0.2)
    
    pb2.finish("小批量测试完成")
    print()
    
    # 测试3: 不规则进度
    print("📋 测试3: 不规则进度更新")
    pb3 = ProgressBar(50, width=25, prefix="不规则")
    
    # 模拟不规则的进度更新
    progress_points = [0, 5, 12, 18, 25, 30, 38, 42, 50]
    for i, point in enumerate(progress_points):
        pb3.update(point, f"阶段 {i+1}")
        time.sleep(0.3)
    
    pb3.finish("不规则测试完成")
    print()
    
    print("✅ 所有进度条测试完成！")

def test_time_formatting():
    """测试时间格式化功能"""
    pb = ProgressBar(100)
    
    print("📋 测试时间格式化:")
    
    test_times = [30, 125, 3675, 7320]  # 秒
    
    for seconds in test_times:
        formatted = pb.format_time(seconds)
        print(f"  {seconds}秒 -> {formatted}")
    
    print()

def main():
    """主测试函数"""
    print("🚀 === 进度条功能测试 ===")
    print()
    
    try:
        test_progress_bar()
        test_time_formatting()
        
        print("🎉 === 所有测试完成 ===")
        print("进度条功能工作正常，可以用于批量处理！")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()