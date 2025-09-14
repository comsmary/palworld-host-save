#!/usr/bin/env python3
"""
Palworld PlM 格式存档转换工具
使用 oo2core_9_win64.dll 进行 Oodle 解压缩
"""

import sys
import os
import struct
import ctypes
import json
from pathlib import Path

class OodleDecompressor:
    """使用 oo2core_9_win64.dll 进行 Oodle 解压缩"""
    
    def __init__(self, dll_path):
        self.dll_path = Path(dll_path).resolve()  # 使用绝对路径
        if not self.dll_path.exists():
            raise FileNotFoundError(f"Oodle DLL 不存在: {dll_path}")

        # 加载 DLL
        try:
            # 尝试使用绝对路径加载
            self.oodle = ctypes.CDLL(str(self.dll_path))
        except Exception as e:
            try:
                # 如果失败，尝试使用 WinDLL
                self.oodle = ctypes.WinDLL(str(self.dll_path))
            except Exception as e2:
                raise RuntimeError(f"无法加载 Oodle DLL: {e}, 备用方法也失败: {e2}")
        
        # 设置函数签名
        self.oodle.OodleLZ_Decompress.argtypes = [
            ctypes.c_void_p,  # compressed data
            ctypes.c_size_t,  # compressed size
            ctypes.c_void_p,  # output buffer
            ctypes.c_size_t,  # output size
            ctypes.c_int,     # fuzz
            ctypes.c_int,     # crc
            ctypes.c_int,     # verbose
            ctypes.c_void_p,  # dst_base
            ctypes.c_size_t,  # e
            ctypes.c_void_p,  # callback
            ctypes.c_void_p,  # callback_ctx
            ctypes.c_void_p,  # scratch
            ctypes.c_size_t,  # scratch_size
            ctypes.c_int      # threadPhase
        ]
        self.oodle.OodleLZ_Decompress.restype = ctypes.c_size_t
    
    def decompress(self, compressed_data, uncompressed_size):
        """解压缩数据"""
        output_buffer = ctypes.create_string_buffer(uncompressed_size)
        
        result = self.oodle.OodleLZ_Decompress(
            compressed_data,
            len(compressed_data),
            output_buffer,
            uncompressed_size,
            0,  # fuzz
            0,  # crc
            0,  # verbose
            None,  # dst_base
            0,  # e
            None,  # callback
            None,  # callback_ctx
            None,  # scratch
            0,  # scratch_size
            0   # threadPhase
        )
        
        if result != uncompressed_size:
            raise RuntimeError(f"解压缩失败，期望 {uncompressed_size} 字节，得到 {result} 字节")
        
        return output_buffer.raw

