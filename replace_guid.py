#!/usr/bin/env python3
"""
GUID 替换工具
在转换后的 JSON 文件中替换 GUID
"""

import json
import re
from pathlib import Path

def replace_guid_in_json(file_path, old_guid, new_guid):
    """在 JSON 文件中替换 GUID"""
    file_path = Path(file_path)
    
    if not file_path.exists():
        print(f"❌ 文件不存在: {file_path}")
        return False
    
    print(f"📄 处理文件: {file_path.name}")
    print(f"📊 文件大小: {file_path.stat().st_size:,} 字节")
    
    try:
        # 读取文件
        print("📖 读取 JSON 文件...")
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 统计替换次数
        old_count = content.count(old_guid)
        print(f"🔍 找到 {old_count} 个旧 GUID: {old_guid}")
        
        if old_count == 0:
            print("ℹ️ 未找到需要替换的 GUID")
            return True
        
        # 执行替换
        print(f"🔄 替换为新 GUID: {new_guid}")
        new_content = content.replace(old_guid, new_guid)
        
        # 验证替换
        new_count = new_content.count(new_guid)
        remaining_old = new_content.count(old_guid)
        
        print(f"✅ 替换完成:")
        print(f"  - 新 GUID 出现次数: {new_count}")
        print(f"  - 剩余旧 GUID: {remaining_old}")
        
        # 创建备份
        backup_path = file_path.with_suffix('.json.backup')
        print(f"💾 创建备份: {backup_path.name}")
        with open(backup_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # 写入新文件
        print("💾 保存修改后的文件...")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print("✅ GUID 替换成功")
        return True
        
    except json.JSONDecodeError as e:
        print(f"❌ JSON 解析错误: {e}")
        return False
    except Exception as e:
        print(f"❌ 处理失败: {e}")
        return False

def replace_guid_in_text(file_path, old_guid, new_guid):
    """在文本文件中替换 GUID（用于非标准 JSON）"""
    file_path = Path(file_path)
    
    if not file_path.exists():
        print(f"❌ 文件不存在: {file_path}")
        return False
    
    print(f"📄 处理文件: {file_path.name}")
    
    try:
        # 读取文件
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 统计和替换
        old_count = content.count(old_guid)
        print(f"🔍 找到 {old_count} 个旧 GUID")
        
        if old_count == 0:
            print("ℹ️ 未找到需要替换的 GUID")
            return True
        
        # 创建备份
        backup_path = file_path.with_suffix(file_path.suffix + '.backup')
        with open(backup_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # 执行替换
        new_content = content.replace(old_guid, new_guid)
        
        # 写入文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print(f"✅ 替换了 {old_count} 个 GUID")
        return True
        
    except Exception as e:
        print(f"❌ 处理失败: {e}")
        return False

def main():
    print("🔧 Palworld GUID 替换工具")
    print("=" * 50)
    
    # GUID 信息
    old_guid = "D0B5E22C000000000000000000000000"
    new_guid = "AF88F72F000000000000000000000000"
    
    print(f"🎯 替换目标:")
    print(f"  旧 GUID: {old_guid}")
    print(f"  新 GUID: {new_guid}")
    print()
    
    # 文件路径
    base_path = Path("C:/Users/aoterniu/Downloads/Palworld.Early.Access.Plus.46Tr.Up06.27/FC2B3367C82F4D5882009BF4375EAC90")
    
    files_to_process = [
        base_path / "Level.sav.json",
        base_path / "Players" / f"{old_guid}.sav.json"
    ]
    
    success_count = 0
    
    for file_path in files_to_process:
        print(f"\n{'='*30}")
        if replace_guid_in_text(file_path, old_guid, new_guid):
            success_count += 1
        print(f"{'='*30}")
    
    print(f"\n🎉 处理完成!")
    print(f"✅ 成功处理: {success_count}/{len(files_to_process)} 个文件")
    
    if success_count == len(files_to_process):
        print("\n📋 下一步:")
        print("1. 检查修改后的 JSON 文件")
        print("2. 重命名玩家存档文件")
        print("3. 转换回 SAV 格式")
        
        # 重命名玩家文件
        old_player_json = base_path / "Players" / f"{old_guid}.sav.json"
        new_player_json = base_path / "Players" / f"{new_guid}.sav.json"
        
        if old_player_json.exists():
            try:
                old_player_json.rename(new_player_json)
                print(f"✅ 重命名玩家文件: {new_player_json.name}")
            except Exception as e:
                print(f"⚠️ 重命名失败: {e}")
                print(f"请手动重命名: {old_player_json} -> {new_player_json}")
    else:
        print("\n❌ 部分文件处理失败，请检查错误信息")

if __name__ == "__main__":
    main()
