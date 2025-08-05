"""
游戏常量配置
"""

# 屏幕设置
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
FPS = 60

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
LIGHT_GREEN = (144, 238, 144)
DARK_GREEN = (0, 100, 0)

# 游戏网格设置
GRID_WIDTH = 9
GRID_HEIGHT = 5
GRID_X_START = 220
GRID_Y_START = 80
CELL_WIDTH = 80
CELL_HEIGHT = 100

# 植物设置
PLANT_TYPES = {
    'peashooter': {'cost': 100, 'cooldown': 5000, 'health': 300},
    'sunflower': {'cost': 50, 'cooldown': 7500, 'health': 300},
    'wallnut': {'cost': 50, 'cooldown': 30000, 'health': 4000},
    'cherrybomb': {'cost': 150, 'cooldown': 50000, 'health': 300},
    'repeater': {'cost': 200, 'cooldown': 5000, 'health': 300},
    'snowpea': {'cost': 175, 'cooldown': 5000, 'health': 300}
}

# 僵尸设置
ZOMBIE_TYPES = {
    'normal': {'health': 200, 'speed': 20, 'damage': 100},
    'conehead': {'health': 640, 'speed': 20, 'damage': 100},
    'buckethead': {'health': 1370, 'speed': 20, 'damage': 100},
    'football': {'health': 1670, 'speed': 40, 'damage': 100}
}

# 子弹设置
BULLET_SPEED = 200
BULLET_DAMAGE = 20
FROZEN_DURATION = 3000  # 冰冻持续时间（毫秒）

# 阳光设置
SUN_VALUE = 25
SUN_FALL_SPEED = 50
SUNFLOWER_SUN_INTERVAL = 24000  # 向日葵产生阳光的间隔

# 游戏设置
INITIAL_SUN = 50
ZOMBIE_SPAWN_INTERVAL = 10000  # 僵尸生成间隔
WAVE_ZOMBIE_COUNT = 10  # 每波僵尸数量

# 音效文件路径
SOUNDS = {
    'plant': 'assets/sounds/plant.wav',
    'shoot': 'assets/sounds/shoot.wav',
    'zombie_hit': 'assets/sounds/zombie_hit.wav',
    'sun_collect': 'assets/sounds/sun_collect.wav',
    'explosion': 'assets/sounds/explosion.wav',
    'zombie_eating': 'assets/sounds/zombie_eating.wav'
}

# 图片文件路径
IMAGES = {
    'background': 'assets/images/background.png',
    'peashooter': 'assets/images/peashooter.png',
    'sunflower': 'assets/images/sunflower.png',
    'wallnut': 'assets/images/wallnut.png',
    'cherrybomb': 'assets/images/cherrybomb.png',
    'repeater': 'assets/images/repeater.png',
    'snowpea': 'assets/images/snowpea.png',
    'zombie_normal': 'assets/images/zombie_normal.png',
    'zombie_conehead': 'assets/images/zombie_conehead.png',
    'zombie_buckethead': 'assets/images/zombie_buckethead.png',
    'zombie_football': 'assets/images/zombie_football.png',
    'pea': 'assets/images/pea.png',
    'ice_pea': 'assets/images/ice_pea.png',
    'sun': 'assets/images/sun.png'
}