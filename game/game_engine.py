"""
游戏引擎核心类
"""

import pygame
import sys
import random
from typing import List, Dict, Optional
from .constants import *
from .entities.plants import PlantManager
from .entities.zombies import ZombieManager
from .entities.bullets import BulletManager
from .entities.sun import SunManager
from .ui.game_ui import GameUI
from .utils.resource_manager import ResourceManager
from .utils.performance import PerformanceMonitor
from .effects.particles import ParticleSystem, ScreenShake

class GameEngine:
    """游戏引擎主类"""
    
    def __init__(self):
        """初始化游戏引擎"""
        # 创建游戏窗口
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        
        # 游戏状态
        self.running = True
        self.paused = False
        self.game_over = False
        self.victory = False
        
        # 游戏数据
        self.sun_count = INITIAL_SUN
        self.current_wave = 1
        self.zombies_killed = 0
        self.zombies_to_spawn = WAVE_ZOMBIE_COUNT
        
        # 选中的植物类型
        self.selected_plant = None
        
        # 时间管理
        self.last_zombie_spawn = 0
        self.wave_start_time = pygame.time.get_ticks()
        
        # 初始化管理器
        self.resource_manager = ResourceManager()
        self.plant_manager = PlantManager()
        self.zombie_manager = ZombieManager()
        self.bullet_manager = BulletManager()
        self.sun_manager = SunManager()
        self.ui = GameUI()
        self.performance_monitor = PerformanceMonitor()
        self.particle_system = ParticleSystem()
        self.screen_shake = ScreenShake()
        
        # 游戏网格（用于植物放置）
        self.grid = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        
        print("游戏引擎初始化完成")
    
    def handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.paused = not self.paused
                elif event.key == pygame.K_r and (self.game_over or self.victory):
                    self.restart_game()
                elif event.key == pygame.K_F3:
                    self.performance_monitor.toggle_debug()
            
            elif event.type == pygame.MOUSEBUTTONDOWN and not self.paused:
                if event.button == 1:  # 左键点击
                    self.handle_mouse_click(event.pos)
    
    def handle_mouse_click(self, pos):
        """处理鼠标点击事件"""
        x, y = pos
        
        # 检查是否点击了植物选择区域
        plant_selected = self.ui.handle_plant_selection(pos, self.sun_count)
        if plant_selected:
            self.selected_plant = plant_selected
            return
        
        # 检查是否点击了阳光
        if self.sun_manager.collect_sun(pos):
            self.sun_count += SUN_VALUE
            # 添加阳光收集特效
            self.particle_system.create_sun_sparkle(pos[0], pos[1])
            return
        
        # 检查是否在游戏网格内种植植物
        if self.selected_plant and self.can_plant_at(x, y):
            grid_x, grid_y = self.get_grid_position(x, y)
            if self.plant_at_grid(grid_x, grid_y, self.selected_plant):
                self.selected_plant = None
    
    def can_plant_at(self, x, y):
        """检查是否可以在指定位置种植"""
        if x < GRID_X_START or y < GRID_Y_START:
            return False
        
        grid_x = (x - GRID_X_START) // CELL_WIDTH
        grid_y = (y - GRID_Y_START) // CELL_HEIGHT
        
        if grid_x >= GRID_WIDTH or grid_y >= GRID_HEIGHT:
            return False
        
        return self.grid[grid_y][grid_x] is None
    
    def get_grid_position(self, x, y):
        """获取网格坐标"""
        grid_x = (x - GRID_X_START) // CELL_WIDTH
        grid_y = (y - GRID_Y_START) // CELL_HEIGHT
        return grid_x, grid_y
    
    def plant_at_grid(self, grid_x, grid_y, plant_type):
        """在网格位置种植植物"""
        plant_cost = PLANT_TYPES[plant_type]['cost']
        
        if self.sun_count >= plant_cost:
            # 计算屏幕坐标
            screen_x = GRID_X_START + grid_x * CELL_WIDTH + CELL_WIDTH // 2
            screen_y = GRID_Y_START + grid_y * CELL_HEIGHT + CELL_HEIGHT // 2
            
            # 创建植物
            plant = self.plant_manager.create_plant(plant_type, screen_x, screen_y, grid_x, grid_y)
            if plant:
                self.grid[grid_y][grid_x] = plant
                self.sun_count -= plant_cost
                return True
        
        return False
    
    def update(self, dt):
        """更新游戏状态"""
        if self.paused or self.game_over or self.victory:
            return
        
        current_time = pygame.time.get_ticks()
        
        # 生成僵尸
        if (current_time - self.last_zombie_spawn > ZOMBIE_SPAWN_INTERVAL and 
            self.zombies_to_spawn > 0):
            self.spawn_zombie()
            self.last_zombie_spawn = current_time
            self.zombies_to_spawn -= 1
        
        # 更新各个管理器
        self.plant_manager.update(dt, current_time)
        self.zombie_manager.update(dt)
        self.bullet_manager.update(dt)
        self.sun_manager.update(dt)
        self.particle_system.update(dt)
        self.screen_shake.update(dt)
        
        # 更新性能监控
        total_entities = (len(self.plant_manager.plants) + 
                         len(self.zombie_manager.zombies) + 
                         len(self.bullet_manager.bullets) + 
                         len(self.sun_manager.suns))
        self.performance_monitor.set_entity_count(total_entities)
        
        # 处理植物攻击
        self.handle_plant_attacks(current_time)
        
        # 处理碰撞检测
        self.handle_collisions()
        
        # 处理向日葵产生阳光
        self.handle_sunflower_sun_production(current_time)
        
        # 检查游戏结束条件
        self.check_game_over()
        
        # 检查胜利条件
        self.check_victory()
    
    def spawn_zombie(self):
        """生成僵尸"""
        # 随机选择僵尸类型
        zombie_types = list(ZOMBIE_TYPES.keys())
        weights = [4, 2, 1, 1]  # 普通僵尸出现概率更高
        zombie_type = random.choices(zombie_types, weights=weights)[0]
        
        # 随机选择行
        row = random.randint(0, GRID_HEIGHT - 1)
        
        self.zombie_manager.spawn_zombie(zombie_type, row)
    
    def handle_plant_attacks(self, current_time):
        """处理植物攻击"""
        for plant in self.plant_manager.plants:
            if plant.can_attack(current_time):
                # 查找同一行的僵尸
                targets = self.zombie_manager.get_zombies_in_row(plant.grid_y)
                if targets:
                    # 攻击最近的僵尸
                    target = min(targets, key=lambda z: z.x)
                    if plant.plant_type == 'cherrybomb':
                        # 樱桃炸弹爆炸，伤害范围内所有僵尸
                        self.handle_cherry_bomb_explosion(plant)
                    else:
                        # 普通攻击，发射子弹
                        bullet_type = 'ice_pea' if plant.plant_type == 'snowpea' else 'pea'
                        self.bullet_manager.create_bullet(
                            plant.x, plant.y, plant.grid_y, bullet_type
                        )
                        # 添加射击特效
                        self.particle_system.create_muzzle_flash(plant.x + 30, plant.y)
                    plant.attack()
    
    def handle_cherry_bomb_explosion(self, cherry_bomb):
        """处理樱桃炸弹爆炸"""
        explosion_range = 1  # 爆炸范围（格子数）
        
        # 获取爆炸范围内的所有僵尸
        for zombie in self.zombie_manager.zombies[:]:  # 使用切片避免修改列表时出错
            # 计算僵尸的网格位置
            zombie_grid_x = (zombie.x - GRID_X_START) // CELL_WIDTH
            zombie_grid_y = zombie.row
            
            # 检查是否在爆炸范围内
            if (abs(zombie_grid_x - cherry_bomb.grid_x) <= explosion_range and
                abs(zombie_grid_y - cherry_bomb.grid_y) <= explosion_range):
                zombie.take_damage(1800)  # 樱桃炸弹造成巨大伤害
        
        # 添加爆炸特效和屏幕震动
        self.particle_system.create_explosion(cherry_bomb.x, cherry_bomb.y, RED, 30)
        self.screen_shake.start_shake(0.3, 8)
        
        # 移除樱桃炸弹
        self.plant_manager.remove_plant(cherry_bomb)
        self.grid[cherry_bomb.grid_y][cherry_bomb.grid_x] = None
    
    def handle_collisions(self):
        """处理碰撞检测"""
        # 子弹与僵尸的碰撞
        for bullet in self.bullet_manager.bullets[:]:
            for zombie in self.zombie_manager.zombies:
                if (bullet.row == zombie.row and 
                    bullet.x >= zombie.x - 30 and bullet.x <= zombie.x + 30):
                    
                    # 子弹击中僵尸
                    zombie.take_damage(BULLET_DAMAGE)
                    
                    # 如果是冰豌豆，冻结僵尸
                    if bullet.bullet_type == 'ice_pea':
                        zombie.freeze()
                    
                    # 移除子弹
                    self.bullet_manager.remove_bullet(bullet)
                    break
        
        # 僵尸与植物的碰撞
        for zombie in self.zombie_manager.zombies:
            zombie_grid_x = (zombie.x - GRID_X_START) // CELL_WIDTH
            if (zombie_grid_x >= 0 and zombie_grid_x < GRID_WIDTH and
                self.grid[zombie.row][zombie_grid_x] is not None):
                
                plant = self.grid[zombie.row][zombie_grid_x]
                
                # 僵尸开始吃植物
                if not zombie.eating:
                    zombie.start_eating()
                
                # 对植物造成伤害
                plant.take_damage(zombie.damage * 0.016)  # 每帧伤害
                
                # 添加植物受伤特效
                if random.random() < 0.1:  # 10%概率产生特效
                    self.particle_system.create_plant_damage(plant.x, plant.y)
                
                # 如果植物死亡，移除它
                if plant.health <= 0:
                    self.plant_manager.remove_plant(plant)
                    self.grid[zombie.row][zombie_grid_x] = None
                    zombie.stop_eating()
            else:
                zombie.stop_eating()
        
        # 移除死亡的僵尸
        for zombie in self.zombie_manager.zombies[:]:
            if zombie.health <= 0:
                # 添加僵尸死亡特效
                self.particle_system.create_zombie_death(zombie.x, zombie.y)
                self.zombie_manager.remove_zombie(zombie)
                self.zombies_killed += 1
    
    def handle_sunflower_sun_production(self, current_time):
        """处理向日葵产生阳光"""
        for plant in self.plant_manager.plants:
            if (plant.plant_type == 'sunflower' and 
                current_time - plant.last_sun_time > SUNFLOWER_SUN_INTERVAL):
                
                # 创建阳光
                self.sun_manager.create_sun(plant.x, plant.y, fall=False)
                plant.last_sun_time = current_time
    
    def check_game_over(self):
        """检查游戏是否结束"""
        for zombie in self.zombie_manager.zombies:
            if zombie.x <= GRID_X_START - 50:  # 僵尸到达房子
                self.game_over = True
                return
    
    def check_victory(self):
        """检查是否获胜"""
        if (self.zombies_to_spawn <= 0 and 
            len(self.zombie_manager.zombies) == 0):
            self.victory = True
    
    def restart_game(self):
        """重新开始游戏"""
        self.game_over = False
        self.victory = False
        self.sun_count = INITIAL_SUN
        self.current_wave = 1
        self.zombies_killed = 0
        self.zombies_to_spawn = WAVE_ZOMBIE_COUNT
        self.selected_plant = None
        
        # 清空所有实体
        self.plant_manager.clear()
        self.zombie_manager.clear()
        self.bullet_manager.clear()
        self.sun_manager.clear()
        self.particle_system.clear()
        
        # 清空网格
        self.grid = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        
        # 重置时间
        self.last_zombie_spawn = 0
        self.wave_start_time = pygame.time.get_ticks()
    
    def render(self):
        """渲染游戏画面"""
        # 获取屏幕震动偏移
        shake_x, shake_y = self.screen_shake.get_offset()
        
        # 清空屏幕
        self.screen.fill(LIGHT_GREEN)
        
        # 创建临时表面用于震动效果
        if self.screen_shake.is_shaking():
            temp_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            temp_surface.fill(LIGHT_GREEN)
            draw_surface = temp_surface
        else:
            draw_surface = self.screen
        
        # 绘制游戏网格
        self.draw_grid_on_surface(draw_surface)
        
        # 绘制各个游戏对象
        self.plant_manager.draw(draw_surface)
        self.zombie_manager.draw(draw_surface)
        self.bullet_manager.draw(draw_surface)
        self.sun_manager.draw(draw_surface)
        self.particle_system.draw(draw_surface)
        
        # 绘制UI
        self.ui.draw(draw_surface, self.sun_count, self.selected_plant, 
                    self.current_wave, self.zombies_killed)
        
        # 如果有震动效果，将临时表面绘制到屏幕上
        if self.screen_shake.is_shaking():
            self.screen.blit(temp_surface, (shake_x, shake_y))
        
        # 绘制游戏状态信息
        if self.paused:
            self.draw_pause_screen()
        elif self.game_over:
            self.draw_game_over_screen()
        elif self.victory:
            self.draw_victory_screen()
        
        # 绘制性能信息
        self.performance_monitor.draw_debug_info(self.screen)
        
        pygame.display.flip()
        
        # 更新性能监控
        self.performance_monitor.update()
    
    def draw_grid_on_surface(self, surface):
        """在指定表面绘制游戏网格"""
        for row in range(GRID_HEIGHT):
            for col in range(GRID_WIDTH):
                x = GRID_X_START + col * CELL_WIDTH
                y = GRID_Y_START + row * CELL_HEIGHT
                
                # 绘制网格边框
                pygame.draw.rect(surface, DARK_GREEN, 
                               (x, y, CELL_WIDTH, CELL_HEIGHT), 2)
                
                # 如果选中了植物，高亮显示可种植的格子
                if (self.selected_plant and self.grid[row][col] is None):
                    pygame.draw.rect(surface, (200, 255, 200), 
                                   (x + 2, y + 2, CELL_WIDTH - 4, CELL_HEIGHT - 4))
    
    def draw_grid(self):
        """绘制游戏网格（兼容性方法）"""
        self.draw_grid_on_surface(self.screen)
    
    def draw_pause_screen(self):
        """绘制暂停屏幕"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        font = pygame.font.Font(None, 74)
        text = font.render("游戏暂停", True, WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(text, text_rect)
        
        font_small = pygame.font.Font(None, 36)
        instruction = font_small.render("按ESC继续游戏", True, WHITE)
        instruction_rect = instruction.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(instruction, instruction_rect)
    
    def draw_game_over_screen(self):
        """绘制游戏结束屏幕"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(RED)
        self.screen.blit(overlay, (0, 0))
        
        font = pygame.font.Font(None, 74)
        text = font.render("游戏结束", True, WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(text, text_rect)
        
        font_small = pygame.font.Font(None, 36)
        instruction = font_small.render("按R重新开始", True, WHITE)
        instruction_rect = instruction.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(instruction, instruction_rect)
    
    def draw_victory_screen(self):
        """绘制胜利屏幕"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(GREEN)
        self.screen.blit(overlay, (0, 0))
        
        font = pygame.font.Font(None, 74)
        text = font.render("胜利！", True, WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(text, text_rect)
        
        font_small = pygame.font.Font(None, 36)
        score_text = font_small.render(f"消灭僵尸: {self.zombies_killed}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40))
        self.screen.blit(score_text, score_rect)
        
        instruction = font_small.render("按R重新开始", True, WHITE)
        instruction_rect = instruction.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
        self.screen.blit(instruction, instruction_rect)
    
    def run(self):
        """运行游戏主循环"""
        print("开始游戏主循环")
        
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # 转换为秒
            
            # 处理事件
            self.handle_events()
            
            # 更新游戏状态
            self.update(dt)
            
            # 渲染画面
            self.render()
        
        print("游戏结束")