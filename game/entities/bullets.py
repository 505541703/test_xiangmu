"""
子弹类和子弹管理器
"""

import pygame
from typing import List
from ..constants import *

class Bullet:
    """子弹类"""
    
    def __init__(self, x: int, y: int, row: int, bullet_type: str = 'pea'):
        self.x = float(x)
        self.y = float(y)
        self.row = row
        self.bullet_type = bullet_type
        self.speed = BULLET_SPEED
        
        # 创建子弹表面
        self.create_surface()
    
    def create_surface(self):
        """创建子弹显示表面"""
        self.surface = pygame.Surface((12, 12), pygame.SRCALPHA)
        
        if self.bullet_type == 'pea':
            # 普通豌豆 - 绿色圆形
            pygame.draw.circle(self.surface, GREEN, (6, 6), 5)
            pygame.draw.circle(self.surface, DARK_GREEN, (6, 6), 5, 1)
            
        elif self.bullet_type == 'ice_pea':
            # 冰豌豆 - 蓝色圆形
            pygame.draw.circle(self.surface, BLUE, (6, 6), 5)
            pygame.draw.circle(self.surface, (0, 0, 139), (6, 6), 5, 1)
            # 添加雪花效果
            pygame.draw.line(self.surface, WHITE, (3, 6), (9, 6), 1)
            pygame.draw.line(self.surface, WHITE, (6, 3), (6, 9), 1)
    
    def update(self, dt: float):
        """更新子弹位置"""
        self.x += self.speed * dt
    
    def draw(self, screen: pygame.Surface):
        """绘制子弹"""
        screen.blit(self.surface, (int(self.x - 6), int(self.y - 6)))
    
    def is_off_screen(self) -> bool:
        """检查子弹是否离开屏幕"""
        return self.x > SCREEN_WIDTH + 20

class BulletManager:
    """子弹管理器"""
    
    def __init__(self):
        self.bullets: List[Bullet] = []
    
    def create_bullet(self, x: int, y: int, row: int, bullet_type: str = 'pea'):
        """创建子弹"""
        bullet = Bullet(x, y, row, bullet_type)
        self.bullets.append(bullet)
        return bullet
    
    def remove_bullet(self, bullet: Bullet):
        """移除子弹"""
        if bullet in self.bullets:
            self.bullets.remove(bullet)
    
    def update(self, dt: float):
        """更新所有子弹"""
        for bullet in self.bullets[:]:  # 使用切片避免修改列表时出错
            bullet.update(dt)
            
            # 移除离开屏幕的子弹
            if bullet.is_off_screen():
                self.remove_bullet(bullet)
    
    def draw(self, screen: pygame.Surface):
        """绘制所有子弹"""
        for bullet in self.bullets:
            bullet.draw(screen)
    
    def clear(self):
        """清空所有子弹"""
        self.bullets.clear()