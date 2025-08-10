#!/usr/bin/env python3
"""
批量修复论文标签的完整脚本
支持分批处理、进度跟踪、结果合并和详细的进度条显示
"""

import os
import subprocess
import shutil
import time
from datetime import datetime


def create_backup():
    """创建数据备份"""
    print("📦 创建数据备份...")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = f"data/fuzzingData_backup_{timestamp}.ts"
    
    if not os.path.exists('data'):
        print("❌ 错误: data目录不存在")
        return None
    
    shutil.copy2('data/fuzzingData.ts', backup_file)
    print(f"✅ 已创建备份: {backup_file}")
    return backup_file

def run_enhancement_batch(start_index, limit, output_file, batch_index=0):
    """运行一个批次的标签增强"""
    cmd = [
        'python', 'update_paper_tags.py',
        '--start-index', str(start_index),
        '--limit', str(limit),
        '--papers-only',
        '--output', output_file
    ]
    
    batch_start = start_index
    batch_end = start_index + limit - 1
    batch_name = f"批次 {batch_index + 1}"
    
    print(f"\n🔄 开始处理 {batch_name}: 论文 {batch_start}-{batch_end} (共{limit}篇)")
    print(f"   命令: {' '.join(cmd)}")
    
    start_time = time.time()
    
    # 运行子进程并直接显示输出
    try:
        result = subprocess.run(cmd, capture_output=False, text=True, check=True)
        elapsed_time = time.time() - start_time
        
        # 从输出文件中获取处理结果
        try:
            with open(output_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # 计算增强的论文数量（通过检查是否有_ai_tags字段）
            enhanced_count = content.count('_ai_tags')
            
            print(f"✅ {batch_name} 完成 (耗时: {elapsed_time:.1f}秒)")
            print(f"   增强论文数: {enhanced_count}/{limit}")
            return enhanced_count, ""
            
        except Exception as e:
            print(f"⚠️ 无法读取输出文件: {e}")
            print(f"✅ {batch_name} 完成 (耗时: {elapsed_time:.1f}秒)")
            return limit, ""
            
    except subprocess.CalledProcessError as e:
        elapsed_time = time.time() - start_time
        print(f"❌ {batch_name} 失败 (耗时: {elapsed_time:.1f}秒)")
        print(f"   返回码: {e.returncode}")
        if e.stderr:
            print(f"   错误信息: {e.stderr}")
        return 0, str(e)
    except Exception as e:
        elapsed_time = time.time() - start_time
        print(f"❌ {batch_name} 异常 (耗时: {elapsed_time:.1f}秒)")
        print(f"   错误: {e}")
        return 0, str(e)

def merge_batch_files(batch_files, output_file):
    """合并多个批次的文件"""
    print("开始合并批次文件...")
    
    # 读取第一个批次作为基础
    with open(batch_files[0], 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取开头部分
    start_marker = 'export const fuzzingData: FuzzingItem[] = ['
    end_marker = '];'
    
    start_idx = content.find(start_marker) + len(start_marker)
    end_idx = content.rfind(end_marker)
    
    header = content[:start_idx]
    
    # 收集所有数据项
    all_items = []
    
    for batch_file in batch_files:
        with open(batch_file, 'r', encoding='utf-8') as f:
            batch_content = f.read()
        
        # 提取数据项
        batch_start = batch_content.find(start_marker) + len(start_marker)
        batch_end = batch_content.rfind(end_marker)
        
        if batch_start != -1 and batch_end != -1:
            batch_items = batch_content[batch_start:batch_end].strip()
            if batch_items:
                items = [item.strip() for item in batch_items.split('},\n  {') if item.strip()]
                all_items.extend(items)
    
    # 生成合并后的文件
    merged_content = header + '\n' + ',\n  '.join(all_items) + '\n];\n'
    
    # 写入输出文件
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(merged_content)
    
    print(f"✓ 合并完成，生成文件: {output_file}")
    print(f"  总论文数: {len(all_items)}")

def verify_enhancement(output_file):
    """验证增强效果"""
    print("验证增强效果...")
    
    # 统计增强前后的标签数量
    cmd = f'python diagnose_tag_issues.py'
    result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
    
    if result.returncode == 0:
        print("✓ 验证完成")
        print(result.stdout)
    else:
        print(f"✗ 验证失败: {result.stderr}")

def main():
    """主函数"""
    print("🚀 === 批量论文标签修复流程 ===")
    print()
    
    # 1. 创建备份
    print("📦 步骤1: 创建数据备份")
    backup_file = create_backup()
    if not backup_file:
        return
    
    print()
    
    # 2. 配置批次处理
    batch_configs = [
        (0, 300, 'data/batch1_enhanced.ts'),    # 第一批：300篇
        (300, 300, 'data/batch2_enhanced.ts'),  # 第二批：300篇  
        (600, 300, 'data/batch3_enhanced.ts'),  # 第三批：300篇
        (900, 230, 'data/batch4_enhanced.ts'),  # 第四批：剩余230篇
    ]
    
    # 计算总论文数
    total_papers = sum(limit for _, limit, _ in batch_configs)
    
    print("📋 步骤2: 批次处理配置")
    print(f"📊 总论文数: {total_papers}篇")
    print("📋 批次配置:")
    for i, (start, limit, output) in enumerate(batch_configs):
        end = start + limit - 1
        percentage = (limit / total_papers) * 100
        print(f"  📁 批次{i+1}: {start}-{end} ({limit}篇, {percentage:.1f}%) -> {output}")
    print()
    
    # 3. 执行批次处理
    print("🔄 步骤3: 开始批次处理")
    batch_files = []
    total_enhanced = 0
    
    for i, (start, limit, output_file) in enumerate(batch_configs):
        print(f"\n{'='*60}")
        print(f"📂 处理批次 {i+1}/{len(batch_configs)}")
        print('='*60)
        
        # 运行当前批次
        enhanced_count, error = run_enhancement_batch(start, limit, output_file, i)
        
        if enhanced_count > 0:
            batch_files.append(output_file)
            total_enhanced += enhanced_count
            
            batch_percentage = (enhanced_count / limit) * 100
            print(f"✅ 批次{i+1}成功: 增强了 {enhanced_count}/{limit} 篇论文 ({batch_percentage:.1f}%)")
        else:
            print(f"❌ 批次{i+1}失败，跳过合并")
            if error:
                print(f"   错误: {error}")
        
        # 批次间短暂暂停，让用户看到进度
        if i < len(batch_configs) - 1:
            print(f"⏳ 准备处理下一批次...")
            time.sleep(2)
    
    try:
        print(f"\n📊 批次处理总结")
        print(f"   成功批次: {len(batch_files)}/{len(batch_configs)}")
        print(f"   总增强论文: {total_enhanced}/{total_papers}")
        success_rate = (total_enhanced / total_papers) * 100
        print(f"   成功率: {success_rate:.1f}%")
        print()
            
        # 4. 合并批次文件（如果成功处理了多个批次）
        if len(batch_files) > 1:
            print("🔄 步骤4: 合并批次文件")
            final_output = 'data/fuzzingData_enhanced.ts'
            merge_batch_files(batch_files, final_output)
        elif len(batch_files) == 1:
            print("📦 步骤4: 只有一个批次，重命名文件")
            final_output = batch_files[0]
            if final_output != 'data/fuzzingData_enhanced.ts':
                shutil.move(final_output, 'data/fuzzingData_enhanced.ts')
                final_output = 'data/fuzzingData_enhanced.ts'
        else:
            print("❌ 步骤4: 没有成功处理的批次")
            return
        
        # 5. 验证增强效果
        print("\n🔍 步骤5: 验证增强效果")
        verify_enhancement(final_output)
        
        # 6. 完成总结
        print("\n" + "="*60)
        print("🎉 === 修复流程完成 ===")
        print("="*60)
        print(f"📦 原始备份: {backup_file}")
        print(f"📄 增强文件: {final_output}")
        print(f"✅ 总增强论文: {total_enhanced}")
        print(f"📈 成功率: {success_rate:.1f}%")
        
        # 7. 提供后续操作建议
        print("\n📋 后续操作建议:")
        if total_enhanced >= total_papers * 0.8:  # 如果成功率 > 80%
            print("✅ 增强效果良好，可以考虑替换原始文件:")
            print(f"   💾 备份当前文件: cp data/fuzzingData.ts data/fuzzingData_original.ts")
            print(f"   🔄 替换为增强文件: mv {final_output} data/fuzzingData.ts")
            print(f"   📝 验证应用效果: npm run dev")
        elif total_enhanced >= total_papers * 0.5:  # 如果成功率 > 50%
            print("⚠️ 增强效果中等，建议:")
            print("   1. 手动检查部分增强结果")
            print("   2. 确认Ollama服务稳定性")
            print("   3. 考虑重新运行失败的批次")
        else:
            print("❌ 增强效果有限，建议:")
            print("   1. 检查Ollama服务是否正常运行: ollama list")
            print("   2. 尝试使用更大的模型: --model llama3:8b")
            print("   3. 检查网络连接")
            print("   4. 减少批次大小: --limit 50")
            print("   5. 手动检查部分结果质量")
        
        print(f"\n💡 提示: 可以使用以下命令验证增强效果:")
        print(f"   python verify_enhancement.py")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断处理")
        print("📝 中断前的处理结果已保存，可以稍后继续处理")
        
    except Exception as e:
        print(f"\n❌ 处理过程中出现错误: {e}")

if __name__ == "__main__":
    main()