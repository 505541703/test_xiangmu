"""
植物类和植物管理器
"""

import pygame
import random
from typing import List, Optional
from ..constants import *

class Plant:
    """植物基类"""
    
    def __init__(self, plant_type: str, x: int, y: int, grid_x: int, grid_y: int):
        self.plant_type = plant_type
        self.x = x
        self.y = y
        self.grid_x = grid_x
        self.grid_y = grid_y
        
        # 从配置获取属性
        config = PLANT_TYPES[plant_type]
        self.max_health = config['health']
        self.health = self.max_health
        self.cost = config['cost']
        self.cooldown = config['cooldown']
        
        # 攻击相关
        self.last_attack_time = 0
        self.attack_interval = 1500  # 攻击间隔（毫秒）
        
        # 向日葵特殊属性
        self.last_sun_time = 0
        
        # 樱桃炸弹特殊属性
        self.exploded = False
        
        # 创建植物表面
        self.create_surface()
    
    def create_surface(self):
        """创建植物显示表面"""
        self.surface = pygame.Surface((60, 80), pygame.SRCALPHA)
        
        # 根据植物类型绘制不同的图形
        if self.plant_type == 'peashooter':
            # 豌豆射手 - 绿色圆形
            pygame.draw.circle(self.surface, GREEN, (30, 40), 25)
            pygame.draw.circle(self.surface, DARK_GREEN, (30, 40), 25, 3)
            # 画眼睛
            pygame.draw.circle(self.surface, BLACK, (20, 30), 3)
            pygame.draw.circle(self.surface, BLACK, (40, 30), 3)
            # 画嘴巴
            pygame.draw.arc(self.surface, BLACK, (15, 45, 30, 15), 0, 3.14, 2)
            
        elif self.plant_type == 'sunflower':
            # 向日葵 - 黄色花朵
            pygame.draw.circle(self.surface, YELLOW, (30, 30), 20)
            pygame.draw.circle(self.surface, (255, 165, 0), (30, 30), 20, 3)
            # 画花瓣
            for angle in range(0, 360, 45):
                import math
                x = 30 + int(25 * math.cos(math.radians(angle)))
                y = 30 + int(25 * math.sin(math.radians(angle)))
                pygame.draw.circle(self.surface, YELLOW, (x, y), 8)
            # 画茎
            pygame.draw.rect(self.surface, GREEN, (27, 50, 6, 30))
            
        elif self.plant_type == 'wallnut':
            # 坚果墙 - 棕色方块
            pygame.draw.rect(self.surface, BROWN, (10, 10, 40, 60))
            pygame.draw.rect(self.surface, (101, 67, 33), (10, 10, 40, 60), 3)
            # 画纹理
            for i in range(3):
                for j in range(5):
                    pygame.draw.circle(self.surface, (160, 82, 45), 
                                     (15 + i * 10, 15 + j * 10), 2)
            
        elif self.plant_type == 'cherrybomb':
            # 樱桃炸弹 - 红色圆形
            pygame.draw.circle(self.surface, RED, (20, 40), 15)
            pygame.draw.circle(self.surface, RED, (40, 40), 15)
            pygame.draw.circle(self.surface, (139, 0, 0), (20, 40), 15, 2)
            pygame.draw.circle(self.surface, (139, 0, 0), (40, 40), 15, 2)
            # 画引线
            pygame.draw.line(self.surface, GREEN, (30, 25), (30, 10), 3)
            
        elif self.plant_type == 'repeater':
            # 双发射手 - 绿色双圆形
            pygame.draw.circle(self.surface, GREEN, (30, 30), 20)
            pygame.draw.circle(self.surface, GREEN, (30, 50), 20)
            pygame.draw.circle(self.surface, DARK_GREEN, (30, 30), 20, 3)
            pygame.draw.circle(self.surface, DARK_GREEN, (30, 50), 20, 3)
            
        elif self.plant_type == 'snowpea':
            # 寒冰射手 - 蓝色圆形
            pygame.draw.circle(self.surface, BLUE, (30, 40), 25)
            pygame.draw.circle(self.surface, (0, 0, 139), (30, 40), 25, 3)
            # 画雪花效果
            pygame.draw.line(self.surface, WHITE, (20, 40), (40, 40), 2)
            pygame.draw.line(self.surface, WHITE, (30, 30), (30, 50), 2)
            pygame.draw.line(self.surface, WHITE, (22, 32), (38, 48), 2)
            pygame.draw.line(self.surface, WHITE, (38, 32), (22, 48), 2)
    
    def update(self, dt: float, current_time: int):
        """更新植物状态"""
        pass
    
    def can_attack(self, current_time: int) -> bool:
        """检查是否可以攻击"""
        if self.plant_type in ['sunflower', 'wallnut']:
            return False
        
        if self.plant_type == 'cherrybomb':
            return not self.exploded
        
        return current_time - self.last_attack_time > self.attack_interval
    
    def attack(self):
        """执行攻击"""
        self.last_attack_time = pygame.time.get_ticks()
        
        if self.plant_type == 'cherrybomb':
            self.exploded = True
    
    def take_damage(self, damage: float):
        """受到伤害"""
        self.health -= damage
        if self.health < 0:
            self.health = 0
    
    def draw(self, screen: pygame.Surface):
        """绘制植物"""
        # 绘制植物
        screen.blit(self.surface, (self.x - 30, self.y - 40))
        
        # 绘制血条（如果受伤）
        if self.health < self.max_health:
            bar_width = 50
            bar_height = 6
            bar_x = self.x - bar_width // 2
            bar_y = self.y - 50
            
            # 背景
            pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
            
            # 血量
            health_width = int(bar_width * (self.health / self.max_health))
            pygame.draw.rect(screen, GREEN, (bar_x, bar_y, health_width, bar_height))
            
            # 边框
            pygame.draw.rect(screen, BLACK, (bar_x, bar_y, bar_width, bar_height), 1)

class PlantManager:
    """植物管理器"""
    
    def __init__(self):
        self.plants: List[Plant] = []
    
    def create_plant(self, plant_type: str, x: int, y: int, grid_x: int, grid_y: int) -> Optional[Plant]:
        """创建植物"""
        if plant_type in PLANT_TYPES:
            plant = Plant(plant_type, x, y, grid_x, grid_y)
            self.plants.append(plant)
            return plant
        return None
    
    def remove_plant(self, plant: Plant):
        """移除植物"""
        if plant in self.plants:
            self.plants.remove(plant)
    
    def update(self, dt: float, current_time: int):
        """更新所有植物"""
        for plant in self.plants[:]:  # 使用切片避免修改列表时出错
            plant.update(dt, current_time)
            
            # 移除已爆炸的樱桃炸弹
            if plant.plant_type == 'cherrybomb' and plant.exploded:
                # 延迟移除，让爆炸效果显示一会儿
                if current_time - plant.last_attack_time > 1000:
                    self.remove_plant(plant)
    
    def draw(self, screen: pygame.Surface):
        """绘制所有植物"""
        for plant in self.plants:
            plant.draw(screen)
    
    def clear(self):
        """清空所有植物"""
        self.plants.clear()
    
    def get_plants_in_row(self, row: int) -> List[Plant]:
        """获取指定行的植物"""
        return [plant for plant in self.plants if plant.grid_y == row]