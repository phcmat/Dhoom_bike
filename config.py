# config.py

# Window
WIDTH = 500
HEIGHT = 700
FPS = 60

# Road
ROAD_LEFT = 90
ROAD_RIGHT = WIDTH - 90
LANES = 3
LANE_LINE_DASH_H = 30
LANE_LINE_GAP = 30
ROAD_SCROLL_SPEED = 8

# Bike movement
BIKE_SPEED_X = 7
BIKE_SPEED_Y = 6  # front/back

# Spawn and obstacles
SPAWN_COOLDOWN_MS = 650
OBSTACLE_MIN_SPEED = 6
OBSTACLE_MAX_SPEED = 12

# Sprite sizes
BIKE_SIZE = (60, 95)     # top view bike
CAR_SIZE  = (160, 140)    # top view car

# Gameplay bounds (bike stays in this vertical range)
BIKE_MIN_Y = 120
BIKE_MAX_Y = HEIGHT - 90
