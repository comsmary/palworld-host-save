#!/usr/bin/env python3
"""
部署新存档文件
安全地替换原始存档文件
"""

import shutil
from pathlib import Path
from datetime import datetime

def create_backup(save_dir):
    """创建完整的存档备份"""
    save_dir = Path(save_dir)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = save_dir.parent / f"backup_{timestamp}"
    
    print(f"📦 创建备份: {backup_dir}")
    
    try:
        shutil.copytree(save_dir, backup_dir)
        print(f"✅ 备份完成: {backup_dir}")
        return backup_dir
    except Exception as e:
        print(f"❌ 备份失败: {e}")
        return None

def deploy_saves(save_dir):
    """部署新的存档文件"""
    save_dir = Path(save_dir)
    
    print("🚀 开始部署新存档文件...")
    
    # 文件映射
    files_to_deploy = [
        ("Level_new.sav", "Level.sav"),
    ]
    
    success_count = 0
    
    # 部署主存档
    for new_file, target_file in files_to_deploy:
        new_path = save_dir / new_file
        target_path = save_dir / target_file
        
        if not new_path.exists():
            print(f"❌ 新文件不存在: {new_file}")
            continue
        
        try:
            print(f"📄 替换: {new_file} -> {target_file}")
            shutil.copy2(new_path, target_path)
            print(f"✅ 替换成功: {target_file}")
            success_count += 1
        except Exception as e:
            print(f"❌ 替换失败: {e}")
    
    # 处理玩家文件
    players_dir = save_dir / "Players"
    old_player_file = players_dir / "D0B5E22C000000000000000000000000.sav"
    new_player_file = players_dir / "AF88F72F000000000000000000000000.sav"
    
    if new_player_file.exists():
        print(f"✅ 新玩家文件已存在: {new_player_file.name}")
        success_count += 1
        
        # 删除旧玩家文件
        if old_player_file.exists():
            try:
                old_player_file.unlink()
                print(f"🗑️ 删除旧玩家文件: {old_player_file.name}")
            except Exception as e:
                print(f"⚠️ 删除旧文件失败: {e}")
                print(f"请手动删除: {old_player_file}")
    else:
        print(f"❌ 新玩家文件不存在: {new_player_file}")
    
    return success_count

def verify_deployment(save_dir):
    """验证部署结果"""
    save_dir = Path(save_dir)
    
    print("\n🔍 验证部署结果...")
    
    # 检查主存档
    level_sav = save_dir / "Level.sav"
    if level_sav.exists():
        size = level_sav.stat().st_size
        print(f"✅ Level.sav: {size:,} 字节")
    else:
        print("❌ Level.sav 不存在")
    
    # 检查玩家文件
    players_dir = save_dir / "Players"
    new_player = players_dir / "AF88F72F000000000000000000000000.sav"
    old_player = players_dir / "D0B5E22C000000000000000000000000.sav"
    
    if new_player.exists():
        size = new_player.stat().st_size
        print(f"✅ 新玩家文件: {size:,} 字节")
    else:
        print("❌ 新玩家文件不存在")
    
    if old_player.exists():
        print("⚠️ 旧玩家文件仍然存在，建议删除")
    else:
        print("✅ 旧玩家文件已删除")
    
    # 检查临时文件
    temp_files = [
        save_dir / "Level_new.sav",
        save_dir / "Level.sav.json",
        players_dir / "AF88F72F000000000000000000000000.sav.json",
        players_dir / "D0B5E22C000000000000000000000000.sav.json.backup"
    ]
    
    print("\n🧹 临时文件清理建议:")
    for temp_file in temp_files:
        if temp_file.exists():
            print(f"  可删除: {temp_file.name}")

def main():
    print("🚀 Palworld 存档部署工具")
    print("=" * 50)
    
    save_dir = "C:/Users/aoterniu/Downloads/Palworld.Early.Access.Plus.46Tr.Up06.27/FC2B3367C82F4D5882009BF4375EAC90"
    
    print(f"📁 存档目录: {save_dir}")
    
    # 确认操作
    print("\n⚠️ 重要提醒:")
    print("1. 此操作将替换你的原始存档文件")
    print("2. 会自动创建备份，但请确保你有额外备份")
    print("3. 替换后的存档将使用新的 GUID")
    
    choice = input("\n是否继续? (y/n): ").lower().strip()
    if choice != 'y':
        print("❌ 操作已取消")
        return
    
    # 创建备份
    print(f"\n{'='*30}")
    backup_dir = create_backup(save_dir)
    if not backup_dir:
        print("❌ 备份失败，停止操作")
        return
    
    # 部署新文件
    print(f"\n{'='*30}")
    success_count = deploy_saves(save_dir)
    
    # 验证结果
    print(f"\n{'='*30}")
    verify_deployment(save_dir)
    
    # 总结
    print(f"\n{'='*50}")
    print("🎉 部署完成!")
    print(f"✅ 成功操作: {success_count} 个文件")
    print(f"💾 备份位置: {backup_dir}")
    
    print("\n📋 下一步:")
    print("1. 启动 Palworld 游戏")
    print("2. 检查存档是否正常加载")
    print("3. 验证 GUID 是否已更改")
    print("4. 如果一切正常，可以删除临时文件")
    
    print("\n⚠️ 如果出现问题:")
    print(f"1. 从备份恢复: {backup_dir}")
    print("2. 检查错误日志")
    print("3. 重新运行转换过程")

if __name__ == "__main__":
    main()
