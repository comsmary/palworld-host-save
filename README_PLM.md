# Palworld PlM 格式存档转换工具

## 🎯 项目目标
解决 Palworld 0.6 版本引入的新 PlM 格式存档转换问题，支持服务器迁移和 GUID 修改。

## 📦 核心工具

### 🔧 主要工具
- **`palworld_plm_converter.py`** - PlM 格式存档转换器（SAV ↔ JSON）
- **`replace_guid.py`** - GUID 替换工具
- **`json_to_sav.py`** - JSON 转 SAV 格式工具
- **`deploy_new_saves.py`** - 安全部署新存档文件

### 📄 支持文件
- **`oo2core_9_win64.dll`** - Oodle 解压缩库（必需）
- **`fix_host_save.py`** - 原始脚本（仅支持 PlZ 格式）
- **`gui.py`** - 图形界面（如果存在）

## 🚀 快速开始

### 完整的 GUID 修改流程

```bash
# 1. 转换存档为 JSON
python palworld_plm_converter.py "存档路径\Level.sav"
python palworld_plm_converter.py "存档路径\Players\旧GUID.sav"

# 2. 替换 GUID
python replace_guid.py

# 3. 转换回 SAV 格式
python json_to_sav.py

# 4. 部署新存档
python deploy_new_saves.py
```

## 📋 你的具体情况

基于你提供的信息：

```bash
# 存档位置
set SAVE_DIR="C:\Users\aoterniu\Downloads\Palworld.Early.Access.Plus.46Tr.Up06.27\FC2B3367C82F4D5882009BF4375EAC90"

# GUID 信息
set OLD_GUID="D0B5E22C000000000000000000000000"
set NEW_GUID="AF88F72F000000000000000000000000"

# 转换命令
python palworld_plm_converter.py "%SAVE_DIR%\Level.sav"
python palworld_plm_converter.py "%SAVE_DIR%\Players\%OLD_GUID%.sav"
```

## 🔧 技术背景

### PlM vs PlZ 格式
- **PlZ**: Palworld 0.5 及之前版本，使用 zlib 压缩
- **PlM**: Palworld 0.6+ 版本，使用 Oodle 压缩
- **问题**: 原始工具只支持 PlZ 格式

### 解决方案
1. **oMaN-Rod 的 fork**: 支持 PlM 格式的 palworld-save-tools
2. **Oodle 解压**: 使用 oo2core_9_win64.dll 进行解压缩
3. **自定义转换器**: 直接使用 Oodle DLL 的简化转换器

## 📁 文件结构

```
palworld-host-save-fix-main/
├── palworld_plm_converter.py      # PlM 格式转换器
├── replace_guid.py                # GUID 替换工具
├── json_to_sav.py                 # JSON 转 SAV 工具
├── deploy_new_saves.py            # 存档部署工具
├── README_PLM.md                  # 项目说明
├── fix_host_save.py               # 原始脚本 (PlZ 格式)
├── gui.py                         # 图形界面
└── oo2core_9_win64.dll           # Oodle DLL (必需)
```

## ⚠️ 重要提醒

1. **备份**: 转换前务必备份原始存档
2. **DLL**: 需要合法获取 oo2core_9_win64.dll
3. **版本**: 确保工具版本与游戏版本匹配
4. **测试**: 在测试环境验证修改结果

## 🎮 获取 Oodle DLL

### 自动搜索
```bash
python get_oodle_dll.py
```

### 手动获取
1. **Unreal Engine**: 安装 UE 并在安装目录查找
2. **游戏**: 从其他 UE 游戏复制（Fortnite、Rocket League 等）
3. **在线**: 搜索下载（确保来源可信）

## 📊 转换流程

```
PlM 存档 → Oodle 解压 → GVAS 数据 → JSON/编辑 → GVAS 数据 → Oodle 压缩 → PlM 存档
```

## 🐛 常见问题

### Q: 转换失败，提示格式不支持
A: 确认文件是 PlM 格式，检查 DLL 文件是否正确

### Q: 找不到 Oodle DLL
A: 运行 `get_oodle_dll.py` 或手动从 UE/游戏获取

### Q: 转换成功但游戏不识别
A: 检查文件权限，确保 GUID 修改正确

## 📞 支持

如果遇到问题：
1. 查看 `使用指南.md` 获取详细说明
2. 检查错误信息和日志
3. 确认所有依赖文件存在
4. 验证存档文件完整性

## 🎉 成功标志

转换成功时会显示：
```
🔄 开始解压缩...
文件信息:
  魔术字节: b'PlM'
  存档类型: 0x31
  压缩大小: 2,155,554 字节
  未压缩大小: 30,498,242 字节
✅ 解压缩完成
✅ 转换完成: Level.sav.json
```

## 📝 更新日志

- **v1.0**: 初始版本，支持 PlM 格式转换
- **v1.1**: 添加自动 DLL 搜索功能
- **v1.2**: 集成 oMaN-Rod fork，提供多种转换方案

---

**注意**: 本工具仅用于合法的存档转换和服务器迁移目的。请遵守游戏服务条款。