class PalworldSaveConverter:
    """Palworld 存档转换器"""
    
    def __init__(self, dll_path):
        self.oodle = OodleDecompressor(dll_path)
    
    def parse_sav_header(self, data):
        """解析 SAV 文件头"""
        if len(data) < 16:
            raise ValueError("文件太小，不是有效的 SAV 文件")
        
        # 读取文件头
        uncompressed_len = struct.unpack('<I', data[0:4])[0]
        compressed_len = struct.unpack('<I', data[4:8])[0]
        magic = data[8:11]
        save_type = data[11]
        
        print(f"文件信息:")
        print(f"  魔术字节: {magic}")
        print(f"  存档类型: 0x{save_type:02X}")
        print(f"  压缩大小: {compressed_len:,} 字节")
        print(f"  未压缩大小: {uncompressed_len:,} 字节")
        
        if magic != b'PlM':
            raise ValueError(f"不支持的格式: {magic}，只支持 PlM 格式")
        
        return uncompressed_len, compressed_len, magic, save_type, 12
    
    def decompress_sav(self, sav_data):
        """解压缩 SAV 文件"""
        print("🔄 开始解压缩...")
        
        uncompressed_len, compressed_len, magic, save_type, data_offset = self.parse_sav_header(sav_data)
        
        # 提取压缩数据
        compressed_data = sav_data[data_offset:data_offset + compressed_len]
        
        # 解压缩
        decompressed_data = self.oodle.decompress(compressed_data, uncompressed_len)
        
        print("✅ 解压缩完成")
        return decompressed_data, save_type
    
    def parse_gvas_header(self, data):
        """解析 GVAS 文件头"""
        if len(data) < 4:
            raise ValueError("数据太小")
        
        # 简单的 GVAS 解析（这里只是示例）
        magic = data[0:4]
        if magic != b'GVAS':
            raise ValueError(f"不是有效的 GVAS 文件: {magic}")
        
        return data
    
    def convert_to_json(self, sav_path, json_path=None):
        """将 SAV 文件转换为 JSON"""
        sav_path = Path(sav_path)
        if json_path is None:
            json_path = sav_path.with_suffix('.sav.json')
        else:
            json_path = Path(json_path)
        
        print(f"📄 转换 {sav_path.name} 为 JSON...")
        
        # 读取 SAV 文件
        with open(sav_path, 'rb') as f:
            sav_data = f.read()
        
        # 解压缩
        gvas_data, save_type = self.decompress_sav(sav_data)
        
        # 解析 GVAS（简化版本）
        try:
            gvas_data = self.parse_gvas_header(gvas_data)
            
            # 创建基本的 JSON 结构
            json_data = {
                "header": {
                    "magic": "GVAS",
                    "save_type": save_type,
                    "original_file": str(sav_path),
                    "size": len(gvas_data)
                },
                "data": {
                    "raw_hex": gvas_data.hex(),
                    "note": "这是原始 GVAS 数据的十六进制表示。要进行完整的解析，需要更复杂的 GVAS 解析器。"
                }
            }
            
            # 写入 JSON
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ 转换完成: {json_path}")
            print(f"📊 GVAS 数据大小: {len(gvas_data):,} 字节")
            
            return True
            
        except Exception as e:
            print(f"❌ GVAS 解析失败: {e}")
            
            # 保存原始解压数据
            raw_path = sav_path.with_suffix('.gvas')
            with open(raw_path, 'wb') as f:
                f.write(gvas_data)
            
            print(f"💾 已保存原始 GVAS 数据: {raw_path}")
            print("你可以使用其他工具进一步解析这个文件")
            
            return False

def main():
    print("🎮 Palworld PlM 格式存档转换工具")
    print("=" * 50)
    
    if len(sys.argv) < 2:
        print("\n📋 使用方法:")
        print("  python palworld_plm_converter.py <存档路径> [DLL路径]")
        print("\n📁 你的存档信息:")
        print("  存档目录: C:\\Users\\aoterniu\\Downloads\\Palworld.Early.Access.Plus.46Tr.Up06.27\\FC2B3367C82F4D5882009BF4375EAC90")
        print("  Level.sav: 主存档文件")
        print("  Players\\D0B5E22C000000000000000000000000.sav: 玩家存档")
        print("\n💡 示例:")
        print('  python palworld_plm_converter.py "C:\\path\\to\\Level.sav"')
        print('  python palworld_plm_converter.py "C:\\path\\to\\Level.sav" "C:\\path\\to\\oo2core_9_win64.dll"')
        return
    
    save_path = sys.argv[1]
    
    # 确定 DLL 路径
    if len(sys.argv) > 2:
        dll_path = sys.argv[2]
    else:
        # 默认在当前目录或工具目录查找
        possible_paths = [
            "oo2core_9_win64.dll",
            "palworld-save-tools/oo2core_9_win64.dll",
            Path(__file__).parent / "oo2core_9_win64.dll",
            Path(__file__).parent / "palworld-save-tools" / "oo2core_9_win64.dll"
        ]
        
        dll_path = None
        for path in possible_paths:
            if Path(path).exists():
                dll_path = str(path)
                break
        
        if not dll_path:
            print("❌ 未找到 oo2core_9_win64.dll")
            print("\n📋 获取方法:")
            print("1. 从 Unreal Engine 复制:")
            print("   D:\\Program Files\\Epic Games\\UE_5.6\\Engine\\Source\\Programs\\Shared\\EpicGames.Oodle\\Sdk\\2.9.10\\win\\redist\\oo2core_9_win64.dll")
            print("2. 从其他 UE 游戏复制")
            print("3. 在线搜索下载 (确保来源可信)")
            print("\n将文件放在当前目录或指定路径")
            return
    
    try:
        # 创建转换器
        converter = PalworldSaveConverter(dll_path)
        
        # 转换文件
        if converter.convert_to_json(save_path):
            print("\n🎉 转换成功!")
            print("💡 现在你可以查看生成的 JSON 文件或 GVAS 文件")
        else:
            print("\n⚠️ 转换部分成功，已保存原始 GVAS 数据")
            
    except Exception as e:
        print(f"\n❌ 转换失败: {e}")

if __name__ == "__main__":
    main()
