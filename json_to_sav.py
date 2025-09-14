#!/usr/bin/env python3
"""
JSON 转 SAV 工具
将修改后的 JSON 文件转换回 SAV 格式
"""

import json
import struct
import ctypes
from pathlib import Path

class OodleCompressor:
    """使用 oo2core_9_win64.dll 进行 Oodle 压缩"""
    
    def __init__(self, dll_path):
        self.dll_path = Path(dll_path).resolve()
        if not self.dll_path.exists():
            raise FileNotFoundError(f"Oodle DLL 不存在: {dll_path}")
        
        # 加载 DLL
        try:
            self.oodle = ctypes.CDLL(str(self.dll_path))
        except Exception as e:
            try:
                self.oodle = ctypes.WinDLL(str(self.dll_path))
            except Exception as e2:
                raise RuntimeError(f"无法加载 Oodle DLL: {e}")
        
        # 设置压缩函数签名
        self.oodle.OodleLZ_Compress.argtypes = [
            ctypes.c_int,     # compressor
            ctypes.c_void_p,  # rawBuf
            ctypes.c_size_t,  # rawLen
            ctypes.c_void_p,  # compBuf
            ctypes.c_int,     # level
            ctypes.c_void_p,  # pOptions
            ctypes.c_size_t,  # dictionarySize
            ctypes.c_void_p,  # lrm
            ctypes.c_void_p,  # scratchMem
            ctypes.c_size_t   # scratchSize
        ]
        self.oodle.OodleLZ_Compress.restype = ctypes.c_size_t
    
    def compress(self, data):
        """压缩数据"""
        input_size = len(data)
        # 为压缩数据分配足够的空间
        max_compressed_size = input_size + 65536  # 额外空间
        output_buffer = ctypes.create_string_buffer(max_compressed_size)
        
        # Oodle 压缩参数
        compressor = 8  # Kraken
        level = 4       # Normal
        
        compressed_size = self.oodle.OodleLZ_Compress(
            compressor,
            data,
            input_size,
            output_buffer,
            level,
            None,  # pOptions
            0,     # dictionarySize
            None,  # lrm
            None,  # scratchMem
            0      # scratchSize
        )
        
        if compressed_size <= 0:
            raise RuntimeError(f"压缩失败，返回值: {compressed_size}")
        
        return output_buffer.raw[:compressed_size]

def json_to_gvas(json_path):
    """从 JSON 文件重建 GVAS 数据"""
    json_path = Path(json_path)
    
    print(f"📖 读取 JSON 文件: {json_path.name}")
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 检查是否有原始 GVAS 数据
        if 'data' in data and 'raw_hex' in data['data']:
            print("🔄 从十六进制数据重建 GVAS...")
            hex_data = data['data']['raw_hex']
            gvas_data = bytes.fromhex(hex_data)
            print(f"✅ GVAS 数据大小: {len(gvas_data):,} 字节")
            return gvas_data
        else:
            print("❌ JSON 文件中未找到原始 GVAS 数据")
            return None
            
    except Exception as e:
        print(f"❌ 读取 JSON 失败: {e}")
        return None

def create_sav_file(gvas_data, save_type=0x31):
    """创建 SAV 文件"""
    print("🔄 开始压缩 GVAS 数据...")
    
    # 初始化压缩器
    compressor = OodleCompressor("oo2core_9_win64.dll")
    
    # 压缩数据
    compressed_data = compressor.compress(gvas_data)
    
    uncompressed_len = len(gvas_data)
    compressed_len = len(compressed_data)
    
    print(f"✅ 压缩完成:")
    print(f"  未压缩大小: {uncompressed_len:,} 字节")
    print(f"  压缩大小: {compressed_len:,} 字节")
    print(f"  压缩率: {(1 - compressed_len/uncompressed_len)*100:.1f}%")
    
    # 构建 SAV 文件头
    header = struct.pack('<I', uncompressed_len)  # 未压缩大小
    header += struct.pack('<I', compressed_len)   # 压缩大小
    header += b'PlM'                              # 魔术字节
    header += bytes([save_type])                  # 存档类型
    
    # 组合完整的 SAV 数据
    sav_data = header + compressed_data
    
    return sav_data

def convert_json_to_sav(json_path, sav_path=None):
    """将 JSON 文件转换为 SAV 文件"""
    json_path = Path(json_path)
    
    if sav_path is None:
        # 自动生成 SAV 文件名
        sav_path = json_path.with_suffix('').with_suffix('.sav')
    else:
        sav_path = Path(sav_path)
    
    print(f"🔄 转换 {json_path.name} -> {sav_path.name}")
    
    # 从 JSON 重建 GVAS
    gvas_data = json_to_gvas(json_path)
    if gvas_data is None:
        return False
    
    try:
        # 创建 SAV 文件
        sav_data = create_sav_file(gvas_data)
        
        # 写入文件
        print(f"💾 写入 SAV 文件: {sav_path}")
        with open(sav_path, 'wb') as f:
            f.write(sav_data)
        
        print(f"✅ 转换完成: {sav_path}")
        print(f"📊 SAV 文件大小: {len(sav_data):,} 字节")
        
        return True
        
    except Exception as e:
        print(f"❌ 转换失败: {e}")
        return False

def main():
    print("🔄 JSON 转 SAV 工具")
    print("=" * 50)
    
    # 文件路径
    base_path = Path("C:/Users/aoterniu/Downloads/Palworld.Early.Access.Plus.46Tr.Up06.27/FC2B3367C82F4D5882009BF4375EAC90")
    
    files_to_convert = [
        (base_path / "Level.sav.json", base_path / "Level_new.sav"),
        (base_path / "Players" / "AF88F72F000000000000000000000000.sav.json", 
         base_path / "Players" / "AF88F72F000000000000000000000000.sav")
    ]
    
    success_count = 0
    
    for json_file, sav_file in files_to_convert:
        print(f"\n{'='*40}")
        if convert_json_to_sav(json_file, sav_file):
            success_count += 1
        print(f"{'='*40}")
    
    print(f"\n🎉 转换完成!")
    print(f"✅ 成功转换: {success_count}/{len(files_to_convert)} 个文件")
    
    if success_count == len(files_to_convert):
        print("\n📋 下一步:")
        print("1. 备份原始存档文件")
        print("2. 用新文件替换原始存档:")
        print(f"   - Level_new.sav -> Level.sav")
        print(f"   - AF88F72F000000000000000000000000.sav (新玩家文件)")
        print("3. 删除旧的玩家文件: D0B5E22C000000000000000000000000.sav")
        print("4. 测试游戏是否正常加载")
    else:
        print("\n❌ 部分文件转换失败，请检查错误信息")

if __name__ == "__main__":
    main()
