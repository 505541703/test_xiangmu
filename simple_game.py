#!/usr/bin/env python3
"""
植物大战僵尸 - 简化文本版
不依赖pygame，可以直接在终端运行
"""

import random
import time
import os
import sys
from typing import List, Dict, Optional

# 游戏常量
GRID_WIDTH = 9
GRID_HEIGHT = 5
INITIAL_SUN = 50
SUN_VALUE = 25
ZOMBIE_SPAWN_INTERVAL = 3  # 秒

# 植物配置
PLANT_TYPES = {
    'P': {'name': '豌豆射手', 'cost': 100, 'health': 300, 'symbol': '🌱'},
    'S': {'name': '向日葵', 'cost': 50, 'health': 300, 'symbol': '🌻'},
    'W': {'name': '坚果墙', 'cost': 50, 'health': 4000, 'symbol': '🥜'},
    'C': {'name': '樱桃炸弹', 'cost': 150, 'health': 300, 'symbol': '🍒'},
}

# 僵尸配置
ZOMBIE_TYPES = {
    'N': {'name': '普通僵尸', 'health': 200, 'speed': 1, 'symbol': '🧟'},
    'C': {'name': '路障僵尸', 'health': 640, 'speed': 1, 'symbol': '🚧'},
    'B': {'name': '铁桶僵尸', 'health': 1370, 'speed': 1, 'symbol': '🪣'},
}

class Plant:
    def __init__(self, plant_type: str, x: int, y: int):
        self.type = plant_type
        self.x = x
        self.y = y
        self.config = PLANT_TYPES[plant_type]
        self.health = self.config['health']
        self.max_health = self.config['health']
        self.last_attack = 0
        self.last_sun_time = 0
    
    def can_attack(self, current_time: float) -> bool:
        if self.type in ['S', 'W']:  # 向日葵和坚果墙不攻击
            return False
        return current_time - self.last_attack > 1.5  # 1.5秒攻击间隔
    
    def attack(self, current_time: float):
        self.last_attack = current_time
    
    def can_produce_sun(self, current_time: float) -> bool:
        return self.type == 'S' and current_time - self.last_sun_time > 10  # 10秒产阳光
    
    def produce_sun(self, current_time: float):
        self.last_sun_time = current_time

class Zombie:
    def __init__(self, zombie_type: str, row: int):
        self.type = zombie_type
        self.row = row
        self.config = ZOMBIE_TYPES[zombie_type]
        self.health = self.config['health']
        self.max_health = self.config['health']
        self.x = GRID_WIDTH - 1  # 从右侧开始
        self.eating = False
        self.last_move = 0
    
    def can_move(self, current_time: float) -> bool:
        return not self.eating and current_time - self.last_move > 2  # 2秒移动间隔
    
    def move(self, current_time: float):
        self.x -= 1
        self.last_move = current_time

