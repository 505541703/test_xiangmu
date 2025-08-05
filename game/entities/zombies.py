"""
僵尸类和僵尸管理器
"""

import pygame
import random
from typing import List
from ..constants import *

class Zombie:
    """僵尸基类"""
    
    def __init__(self, zombie_type: str, row: int):
        self.zombie_type = zombie_type
        self.row = row
        
        # 从配置获取属性
        config = ZOMBIE_TYPES[zombie_type]
        self.max_health = config['health']
        self.health = self.max_health
        self.speed = config['speed']
        self.damage = config['damage']
        
        # 位置（从屏幕右侧开始）
        self.x = SCREEN_WIDTH + 50
        self.y = GRID_Y_START + row * CELL_HEIGHT + CELL_HEIGHT // 2
        
        # 状态
        self.eating = False
        self.frozen = False
        self.frozen_time = 0
        
        # 动画
        self.animation_timer = 0
        self.animation_frame = 0
        
        # 创建僵尸表面
        self.create_surface()
    
    def create_surface(self):
        """创建僵尸显示表面"""
        self.surface = pygame.Surface((60, 80), pygame.SRCALPHA)
        
        # 根据僵尸类型绘制不同的图形
        if self.zombie_type == 'normal':
            # 普通僵尸 - 灰色人形
            self.draw_basic_zombie(GRAY)
            
        elif self.zombie_type == 'conehead':
            # 路障僵尸 - 灰色人形 + 橙色帽子
            self.draw_basic_zombie(GRAY)
            pygame.draw.polygon(self.surface, (255, 165, 0), 
                              [(15, 10), (45, 10), (40, 25), (20, 25)])
            
        elif self.zombie_type == 'buckethead':
            # 铁桶僵尸 - 灰色人形 + 银色桶
            self.draw_basic_zombie(GRAY)
            pygame.draw.rect(self.surface, (192, 192, 192), (18, 5, 24, 30))
            pygame.draw.rect(self.surface, (128, 128, 128), (18, 5, 24, 30), 2)
            
        elif self.zombie_type == 'football':
            # 橄榄球僵尸 - 更大更快
            self.draw_basic_zombie((139, 69, 19))  # 棕色
            # 画头盔
            pygame.draw.ellipse(self.surface, (64, 64, 64), (15, 8, 30, 20))
            pygame.draw.line(self.surface, WHITE, (20, 18), (40, 18), 2)
    
    def draw_basic_zombie(self, color):
        """绘制基础僵尸形状"""
        # 头部
        pygame.draw.circle(self.surface, color, (30, 20), 15)
        pygame.draw.circle(self.surface, BLACK, (30, 20), 15, 2)
        
        # 身体
        pygame.draw.rect(self.surface, color, (20, 35, 20, 30))
        pygame.draw.rect(self.surface, BLACK, (20, 35, 20, 30), 2)
        
        # 手臂
        pygame.draw.rect(self.surface, color, (10, 40, 8, 20))
        pygame.draw.rect(self.surface, color, (42, 40, 8, 20))
        
        # 腿部
        pygame.draw.rect(self.surface, color, (22, 65, 6, 12))
        pygame.draw.rect(self.surface, color, (32, 65, 6, 12))
        
        # 眼睛
        pygame.draw.circle(self.surface, RED, (25, 15), 3)
        pygame.draw.circle(self.surface, RED, (35, 15), 3)
        
        # 嘴巴
        pygame.draw.arc(self.surface, BLACK, (20, 22, 20, 10), 0, 3.14, 2)
    
    def update(self, dt: float):
        """更新僵尸状态"""
        current_time = pygame.time.get_ticks()
        
        # 处理冰冻状态
        if self.frozen:
            if current_time - self.frozen_time > FROZEN_DURATION:
                self.frozen = False
            else:
                return  # 冰冻时不移动
        
        # 移动（如果不在吃植物）
        if not self.eating:
            self.x -= self.speed * dt
        
        # 更新动画
        self.animation_timer += dt
        if self.animation_timer > 0.5:  # 每0.5秒切换帧
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 2
    
    def take_damage(self, damage: int):
        """受到伤害"""
        self.health -= damage
        if self.health < 0:
            self.health = 0
    
    def freeze(self):
        """冻结僵尸"""
        self.frozen = True
        self.frozen_time = pygame.time.get_ticks()
    
    def start_eating(self):
        """开始吃植物"""
        self.eating = True
    
    def stop_eating(self):
        """停止吃植物"""
        self.eating = False
    
    def draw(self, screen: pygame.Surface):
        """绘制僵尸"""
        # 如果冰冻，添加蓝色效果
        if self.frozen:
            frozen_surface = self.surface.copy()
            frozen_surface.fill((100, 100, 255, 50), special_flags=pygame.BLEND_ADD)
            screen.blit(frozen_surface, (int(self.x - 30), int(self.y - 40)))
        else:
            screen.blit(self.surface, (int(self.x - 30), int(self.y - 40)))
        
        # 绘制血条（如果受伤）
        if self.health < self.max_health:
            bar_width = 50
            bar_height = 6
            bar_x = int(self.x - bar_width // 2)
            bar_y = int(self.y - 50)
            
            # 背景
            pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
            
            # 血量
            health_width = int(bar_width * (self.health / self.max_health))
            pygame.draw.rect(screen, GREEN, (bar_x, bar_y, health_width, bar_height))
            
            # 边框
            pygame.draw.rect(screen, BLACK, (bar_x, bar_y, bar_width, bar_height), 1)

class ZombieManager:
    """僵尸管理器"""
    
    def __init__(self):
        self.zombies: List[Zombie] = []
    
    def spawn_zombie(self, zombie_type: str, row: int):
        """生成僵尸"""
        if zombie_type in ZOMBIE_TYPES and 0 <= row < GRID_HEIGHT:
            zombie = Zombie(zombie_type, row)
            self.zombies.append(zombie)
            return zombie
        return None
    
    def remove_zombie(self, zombie: Zombie):
        """移除僵尸"""
        if zombie in self.zombies:
            self.zombies.remove(zombie)
    
    def update(self, dt: float):
        """更新所有僵尸"""
        for zombie in self.zombies[:]:  # 使用切片避免修改列表时出错
            zombie.update(dt)
            
            # 移除离开屏幕左侧太远的僵尸
            if zombie.x < -100:
                self.remove_zombie(zombie)
    
    def draw(self, screen: pygame.Surface):
        """绘制所有僵尸"""
        for zombie in self.zombies:
            zombie.draw(screen)
    
    def clear(self):
        """清空所有僵尸"""
        self.zombies.clear()
    
    def get_zombies_in_row(self, row: int) -> List[Zombie]:
        """获取指定行的僵尸"""
        return [zombie for zombie in self.zombies if zombie.row == row]
    
    def get_nearest_zombie_in_row(self, row: int, x_position: int) -> Zombie:
        """获取指定行中最近的僵尸"""
        row_zombies = self.get_zombies_in_row(row)
        if not row_zombies:
            return None
        
        # 找到最近的僵尸（x坐标最小的）
        return min(row_zombies, key=lambda z: abs(z.x - x_position))