"""
资源管理器
"""

import pygame
import os
from typing import Dict, Optional
from ..constants import *

class ResourceManager:
    """资源管理器"""
    
    def __init__(self):
        self.images: Dict[str, pygame.Surface] = {}
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.loaded = False
        
        # 尝试加载资源
        self.load_resources()
    
    def load_resources(self):
        """加载游戏资源"""
        try:
            # 加载图片资源
            self.load_images()
            
            # 加载音效资源
            self.load_sounds()
            
            self.loaded = True
            print("资源加载完成")
            
        except Exception as e:
            print(f"资源加载失败，使用默认资源: {e}")
            self.create_default_resources()
    
    def load_images(self):
        """加载图片资源"""
        for name, path in IMAGES.items():
            if os.path.exists(path):
                try:
                    image = pygame.image.load(path).convert_alpha()
                    self.images[name] = image
                except pygame.error as e:
                    print(f"无法加载图片 {path}: {e}")
                    self.images[name] = self.create_default_image(name)
            else:
                # 如果文件不存在，创建默认图片
                self.images[name] = self.create_default_image(name)
    
    def load_sounds(self):
        """加载音效资源"""
        for name, path in SOUNDS.items():
            if os.path.exists(path):
                try:
                    sound = pygame.mixer.Sound(path)
                    self.sounds[name] = sound
                except pygame.error as e:
                    print(f"无法加载音效 {path}: {e}")
            else:
                print(f"音效文件不存在: {path}")
    
    def create_default_resources(self):
        """创建默认资源"""
        # 创建默认图片
        for name in IMAGES.keys():
            self.images[name] = self.create_default_image(name)
        
        print("使用默认图形资源")
    
    def create_default_image(self, name: str) -> pygame.Surface:
        """创建默认图片"""
        if name == 'background':
            surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            surface.fill(LIGHT_GREEN)
            return surface
        
        elif name in ['peashooter', 'sunflower', 'wallnut', 'cherrybomb', 'repeater', 'snowpea']:
            surface = pygame.Surface((60, 80), pygame.SRCALPHA)
            
            if name == 'peashooter':
                pygame.draw.circle(surface, GREEN, (30, 40), 25)
                pygame.draw.circle(surface, DARK_GREEN, (30, 40), 25, 3)
                
            elif name == 'sunflower':
                pygame.draw.circle(surface, YELLOW, (30, 30), 20)
                pygame.draw.circle(surface, (255, 165, 0), (30, 30), 20, 3)
                
            elif name == 'wallnut':
                pygame.draw.rect(surface, BROWN, (10, 10, 40, 60))
                pygame.draw.rect(surface, (101, 67, 33), (10, 10, 40, 60), 3)
                
            elif name == 'cherrybomb':
                pygame.draw.circle(surface, RED, (20, 40), 15)
                pygame.draw.circle(surface, RED, (40, 40), 15)
                
            elif name == 'repeater':
                pygame.draw.circle(surface, GREEN, (30, 25), 18)
                pygame.draw.circle(surface, GREEN, (30, 55), 18)
                
            elif name == 'snowpea':
                pygame.draw.circle(surface, BLUE, (30, 40), 25)
                pygame.draw.circle(surface, (0, 0, 139), (30, 40), 25, 3)
            
            return surface
        
        elif name.startswith('zombie_'):
            surface = pygame.Surface((60, 80), pygame.SRCALPHA)
            
            # 基础僵尸形状
            pygame.draw.circle(surface, GRAY, (30, 20), 15)
            pygame.draw.rect(surface, GRAY, (20, 35, 20, 30))
            pygame.draw.circle(surface, RED, (25, 15), 3)
            pygame.draw.circle(surface, RED, (35, 15), 3)
            
            if name == 'zombie_conehead':
                pygame.draw.polygon(surface, (255, 165, 0), 
                                  [(15, 10), (45, 10), (40, 25), (20, 25)])
            elif name == 'zombie_buckethead':
                pygame.draw.rect(surface, (192, 192, 192), (18, 5, 24, 30))
            elif name == 'zombie_football':
                pygame.draw.ellipse(surface, (64, 64, 64), (15, 8, 30, 20))
            
            return surface
        
        elif name in ['pea', 'ice_pea']:
            surface = pygame.Surface((12, 12), pygame.SRCALPHA)
            color = GREEN if name == 'pea' else BLUE
            pygame.draw.circle(surface, color, (6, 6), 5)
            return surface
        
        elif name == 'sun':
            surface = pygame.Surface((40, 40), pygame.SRCALPHA)
            pygame.draw.circle(surface, YELLOW, (20, 20), 18)
            pygame.draw.circle(surface, (255, 215, 0), (20, 20), 18, 2)
            return surface
        
        else:
            # 默认图片
            surface = pygame.Surface((50, 50))
            surface.fill(WHITE)
            pygame.draw.rect(surface, BLACK, (0, 0, 50, 50), 2)
            return surface
    
    def get_image(self, name: str) -> Optional[pygame.Surface]:
        """获取图片"""
        return self.images.get(name)
    
    def get_sound(self, name: str) -> Optional[pygame.mixer.Sound]:
        """获取音效"""
        return self.sounds.get(name)
    
    def play_sound(self, name: str, volume: float = 1.0):
        """播放音效"""
        sound = self.get_sound(name)
        if sound:
            sound.set_volume(volume)
            sound.play()
        else:
            # 如果没有音效文件，可以在控制台输出提示
            print(f"播放音效: {name}")
    
    def preload_images(self, names: list):
        """预加载指定图片"""
        for name in names:
            if name not in self.images:
                path = IMAGES.get(name)
                if path and os.path.exists(path):
                    try:
                        image = pygame.image.load(path).convert_alpha()
                        self.images[name] = image
                    except pygame.error as e:
                        print(f"预加载图片失败 {path}: {e}")
    
    def clear_cache(self):
        """清理资源缓存"""
        self.images.clear()
        self.sounds.clear()
        print("资源缓存已清理")