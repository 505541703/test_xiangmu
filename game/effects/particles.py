"""
粒子效果系统
"""

import pygame
import random
import math
from typing import List
from ..constants import *

class Particle:
    """粒子类"""
    
    def __init__(self, x: float, y: float, velocity_x: float, velocity_y: float, 
                 color: tuple, size: int, lifetime: float):
        self.x = x
        self.y = y
        self.velocity_x = velocity_x
        self.velocity_y = velocity_y
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.gravity = 100  # 重力加速度
        
    def update(self, dt: float) -> bool:
        """更新粒子状态，返回是否还存活"""
        # 更新位置
        self.x += self.velocity_x * dt
        self.y += self.velocity_y * dt
        
        # 应用重力
        self.velocity_y += self.gravity * dt
        
        # 更新生命时间
        self.lifetime -= dt
        
        return self.lifetime > 0
    
    def draw(self, screen: pygame.Surface):
        """绘制粒子"""
        if self.lifetime <= 0:
            return
        
        # 计算透明度（基于剩余生命时间）
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        alpha = max(0, min(255, alpha))
        
        # 创建带透明度的表面
        particle_surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        color_with_alpha = (*self.color, alpha)
        pygame.draw.circle(particle_surface, color_with_alpha, (self.size, self.size), self.size)
        
        screen.blit(particle_surface, (int(self.x - self.size), int(self.y - self.size)))

class ParticleSystem:
    """粒子系统"""
    
    def __init__(self):
        self.particles: List[Particle] = []
    
    def create_explosion(self, x: int, y: int, color: tuple = RED, count: int = 20):
        """创建爆炸效果"""
        for _ in range(count):
            # 随机方向和速度
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(50, 200)
            velocity_x = math.cos(angle) * speed
            velocity_y = math.sin(angle) * speed
            
            # 随机属性
            size = random.randint(2, 6)
            lifetime = random.uniform(0.5, 1.5)
            
            # 颜色变化
            r, g, b = color
            r = max(0, min(255, r + random.randint(-50, 50)))
            g = max(0, min(255, g + random.randint(-50, 50)))
            b = max(0, min(255, b + random.randint(-50, 50)))
            particle_color = (r, g, b)
            
            particle = Particle(x, y, velocity_x, velocity_y, particle_color, size, lifetime)
            self.particles.append(particle)
    
    def create_sun_sparkle(self, x: int, y: int):
        """创建阳光收集特效"""
        for _ in range(10):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(30, 80)
            velocity_x = math.cos(angle) * speed
            velocity_y = math.sin(angle) * speed - 50  # 向上飞散
            
            size = random.randint(1, 3)
            lifetime = random.uniform(0.3, 0.8)
            color = YELLOW
            
            particle = Particle(x, y, velocity_x, velocity_y, color, size, lifetime)
            self.particles.append(particle)
    
    def create_plant_damage(self, x: int, y: int):
        """创建植物受伤特效"""
        for _ in range(5):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(20, 60)
            velocity_x = math.cos(angle) * speed
            velocity_y = math.sin(angle) * speed - 30
            
            size = random.randint(1, 2)
            lifetime = random.uniform(0.2, 0.5)
            color = (255, 100, 100)  # 红色
            
            particle = Particle(x, y, velocity_x, velocity_y, color, size, lifetime)
            self.particles.append(particle)
    
    def create_zombie_death(self, x: int, y: int):
        """创建僵尸死亡特效"""
        for _ in range(15):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(40, 120)
            velocity_x = math.cos(angle) * speed
            velocity_y = math.sin(angle) * speed - 20
            
            size = random.randint(2, 4)
            lifetime = random.uniform(0.4, 1.0)
            color = (100, 100, 100)  # 灰色
            
            particle = Particle(x, y, velocity_x, velocity_y, color, size, lifetime)
            self.particles.append(particle)
    
    def create_muzzle_flash(self, x: int, y: int):
        """创建射击火花特效"""
        for _ in range(3):
            velocity_x = random.uniform(30, 80)
            velocity_y = random.uniform(-20, 20)
            
            size = random.randint(1, 2)
            lifetime = random.uniform(0.1, 0.3)
            color = YELLOW
            
            particle = Particle(x, y, velocity_x, velocity_y, color, size, lifetime)
            self.particles.append(particle)
    
    def update(self, dt: float):
        """更新所有粒子"""
        # 更新粒子并移除死亡的粒子
        self.particles = [p for p in self.particles if p.update(dt)]
    
    def draw(self, screen: pygame.Surface):
        """绘制所有粒子"""
        for particle in self.particles:
            particle.draw(screen)
    
    def clear(self):
        """清空所有粒子"""
        self.particles.clear()

class ScreenShake:
    """屏幕震动效果"""
    
    def __init__(self):
        self.shake_duration = 0
        self.shake_intensity = 0
        self.shake_offset_x = 0
        self.shake_offset_y = 0
    
    def start_shake(self, duration: float, intensity: int):
        """开始震动"""
        self.shake_duration = duration
        self.shake_intensity = intensity
    
    def update(self, dt: float):
        """更新震动效果"""
        if self.shake_duration > 0:
            self.shake_duration -= dt
            
            # 计算震动偏移
            self.shake_offset_x = random.randint(-self.shake_intensity, self.shake_intensity)
            self.shake_offset_y = random.randint(-self.shake_intensity, self.shake_intensity)
            
            # 随着时间衰减强度
            current_intensity = int(self.shake_intensity * (self.shake_duration / 1.0))
            self.shake_offset_x = random.randint(-current_intensity, current_intensity)
            self.shake_offset_y = random.randint(-current_intensity, current_intensity)
        else:
            self.shake_offset_x = 0
            self.shake_offset_y = 0
    
    def get_offset(self) -> tuple:
        """获取当前震动偏移"""
        return (self.shake_offset_x, self.shake_offset_y)
    
    def is_shaking(self) -> bool:
        """检查是否正在震动"""
        return self.shake_duration > 0