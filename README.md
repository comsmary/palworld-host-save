# Palworld 存档修复工具

> ### ⚠️ 本工具为实验性质，请谨慎使用并务必备份数据。⚠️

修复玩家在已有存档的情况下被强制创建新角色的问题。**支持 PlM 格式（Palworld 0.6+ 版本）**。

*注意：如果你有高级合作地图（30-40+ 级角色）且无法正常使用修复功能，请提交 issue 并发送存档给我。我正在开发更完整的解决方案，但需要中后期存档来确保功能完整性。*

## 📋 目录

- [项目简介](#项目简介)
- [新功能：PlM 格式支持](#新功能plm-格式支持)
- [使用方法](#使用方法)
  - [PlZ 格式（旧版本）](#plz-格式旧版本)
  - [PlM 格式（新版本）](#plm-格式新版本)
- [迁移示例](#迁移示例)
- [查找玩家 GUID](#查找玩家-guid)
- [已知问题](#已知问题)

## 项目简介

Palworld 存档文件根据服务器类型的不同而有所差异。合作模式、Windows 专属服务器、Linux 专属服务器、SteamCMD 专属服务器等都是不同类型的 Palworld 服务器。如果你尝试将存档文件从一种服务器类型迁移到另一种，可能会遇到玩家存档错误，强制你创建新角色。

例如：
- 将 Windows 合作存档迁移到 Windows 专属服务器会强制主机创建新角色并丢失存档
- 将 Windows 专属服务器存档迁移到 Linux 专属服务器会强制所有玩家创建新角色并丢失存档

本工具通过修改存档文件中的玩家 GUID 来解决这个问题。

## 🆕 新功能：PlM 格式支持

**Palworld 0.6 版本（Tides of Terraria 更新）引入了新的 PlM 格式**，使用 Oodle 压缩替代了之前的 zlib 压缩。

### 格式对比

| 格式 | 版本 | 魔术字节 | 压缩方式 | 支持状态 |
|------|------|----------|----------|----------|
| PlZ | 0.5 及以下 | `PlZ` | zlib | ✅ 支持 |
| PlM | 0.6+ | `PlM` | Oodle | ✅ 新增支持 |

### 自动格式检测

工具会自动检测你的存档格式：
- **PlZ 格式**：使用原始的 `fix_host_save.py`
- **PlM 格式**：使用新的 PlM 转换工具链

## 🚀 使用方法

### PlZ 格式（旧版本）

如果你的存档是 PlZ 格式（Palworld 0.5 及以下），使用原始脚本：

```bash
python fix_host_save.py <存档路径> <旧GUID> <新GUID> <是否为玩家>
```

### PlM 格式（新版本）

如果你的存档是 PlM 格式（Palworld 0.6+），使用新的工具链：

#### 第一步：检测格式
```bash
python -c "
import struct
with open('你的存档路径/Level.sav', 'rb') as f:
    f.seek(8)
    magic = f.read(3)
    print(f'格式: {magic}')
"
```

#### 第二步：PlM 格式转换流程
```bash
# 1. 转换存档为 JSON
python palworld_plm_converter.py "存档路径/Level.sav"
python palworld_plm_converter.py "存档路径/Players/旧GUID.sav"

# 2. 替换 GUID
python replace_guid.py

# 3. 转换回 SAV 格式
python json_to_sav.py

# 4. 部署新存档
python deploy_new_saves.py
```

#### 前提条件
- 需要 `oo2core_9_win64.dll` 文件（Oodle 解压缩库）
- 可以从 Unreal Engine 安装或支持 UE 的游戏中获取

## 📖 迁移示例

### 合作存档迁移到 Windows 专属服务器

1. **备份存档**
2. **检测格式**并选择对应工具
3. **获取玩家 GUID**
4. **运行修复脚本**
5. **测试结果**

### Windows/Linux 专属服务器间迁移

服务器间迁移通常需要修改所有玩家的 GUID。

### Windows 专属服务器迁移到合作模式

将专属服务器存档迁移回合作模式。

## 🔍 查找玩家 GUID

### 方法 1：从存档文件名
玩家存档文件名即为 GUID：
```
Players/
├── 00000000000000000000000000000001.sav  # 主机 GUID
├── AF88F72F000000000000000000000000.sav  # 玩家 GUID
└── D0B5E22C000000000000000000000000.sav  # 另一个玩家 GUID
```

### 方法 2：从游戏日志
查看 Palworld 游戏日志中的连接信息。

### 方法 3：使用工具
```bash
python -c "
import os
players_dir = '存档路径/Players'
for file in os.listdir(players_dir):
    if file.endswith('.sav'):
        print(f'玩家 GUID: {file[:-4]}')
"
```

## ⚠️ 已知问题

### 公会问题
- **症状**：玩家可能失去公会成员身份
- **解决方案**：重新邀请玩家加入公会

### 帕鲁问题
- **症状**：某些帕鲁可能无法正确显示所有者
- **解决方案**：通常会在游戏重启后自动修复

### 查看笼子问题
- **症状**：无法查看某些帕鲁笼子内容
- **解决方案**：重新部署帕鲁或重启服务器

### 左键点击问题
- **症状**：某些交互可能需要多次点击
- **解决方案**：重启游戏客户端

## 🛠️ 技术细节

### PlM 格式技术规格
- **压缩算法**：Oodle Kraken/Mermaid
- **文件结构**：
  ```
  [4字节] 未压缩大小
  [4字节] 压缩大小  
  [3字节] 魔术字节 "PlM"
  [1字节] 存档类型 (0x31)
  [N字节] Oodle 压缩数据
  ```

### 依赖要求
- Python 3.7+
- `oo2core_9_win64.dll`（仅 PlM 格式需要）

## 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## ⭐ 致谢

感谢所有为本项目贡献代码和测试存档的用户。
