"""
游戏用户界面
"""

import pygame
from typing import Optional
from ..constants import *

class PlantCard:
    """植物卡片类"""
    
    def __init__(self, plant_type: str, x: int, y: int):
        self.plant_type = plant_type
        self.x = x
        self.y = y
        self.width = 65
        self.height = 90
        self.rect = pygame.Rect(x, y, self.width, self.height)
        
        # 获取植物配置
        self.config = PLANT_TYPES[plant_type]
        self.cost = self.config['cost']
        self.cooldown = self.config['cooldown']
        
        # 冷却状态
        self.last_use_time = 0
        self.available = True
        
        # 创建卡片表面
        self.create_surface()
    
    def create_surface(self):
        """创建卡片显示表面"""
        self.surface = pygame.Surface((self.width, self.height))
        self.surface.fill(WHITE)
        
        # 绘制边框
        pygame.draw.rect(self.surface, BLACK, (0, 0, self.width, self.height), 2)
        
        # 绘制植物图标（简化版）
        icon_rect = pygame.Rect(5, 5, 55, 55)
        
        if self.plant_type == 'peashooter':
            pygame.draw.circle(self.surface, GREEN, (32, 32), 25)
            pygame.draw.circle(self.surface, DARK_GREEN, (32, 32), 25, 2)
            
        elif self.plant_type == 'sunflower':
            pygame.draw.circle(self.surface, YELLOW, (32, 32), 25)
            pygame.draw.circle(self.surface, (255, 165, 0), (32, 32), 25, 2)
            
        elif self.plant_type == 'wallnut':
            pygame.draw.rect(self.surface, BROWN, (12, 12, 40, 40))
            pygame.draw.rect(self.surface, (101, 67, 33), (12, 12, 40, 40), 2)
            
        elif self.plant_type == 'cherrybomb':
            pygame.draw.circle(self.surface, RED, (22, 32), 12)
            pygame.draw.circle(self.surface, RED, (42, 32), 12)
            
        elif self.plant_type == 'repeater':
            pygame.draw.circle(self.surface, GREEN, (32, 22), 15)
            pygame.draw.circle(self.surface, GREEN, (32, 42), 15)
            
        elif self.plant_type == 'snowpea':
            pygame.draw.circle(self.surface, BLUE, (32, 32), 25)
            pygame.draw.circle(self.surface, (0, 0, 139), (32, 32), 25, 2)
        
        # 绘制阳光消耗
        font = pygame.font.Font(None, 20)
        cost_text = font.render(str(self.cost), True, BLACK)
        self.surface.blit(cost_text, (5, 65))
    
    def update(self, current_time: int):
        """更新卡片状态"""
        if not self.available:
            if current_time - self.last_use_time >= self.cooldown:
                self.available = True
    
    def use(self):
        """使用卡片"""
        if self.available:
            self.available = False
            self.last_use_time = pygame.time.get_ticks()
            return True
        return False
    
    def can_afford(self, sun_count: int) -> bool:
        """检查是否能负担得起"""
        return sun_count >= self.cost and self.available
    
    def is_clicked(self, pos) -> bool:
        """检查是否被点击"""
        return self.rect.collidepoint(pos)
    
    def draw(self, screen: pygame.Surface, sun_count: int, selected: bool = False):
        """绘制卡片"""
        # 复制表面以避免修改原始表面
        card_surface = self.surface.copy()
        
        # 如果不能负担或不可用，变暗
        if not self.can_afford(sun_count):
            dark_overlay = pygame.Surface((self.width, self.height))
            dark_overlay.set_alpha(128)
            dark_overlay.fill(GRAY)
            card_surface.blit(dark_overlay, (0, 0))
        
        # 如果被选中，添加高亮边框
        if selected:
            pygame.draw.rect(card_surface, YELLOW, (0, 0, self.width, self.height), 4)
        
        screen.blit(card_surface, (self.x, self.y))
        
        # 绘制冷却时间覆盖
        if not self.available:
            current_time = pygame.time.get_ticks()
            cooldown_progress = (current_time - self.last_use_time) / self.cooldown
            if cooldown_progress < 1.0:
                overlay_height = int(self.height * (1.0 - cooldown_progress))
                overlay = pygame.Surface((self.width, overlay_height))
                overlay.set_alpha(150)
                overlay.fill(BLACK)
                screen.blit(overlay, (self.x, self.y))

