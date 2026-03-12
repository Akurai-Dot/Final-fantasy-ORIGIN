# Final Fantasy ORIGIN - Constants and Balancing

CANVAS_WIDTH = 1280
CANVAS_HEIGHT = 720
GRAVITY = 0.5
PLAYER_SPEED = 5
JUMP_FORCE = -12
WORLD_FLOOR = 520

# Leveling Table
LEVEL_UP_STATS = {
    1: {"exp": 100, "hp": 10, "dmg": 2},
    2: {"exp": 100, "hp": 10, "dmg": 2},
    3: {"exp": 100, "hp": 10, "dmg": 2},
    4: {"exp": 100, "hp": 10, "dmg": 2},
    5: {"exp": 100, "hp": 10, "dmg": 2},
    6: {"exp": 500, "hp": 25, "dmg": 5},
    7: {"exp": 500, "hp": 25, "dmg": 5},
    8: {"exp": 500, "hp": 25, "dmg": 5},
    9: {"exp": 500, "hp": 25, "dmg": 5},
    10: {"exp": 500, "hp": 25, "dmg": 5},
    11: {"exp": 1200, "hp": 50, "dmg": 10},
    12: {"exp": 1200, "hp": 50, "dmg": 10},
    13: {"exp": 1200, "hp": 50, "dmg": 10},
    14: {"exp": 1200, "hp": 50, "dmg": 10},
    15: {"exp": 1200, "hp": 50, "dmg": 10},
}

# Assets Mapping
ASSETS = {
    "player": "assets/sprites/warrior.png",
    "background_act1": "assets/backgrounds/forest.png",
    "background_act2": "assets/backgrounds/volcano.png",
    "background_act3": "assets/backgrounds/temple.png",
    "enemy_goblin": "assets/sprites/goblin.png",
    "boss_garland": "assets/sprites/garland.png",
    "boss_chimera": "assets/sprites/chimera.png",
    "boss_shinryu": "assets/sprites/shinryu.png",
    "chest": "assets/ui/chest.png"
}

SFX = {
    "hit": "https://raw.githubusercontent.com/ShalawHL/Pixel-Art-Side-Scroller-Assets/main/sfx_hit.wav",
    "slash": "https://raw.githubusercontent.com/ShalawHL/Pixel-Art-Side-Scroller-Assets/main/sfx_slash.wav",
    "loot": "https://raw.githubusercontent.com/ShalawHL/Pixel-Art-Side-Scroller-Assets/main/sfx_loot.wav",
    "lvlup": "https://raw.githubusercontent.com/ShalawHL/Pixel-Art-Side-Scroller-Assets/main/sfx_lvlup.wav",
    "fire": "https://raw.githubusercontent.com/ShalawHL/Pixel-Art-Side-Scroller-Assets/main/sfx_fire.wav"
}

# Equipment Settings
LOOT_TABLE = {
    "swords": [
        {"name": "Espada de Bronze", "dmg": 5, "rarity": "Common"},
        {"name": "Espada de Ferro", "dmg": 12, "rarity": "Uncommon"},
        {"name": "Excalibur", "dmg": 45, "rarity": "Legendary"}
    ],
    "armors": [
        {"name": "Armadura de Couro", "def": 2, "rarity": "Common"},
        {"name": "Cota de Malha", "def": 8, "rarity": "Uncommon"},
        {"name": "Armadura de Cristal", "def": 25, "rarity": "Legendary"}
    ],
    "accessories": [
        {"name": "Anel de Velocidade", "spd": 2, "rarity": "Uncommon"},
        {"name": "Amuleto de Crítico", "crit": 15, "rarity": "Rare"}
    ]
}