class Game:
    def __init__(self):
        self.grid = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.zombies: List[Zombie] = []
        self.sun_count = INITIAL_SUN
        self.game_over = False
        self.victory = False
        self.zombies_killed = 0
        self.zombies_to_spawn = 10
        self.last_zombie_spawn = 0
        self.last_sun_fall = 0
        self.wave = 1
    
    def clear_screen(self):
        """清空屏幕"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def display_game(self):
        """显示游戏状态"""
        self.clear_screen()
        
        print("=" * 60)
        print(f"🌻 植物大战僵尸 - 第{self.wave}波 🧟")
        print("=" * 60)
        print(f"☀️ 阳光: {self.sun_count}  💀 击杀: {self.zombies_killed}  🧟 剩余: {self.zombies_to_spawn}")
        print()
        
        # 显示游戏网格
        print("   ", end="")
        for col in range(GRID_WIDTH):
            print(f" {col} ", end="")
        print()
        
        for row in range(GRID_HEIGHT):
            print(f" {row} ", end="")
            for col in range(GRID_WIDTH):
                # 检查是否有植物
                plant = self.grid[row][col]
                if plant:
                    symbol = plant.config['symbol']
                    # 如果植物受伤，显示不同颜色
                    if plant.health < plant.max_health * 0.5:
                        symbol = '💔'
                    print(f" {symbol}", end="")
                else:
                    # 检查是否有僵尸
                    zombie_here = None
                    for zombie in self.zombies:
                        if zombie.row == row and zombie.x == col:
                            zombie_here = zombie
                            break
                    
                    if zombie_here:
                        symbol = zombie_here.config['symbol']
                        # 如果僵尸受伤，显示不同效果
                        if zombie_here.health < zombie_here.max_health * 0.5:
                            symbol = '🩸'
                        print(f" {symbol}", end="")
                    else:
                        print(" .", end="")
            print()
        
        print()
        print("植物商店:")
        for key, config in PLANT_TYPES.items():
            affordable = "✓" if self.sun_count >= config['cost'] else "❌"
            print(f"  {key}: {config['symbol']} {config['name']} - {config['cost']}☀️ {affordable}")
        
        print()
        print("操作说明:")
        print("  种植: [植物代码] [行] [列] (例: P 0 2)")
        print("  等待: w")
        print("  退出: q")
        print("  帮助: h")
    
    def display_help(self):
        """显示帮助信息"""
        self.clear_screen()
        print("=" * 60)
        print("🌻 植物大战僵尸 - 帮助 🧟")
        print("=" * 60)
        print()
        print("植物介绍:")
        print("  🌱 豌豆射手(P): 攻击同行僵尸，消耗100☀️")
        print("  🌻 向日葵(S): 定期产生阳光，消耗50☀️")
        print("  🥜 坚果墙(W): 阻挡僵尸，高血量，消耗50☀️")
        print("  🍒 樱桃炸弹(C): 爆炸伤害周围僵尸，消耗150☀️")
        print()
        print("僵尸类型:")
        print("  🧟 普通僵尸: 血量200，速度慢")
        print("  🚧 路障僵尸: 血量640，速度慢")
        print("  🪣 铁桶僵尸: 血量1370，速度慢")
        print()
        print("游戏机制:")
        print("  - 僵尸从右侧出现，向左移动")
        print("  - 植物自动攻击同行僵尸")
        print("  - 僵尸会啃食植物")
        print("  - 僵尸到达最左侧游戏结束")
        print("  - 消灭所有僵尸获胜")
        print()
        input("按回车键返回游戏...")
    
    def spawn_zombie(self):
        """生成僵尸"""
        zombie_types = list(ZOMBIE_TYPES.keys())
        zombie_type = random.choice(zombie_types)
        row = random.randint(0, GRID_HEIGHT - 1)
        zombie = Zombie(zombie_type, row)
        self.zombies.append(zombie)
        self.zombies_to_spawn -= 1
    
    def update_game(self, current_time: float):
        """更新游戏状态"""
        # 生成僵尸
        if (self.zombies_to_spawn > 0 and 
            current_time - self.last_zombie_spawn > ZOMBIE_SPAWN_INTERVAL):
            self.spawn_zombie()
            self.last_zombie_spawn = current_time
        
        # 天空掉落阳光
        if current_time - self.last_sun_fall > 8:  # 8秒掉落一次
            self.sun_count += SUN_VALUE
            self.last_sun_fall = current_time
        
        # 向日葵产生阳光
        for row in range(GRID_HEIGHT):
            for col in range(GRID_WIDTH):
                plant = self.grid[row][col]
                if plant and plant.can_produce_sun(current_time):
                    self.sun_count += SUN_VALUE
                    plant.produce_sun(current_time)
        
        # 植物攻击
        for row in range(GRID_HEIGHT):
            for col in range(GRID_WIDTH):
                plant = self.grid[row][col]
                if plant and plant.can_attack(current_time):
                    # 查找同行的僵尸
                    target = None
                    for zombie in self.zombies:
                        if zombie.row == row and zombie.x > col:
                            if target is None or zombie.x < target.x:
                                target = zombie
                    
                    if target:
                        if plant.type == 'C':  # 樱桃炸弹
                            # 爆炸伤害周围僵尸
                            for zombie in self.zombies[:]:
                                if (abs(zombie.row - row) <= 1 and 
                                    abs(zombie.x - col) <= 1):
                                    zombie.health -= 1800
                            # 移除樱桃炸弹
                            self.grid[row][col] = None
                        else:
                            target.health -= 20
                        plant.attack(current_time)
        
        # 僵尸移动和攻击
        for zombie in self.zombies[:]:
            plant_at_pos = self.grid[zombie.row][zombie.x] if zombie.x >= 0 else None
            
            if plant_at_pos:
                # 僵尸攻击植物
                zombie.eating = True
                plant_at_pos.health -= 10
                if plant_at_pos.health <= 0:
                    self.grid[zombie.row][zombie.x] = None
                    zombie.eating = False
            else:
                zombie.eating = False
                if zombie.can_move(current_time):
                    zombie.move(current_time)
        
        # 移除死亡的僵尸
        for zombie in self.zombies[:]:
            if zombie.health <= 0:
                self.zombies.remove(zombie)
                self.zombies_killed += 1
        
        # 检查游戏结束条件
        for zombie in self.zombies:
            if zombie.x < 0:
                self.game_over = True
                return
        
        # 检查胜利条件
        if self.zombies_to_spawn <= 0 and len(self.zombies) == 0:
            self.victory = True
    
    def plant_at(self, plant_type: str, row: int, col: int) -> bool:
        """在指定位置种植植物"""
        if (row < 0 or row >= GRID_HEIGHT or 
            col < 0 or col >= GRID_WIDTH):
            return False
        
        if self.grid[row][col] is not None:
            return False
        
        if plant_type not in PLANT_TYPES:
            return False
        
        cost = PLANT_TYPES[plant_type]['cost']
        if self.sun_count < cost:
            return False
        
        self.sun_count -= cost
        self.grid[row][col] = Plant(plant_type, col, row)
        return True
    
    def run(self):
        """运行游戏主循环"""
        print("🌻 欢迎来到植物大战僵尸！")
        print("正在加载游戏...")
        time.sleep(2)
        
        start_time = time.time()
        
        while not self.game_over and not self.victory:
            current_time = time.time() - start_time
            
            # 更新游戏状态
            self.update_game(current_time)
            
            # 显示游戏
            self.display_game()
            
            # 获取用户输入
            try:
                user_input = input("\n请输入操作: ").strip().upper()
                
                if user_input == 'Q':
                    break
                elif user_input == 'W':
                    time.sleep(1)
                    continue
                elif user_input == 'H':
                    self.display_help()
                    continue
                elif len(user_input.split()) == 3:
                    parts = user_input.split()
                    plant_type = parts[0]
                    try:
                        row = int(parts[1])
                        col = int(parts[2])
                        if not self.plant_at(plant_type, row, col):
                            print("❌ 无法种植！检查位置、阳光或植物类型")
                            time.sleep(1)
                    except ValueError:
                        print("❌ 无效的行列数字")
                        time.sleep(1)
                else:
                    print("❌ 无效的输入格式")
                    time.sleep(1)
                    
            except KeyboardInterrupt:
                break
            except EOFError:
                break
        
        # 游戏结束
        self.clear_screen()
        if self.victory:
            print("🎉 恭喜！你获胜了！")
            print(f"击杀僵尸: {self.zombies_killed}")
        elif self.game_over:
            print("💀 游戏结束！僵尸攻破了你的防线！")
        else:
            print("👋 感谢游戏！")

def main():
    """主函数"""
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"游戏运行出错: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())