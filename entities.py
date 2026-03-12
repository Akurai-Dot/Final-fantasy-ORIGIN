import js
from game_constants import LEVEL_UP_STATS, GRAVITY, WORLD_FLOOR

class Particle:
    def __init__(self, x, y, vx, vy, color, life):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.max_life = life

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

class Fireball:
    def __init__(self, x, y, direction, dmg):
        self.x = x
        self.y = y
        self.vx = direction * 12
        self.vy = 0
        self.width = 32
        self.height = 32
        self.dmg = dmg
        self.life = 60

    def update(self):
        self.x += self.vx
        self.life -= 1

class Entity:
    def __init__(self, x, y, width, height, hp):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.hp = hp
        self.max_hp = hp
        self.vx = 0
        self.vy = 0
        self.direction = 1
        self.is_attacking = False
        self.attack_timer = 0
        self.on_ground = False
        self.is_dead = False

    def update_physics(self):
        if self.is_dead:
            return
        self.x += self.vx
        self.y += self.vy
        if not self.on_ground:
            self.vy += GRAVITY
        floor_limit = WORLD_FLOOR - self.height
        if self.y > floor_limit:
            self.y = floor_limit
            self.vy = 0
            self.on_ground = True
        else:
            self.on_ground = False

class Player(Entity):
    def __init__(self):
        super().__init__(100, 400, 64, 64, 100)
        self.lvl = 1
        self.exp = 0
        self.next_exp = LEVEL_UP_STATS[1]["exp"]
        self.mp = 50
        self.max_mp = 50
        self.base_dmg = 10
        self.sword_dmg = 0
        self.armor_def = 0
        self.extra_speed = 0
        self.crit_chance = 5
        self.score = 0
        self.equipment = {"sword": None, "armor": None, "accessory": None}

    def get_total_dmg(self):
        import random
        dmg = self.base_dmg + self.sword_dmg
        if random.random() < (self.crit_chance / 100.0):
            return dmg * 2
        return dmg

    def get_total_speed(self):
        from game_constants import PLAYER_SPEED
        return PLAYER_SPEED + self.extra_speed

    def apply_loot(self, item_type, stats):
        if item_type == "swords":
            self.sword_dmg = stats.get("dmg", 0)
            self.equipment["sword"] = stats["name"]
        elif item_type == "armors":
            self.armor_def = stats.get("def", 0)
            self.equipment["armor"] = stats["name"]
        elif item_type == "accessories":
            self.extra_speed = stats.get("spd", 0)
            self.crit_chance = 5 + stats.get("crit", 0)
            self.equipment["accessory"] = stats["name"]

    def take_damage(self, amount):
        final_dmg = max(1, amount - self.armor_def)
        self.hp = max(0, self.hp - final_dmg)

    def update(self):
        self.update_physics()
        if self.attack_timer > 0:
            self.attack_timer -= 1
        else:
            self.is_attacking = False
        # Natural MP Regen
        if self.mp < self.max_mp:
            self.mp += 0.05

    def level_up(self):
        self.exp -= self.next_exp
        self.lvl += 1
        stats = LEVEL_UP_STATS.get(self.lvl, LEVEL_UP_STATS[15])
        self.max_hp += stats["hp"]
        self.hp = self.max_hp
        self.max_mp += 5
        self.mp = self.max_mp
        self.base_dmg += stats["dmg"]
        self.next_exp = stats["exp"]

class Enemy(Entity):
    def __init__(self, x, y, type="goblin"):
        hp_map = {"goblin": 25, "beholder": 80, "boss": 500, "shinryu": 2500}
        hp = hp_map.get(type, 25)
        super().__init__(x, y, 64, 64, hp)
        self.type = type
        self.speed = 2 if type != "shinryu" else 4
        self.dmg = 5 if type != "shinryu" else 20

    def update(self, player_x):
        self.update_physics()
        if abs(self.x - player_x) > 50:
            if self.x < player_x:
                self.vx = self.speed
                self.direction = 1
            else:
                self.vx = -self.speed
                self.direction = -1
        else:
            self.vx = 0

class Chest(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 48, 48, 1)
        self.is_opened = False
