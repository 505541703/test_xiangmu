"""
阳光类和阳光管理器
"""

import pygame
import random
import math
from typing import List
from ..constants import *

class Sun:
    """阳光类"""
    
    def __init__(self, x: int, y: int, fall: bool = True):
        self.start_x = x
        self.start_y = y
        self.x = float(x)
        self.y = float(y)
        self.fall = fall
        self.value = SUN_VALUE
        
        # 如果是掉落的阳光，设置目标位置
        if fall:
            self.target_y = random.randint(GRID_Y_START + 50, SCREEN_HEIGHT - 100)
        else:
            self.target_y = y
        
        # 状态
        self.collected = False
        self.lifetime = 10000  # 阳光存在时间（毫秒）
        self.creation_time = pygame.time.get_ticks()
        
        # 动画
        self.animation_timer = 0
        self.scale = 1.0
        self.rotation = 0
        
        # 创建阳光表面
        self.create_surface()
    
    def create_surface(self):
        """创建阳光显示表面"""
        self.surface = pygame.Surface((40, 40), pygame.SRCALPHA)
        
        # 绘制阳光 - 黄色星形
        center = (20, 20)
        
        # 外层光芒
        for i in range(8):
            angle = i * 45
            inner_radius = 12
            outer_radius = 18
            
            # 计算光芒的点
            inner_x = center[0] + inner_radius * math.cos(math.radians(angle))
            inner_y = center[1] + inner_radius * math.sin(math.radians(angle))
            outer_x = center[0] + outer_radius * math.cos(math.radians(angle))
            outer_y = center[1] + outer_radius * math.sin(math.radians(angle))
            
            # 绘制光芒
            pygame.draw.line(self.surface, YELLOW, (inner_x, inner_y), (outer_x, outer_y), 3)
        
        # 中心圆形
        pygame.draw.circle(self.surface, YELLOW, center, 12)
        pygame.draw.circle(self.surface, (255, 215, 0), center, 12, 2)
        
        # 内部高光
        pygame.draw.circle(self.surface, WHITE, (center[0] - 3, center[1] - 3), 4)
    
    def update(self, dt: float):
        """更新阳光状态"""
        current_time = pygame.time.get_ticks()
        
        # 检查是否过期
        if current_time - self.creation_time > self.lifetime:
            return False
        
        # 如果是掉落的阳光，向下移动
        if self.fall and self.y < self.target_y:
            self.y += SUN_FALL_SPEED * dt
            if self.y >= self.target_y:
                self.y = self.target_y
                self.fall = False
        
        # 更新动画
        self.animation_timer += dt
        self.scale = 1.0 + 0.1 * math.sin(self.animation_timer * 3)
        self.rotation += 30 * dt  # 每秒旋转30度
        
        return True
    
    def is_clicked(self, pos) -> bool:
        """检查是否被点击"""
        mouse_x, mouse_y = pos
        distance = math.sqrt((mouse_x - self.x) ** 2 + (mouse_y - self.y) ** 2)
        return distance <= 20  # 点击范围
    
    def draw(self, screen: pygame.Surface):
        """绘制阳光"""
        if self.collected:
            return
        
        # 缩放和旋转效果
        scaled_surface = pygame.transform.scale(self.surface, 
                                              (int(40 * self.scale), int(40 * self.scale)))
        rotated_surface = pygame.transform.rotate(scaled_surface, self.rotation)
        
        # 计算绘制位置（考虑缩放后的尺寸变化）
        rect = rotated_surface.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(rotated_surface, rect)

class SunManager:
    """阳光管理器"""
    
    def __init__(self):
        self.suns: List[Sun] = []
        self.last_fall_time = 0
        self.fall_interval = 8000  # 天空掉落阳光的间隔（毫秒）
    
    def create_sun(self, x: int, y: int, fall: bool = True):
        """创建阳光"""
        sun = Sun(x, y, fall)
        self.suns.append(sun)
        return sun
    
    def create_falling_sun(self):
        """创建从天空掉落的阳光"""
        x = random.randint(GRID_X_START, GRID_X_START + GRID_WIDTH * CELL_WIDTH)
        y = 0
        return self.create_sun(x, y, fall=True)
    
    def remove_sun(self, sun: Sun):
        """移除阳光"""
        if sun in self.suns:
            self.suns.remove(sun)
    
    def collect_sun(self, pos) -> bool:
        """收集阳光"""
        for sun in self.suns[:]:
            if sun.is_clicked(pos) and not sun.collected:
                sun.collected = True
                self.remove_sun(sun)
                return True
        return False
    
    def update(self, dt: float):
        """更新所有阳光"""
        current_time = pygame.time.get_ticks()
        
        # 定期生成天空掉落的阳光
        if current_time - self.last_fall_time > self.fall_interval:
            self.create_falling_sun()
            self.last_fall_time = current_time
        
        # 更新所有阳光
        for sun in self.suns[:]:
            if not sun.update(dt):
                self.remove_sun(sun)
    
    def draw(self, screen: pygame.Surface):
        """绘制所有阳光"""
        for sun in self.suns:
            sun.draw(screen)
    
    def clear(self):
        """清空所有阳光"""
        self.suns.clear()