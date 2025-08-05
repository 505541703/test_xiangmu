#!/usr/bin/env python3
"""
植物大战僵尸 - 主游戏文件
"""

import pygame
import sys
import os
from game.game_engine import GameEngine

def main():
    """主函数"""
    # 初始化pygame
    pygame.init()
    pygame.mixer.init()
    
    # 设置窗口标题
    pygame.display.set_caption("植物大战僵尸 - Plants vs Zombies")
    
    try:
        # 创建游戏引擎实例
        game = GameEngine()
        
        # 运行游戏主循环
        game.run()
        
    except Exception as e:
        print(f"游戏运行出错: {e}")
        return 1
    
    finally:
        # 清理资源
        pygame.quit()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())