class GameUI:
    """游戏用户界面"""
    
    def __init__(self):
        # 植物卡片
        self.plant_cards = []
        self.create_plant_cards()
        
        # 字体
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 24)
        
        # UI区域
        self.ui_rect = pygame.Rect(0, 0, 200, SCREEN_HEIGHT)
        
        # 选中的植物
        self.selected_plant = None
    
    def create_plant_cards(self):
        """创建植物卡片"""
        plant_types = ['peashooter', 'sunflower', 'wallnut', 'cherrybomb', 'repeater', 'snowpea']
        
        for i, plant_type in enumerate(plant_types):
            x = 10
            y = 100 + i * 95
            card = PlantCard(plant_type, x, y)
            self.plant_cards.append(card)
    
    def handle_plant_selection(self, pos, sun_count: int) -> Optional[str]:
        """处理植物选择"""
        for card in self.plant_cards:
            if card.is_clicked(pos) and card.can_afford(sun_count):
                if card.use():
                    return card.plant_type
        return None
    
    def update(self):
        """更新UI"""
        current_time = pygame.time.get_ticks()
        for card in self.plant_cards:
            card.update(current_time)
    
    def draw(self, screen: pygame.Surface, sun_count: int, selected_plant: Optional[str], 
             wave: int, zombies_killed: int):
        """绘制UI"""
        # 绘制UI背景
        pygame.draw.rect(screen, (101, 67, 33), self.ui_rect)
        pygame.draw.rect(screen, BLACK, self.ui_rect, 3)
        
        # 绘制阳光计数器
        sun_text = self.font_large.render(f"阳光: {sun_count}", True, YELLOW)
        screen.blit(sun_text, (10, 10))
        
        # 绘制波数信息
        wave_text = self.font_medium.render(f"第 {wave} 波", True, WHITE)
        screen.blit(wave_text, (10, 50))
        
        # 绘制击杀数
        kill_text = self.font_small.render(f"击杀: {zombies_killed}", True, WHITE)
        screen.blit(kill_text, (10, 75))
        
        # 绘制植物卡片
        for card in self.plant_cards:
            is_selected = selected_plant == card.plant_type
            card.draw(screen, sun_count, is_selected)
        
        # 绘制游戏说明
        instructions = [
            "游戏控制:",
            "点击植物卡片选择",
            "点击草坪种植",
            "点击阳光收集",
            "ESC - 暂停游戏"
        ]
        
        start_y = SCREEN_HEIGHT - 150
        for i, instruction in enumerate(instructions):
            text = self.font_small.render(instruction, True, WHITE)
            screen.blit(text, (10, start_y + i * 25))
    
    def draw_tooltip(self, screen: pygame.Surface, pos, plant_type: str):
        """绘制植物信息提示"""
        if plant_type not in PLANT_TYPES:
            return
        
        config = PLANT_TYPES[plant_type]
        
        # 创建提示框
        tooltip_width = 200
        tooltip_height = 80
        tooltip_x = pos[0] + 10
        tooltip_y = pos[1] - tooltip_height - 10
        
        # 确保提示框在屏幕内
        if tooltip_x + tooltip_width > SCREEN_WIDTH:
            tooltip_x = pos[0] - tooltip_width - 10
        if tooltip_y < 0:
            tooltip_y = pos[1] + 10
        
        # 绘制提示框背景
        tooltip_rect = pygame.Rect(tooltip_x, tooltip_y, tooltip_width, tooltip_height)
        pygame.draw.rect(screen, (255, 255, 200), tooltip_rect)
        pygame.draw.rect(screen, BLACK, tooltip_rect, 2)
        
        # 绘制植物信息
        info_lines = [
            f"植物: {plant_type}",
            f"消耗: {config['cost']} 阳光",
            f"生命值: {config['health']}",
            f"冷却: {config['cooldown']/1000:.1f}秒"
        ]
        
        for i, line in enumerate(info_lines):
            text = self.font_small.render(line, True, BLACK)
            screen.blit(text, (tooltip_x + 5, tooltip_y + 5 + i * 18))