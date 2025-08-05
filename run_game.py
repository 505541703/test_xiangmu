#!/usr/bin/env python3
"""
植物大战僵尸游戏启动脚本
"""

import sys
import os

def check_dependencies():
    """检查依赖"""
    try:
        import pygame
        print(f"✓ Pygame版本: {pygame.version.ver}")
    except ImportError:
        print("❌ Pygame未安装，请运行: pip install pygame")
        return False
    
    try:
        import numpy
        print(f"✓ NumPy版本: {numpy.__version__}")
    except ImportError:
        print("❌ NumPy未安装，请运行: pip install numpy")
        return False
    
    try:
        import PIL
        print(f"✓ Pillow版本: {PIL.__version__}")
    except ImportError:
        print("❌ Pillow未安装，请运行: pip install pillow")
        return False
    
    return True

def main():
    """主函数"""
    print("=" * 50)
    print("🌻 植物大战僵尸 - Plants vs Zombies 🧟")
    print("=" * 50)
    
    # 检查依赖
    print("检查依赖...")
    if not check_dependencies():
        print("\n请安装缺少的依赖后重试。")
        print("或者运行: pip install -r requirements.txt")
        return 1
    
    print("\n✓ 所有依赖已安装")
    print("\n🎮 启动游戏...")
    
    try:
        # 导入并运行游戏
        from main import main as game_main
        return game_main()
        
    except ImportError as e:
        print(f"❌ 导入游戏模块失败: {e}")
        print("请确保所有游戏文件都在正确位置。")
        return 1
    
    except Exception as e:
        print(f"❌ 游戏运行出错: {e}")
        print("请检查错误信息并重试。")
        return 1

if __name__ == "__main__":
    sys.exit(main())