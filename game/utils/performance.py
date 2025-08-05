"""
性能优化工具
"""

import pygame
import time
from typing import Dict, List

class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self):
        self.fps_history: List[float] = []
        self.frame_times: List[float] = []
        self.last_frame_time = time.time()
        self.max_history = 60  # 保存最近60帧的数据
        
        # 性能统计
        self.draw_calls = 0
        self.entity_count = 0
        self.collision_checks = 0
        
        # 显示设置
        self.show_debug = False
        self.font = pygame.font.Font(None, 24)
    
    def update(self):
        """更新性能统计"""
        current_time = time.time()
        frame_time = current_time - self.last_frame_time
        self.last_frame_time = current_time
        
        # 计算FPS
        fps = 1.0 / frame_time if frame_time > 0 else 0
        
        # 更新历史记录
        self.fps_history.append(fps)
        self.frame_times.append(frame_time * 1000)  # 转换为毫秒
        
        # 限制历史记录长度
        if len(self.fps_history) > self.max_history:
            self.fps_history.pop(0)
            self.frame_times.pop(0)
        
        # 重置计数器
        self.draw_calls = 0
        self.collision_checks = 0
    
    def add_draw_call(self):
        """增加绘制调用计数"""
        self.draw_calls += 1
    
    def add_collision_check(self):
        """增加碰撞检测计数"""
        self.collision_checks += 1
    
    def set_entity_count(self, count: int):
        """设置实体数量"""
        self.entity_count = count
    
    def get_average_fps(self) -> float:
        """获取平均FPS"""
        if not self.fps_history:
            return 0
        return sum(self.fps_history) / len(self.fps_history)
    
    def get_average_frame_time(self) -> float:
        """获取平均帧时间（毫秒）"""
        if not self.frame_times:
            return 0
        return sum(self.frame_times) / len(self.frame_times)
    
    def toggle_debug(self):
        """切换调试显示"""
        self.show_debug = not self.show_debug
    
    def draw_debug_info(self, screen: pygame.Surface):
        """绘制调试信息"""
        if not self.show_debug:
            return
        
        # 创建半透明背景
        debug_surface = pygame.Surface((300, 150))
        debug_surface.set_alpha(200)
        debug_surface.fill((0, 0, 0))
        
        # 准备调试信息
        current_fps = self.fps_history[-1] if self.fps_history else 0
        avg_fps = self.get_average_fps()
        avg_frame_time = self.get_average_frame_time()
        
        debug_info = [
            f"当前FPS: {current_fps:.1f}",
            f"平均FPS: {avg_fps:.1f}",
            f"帧时间: {avg_frame_time:.2f}ms",
            f"实体数量: {self.entity_count}",
            f"绘制调用: {self.draw_calls}",
            f"碰撞检测: {self.collision_checks}"
        ]
        
        # 绘制调试信息
        for i, info in enumerate(debug_info):
            text = self.font.render(info, True, (255, 255, 255))
            debug_surface.blit(text, (10, 10 + i * 20))
        
        # 绘制到屏幕
        screen.blit(debug_surface, (screen.get_width() - 310, 10))

class ObjectPool:
    """对象池，用于减少对象创建和销毁的开销"""
    
    def __init__(self, object_class, initial_size: int = 10):
        self.object_class = object_class
        self.available_objects = []
        self.active_objects = []
        
        # 预创建对象
        for _ in range(initial_size):
            obj = object_class()
            self.available_objects.append(obj)
    
    def get_object(self):
        """获取对象"""
        if self.available_objects:
            obj = self.available_objects.pop()
            self.active_objects.append(obj)
            return obj
        else:
            # 如果池中没有可用对象，创建新的
            obj = self.object_class()
            self.active_objects.append(obj)
            return obj
    
    def return_object(self, obj):
        """归还对象"""
        if obj in self.active_objects:
            self.active_objects.remove(obj)
            # 重置对象状态
            if hasattr(obj, 'reset'):
                obj.reset()
            self.available_objects.append(obj)
    
    def clear(self):
        """清空对象池"""
        self.available_objects.clear()
        self.active_objects.clear()

class SpatialGrid:
    """空间网格，用于优化碰撞检测"""
    
    def __init__(self, width: int, height: int, cell_size: int = 100):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.cols = (width + cell_size - 1) // cell_size
        self.rows = (height + cell_size - 1) // cell_size
        
        # 创建网格
        self.grid: List[List[List]] = [[[] for _ in range(self.cols)] for _ in range(self.rows)]
    
    def clear(self):
        """清空网格"""
        for row in self.grid:
            for cell in row:
                cell.clear()
    
    def add_object(self, obj, x: int, y: int):
        """添加对象到网格"""
        col = max(0, min(self.cols - 1, x // self.cell_size))
        row = max(0, min(self.rows - 1, y // self.cell_size))
        self.grid[row][col].append(obj)
    
    def get_nearby_objects(self, x: int, y: int, radius: int = 1):
        """获取附近的对象"""
        col = x // self.cell_size
        row = y // self.cell_size
        
        nearby_objects = []
        
        for r in range(max(0, row - radius), min(self.rows, row + radius + 1)):
            for c in range(max(0, col - radius), min(self.cols, col + radius + 1)):
                nearby_objects.extend(self.grid[r][c])
        
        return nearby_objects

def optimize_surface(surface: pygame.Surface) -> pygame.Surface:
    """优化表面以提高绘制性能"""
    if surface.get_alpha() is not None or surface.get_colorkey() is not None:
        return surface.convert_alpha()
    else:
        return surface.convert()

def batch_draw(screen: pygame.Surface, surfaces_and_positions: List[tuple]):
    """批量绘制，减少绘制调用"""
    for surface, position in surfaces_and_positions:
        screen.blit(surface, position)