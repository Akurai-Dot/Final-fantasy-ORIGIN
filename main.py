import js
from pyodide.ffi import create_proxy
from game_constants import (
    ASSETS, SFX, CANVAS_WIDTH, CANVAS_HEIGHT, PLAYER_SPEED, JUMP_FORCE, WORLD_FLOOR
)
from entities import Player, Enemy, Chest, Particle, Fireball
import math
import random

class Game:
    def __init__(self):
        self.canvas = js.document.getElementById("game-canvas")
        self.ctx = self.canvas.getContext("2d")
        self.canvas.width = CANVAS_WIDTH
        self.canvas.height = CANVAS_HEIGHT
        
        self.player = Player()
        self.enemies = []
        self.chests = []
        self.particles = []
        self.projectiles = []
        
        self.keys = {}
        self.frame = 0
        self.act = 1
        self.game_over = False
        self.victory = False
        
        self.images = {}
        self.load_assets()
        
        self.sounds = {}
        self.load_sounds()
        
        self.setup_inputs()
        
        self.loop_proxy = create_proxy(self.loop)
        js.window.requestAnimationFrame(self.loop_proxy)
        
        js.setTimeout(create_proxy(self.hide_loader), 2000)
        self.spawn_enemy()

    def load_assets(self):
        for key, path in ASSETS.items():
            img = js.Image.new()
            img.src = path
            self.images[key] = img

    def load_sounds(self):
        for key, url in SFX.items():
            audio = js.Audio.new(url)
            self.sounds[key] = audio

    def play_sfx(self, key):
        if key in self.sounds:
            sfx = self.sounds[key]
            sfx.currentTime = 0
            sfx.play()

    def hide_loader(self):
        loader = js.document.getElementById("loading-screen")
        if loader: loader.classList.remove("active")

    def setup_inputs(self):
        keydown_proxy = create_proxy(lambda e: self.set_key(e.code, True))
        keyup_proxy = create_proxy(lambda e: self.set_key(e.code, False))
        js.window.addEventListener("keydown", keydown_proxy)
        js.window.addEventListener("keyup", keyup_proxy)

    def set_key(self, code, value):
        if (self.game_over or self.victory) and value:
            js.window.location.reload()
            return
        self.keys[code] = value
        if code == "Space" and value and not self.player.is_attacking:
            self.player.is_attacking = True
            self.player.attack_timer = 15
            self.play_sfx("slash")
            self.check_combat_melee()
        elif code == "KeyK" and value and self.player.mp >= 15:
            self.cast_magic()
        if code == "KeyE" or code == "KeyF" and value:
            self.interact()
        if value and not js.document.getElementById("dialogue-box").classList.contains("hidden"):
            js.document.getElementById("dialogue-box").classList.add("hidden")

    def cast_magic(self):
        self.player.mp -= 15
        self.play_sfx("fire")
        self.projectiles.append(Fireball(self.player.x + 32, self.player.y + 16, self.player.direction, self.player.base_dmg * 2.5))
        self.create_hit_particles(300 + 32, self.player.y + 32, "#e67e22")

    def create_hit_particles(self, x, y, color):
        for _ in range(12):
            self.particles.append(Particle(x, y, (random.random()-0.5)*12, (random.random()-0.5)*12, color, 25))

    def spawn_enemy(self):
        x = self.player.x + 900
        if self.player.score >= 500 and self.act == 1:
            self.enemies.append(Enemy(x, 200, "boss"))
            self.show_dialogue("Garland: Você nunca chegará ao Shinryu!")
        elif self.player.score >= 1500 and self.act == 2:
            self.enemies.append(Enemy(x, 200, "boss"))
            self.show_dialogue("Chimera da Sombra ruge nas cavernas!")
        elif self.player.score >= 3000 and self.act == 3:
            self.enemies.append(Enemy(x, 100, "shinryu"))
            self.show_dialogue("SHINRYU: EU SOU O FIM E O COMEÇO!")
        else:
            e_type = "goblin" if self.act < 3 else "beholder"
            self.enemies.append(Enemy(x, WORLD_FLOOR - 100, e_type))

    def show_dialogue(self, text):
        js.document.getElementById("dialogue-box").classList.remove("hidden")
        js.document.querySelector(".dialogue-text").innerText = text

    def check_combat_melee(self):
        for enemy in self.enemies:
            if abs(self.player.x - enemy.x) < 160 and abs(self.player.y - enemy.y) < 120:
                self.hit_enemy(enemy, self.player.get_total_dmg())

    def hit_enemy(self, enemy, dmg):
        enemy.hp -= dmg
        self.play_sfx("hit")
        sx = (enemy.x - self.player.x) + 300
        self.create_hit_particles(sx + 32, enemy.y + 32, "#e74c3c")
        if enemy.hp <= 0:
            self.death_enemy(enemy)

    def death_enemy(self, enemy):
        self.player.gain_exp(200 if enemy.type != "goblin" else 50)
        self.player.score += 200 if enemy.type == "boss" else (1000 if enemy.type == "shinryu" else 50)
        if random.random() < 0.4 or enemy.type != "goblin":
            self.chests.append(Chest(enemy.x, enemy.y))
        self.enemies.remove(enemy)
        if enemy.type == "boss" or enemy.type == "shinryu":
            if enemy.type == "shinryu":
                self.victory = True
                self.show_dialogue("O DRAGÃO PRIMORDIAL CAIU! A LUZ FOI RESTAURADA!")
            else:
                self.act += 1
                self.show_dialogue(f"Ato {self.act-1} Concluído! Avante!")
        else:
            self.spawn_enemy()

    def interact(self):
        for chest in self.chests:
            if abs(self.player.x - chest.x) < 100 and not chest.is_opened:
                self.open_chest(chest)
                break

    def open_chest(self, chest):
        chest.is_opened = True
        self.play_sfx("loot")
        from game_constants import LOOT_TABLE
        t = random.choice(list(LOOT_TABLE.keys()))
        item = random.choice(LOOT_TABLE[t])
        self.player.apply_loot(t, item)
        self.show_dialogue(f"Tesouro: {item['name']}!")
        sx = (chest.x - self.player.x) + 300
        self.create_hit_particles(sx + 24, chest.y + 24, "#f1c40f")

    def update(self):
        if self.game_over or self.victory: return
        self.player.vx = 0
        speed = self.player.get_total_speed()
        if self.keys.get("ArrowRight") or self.keys.get("KeyD"):
            self.player.vx, self.player.direction = speed, 1
        elif self.keys.get("ArrowLeft") or self.keys.get("KeyA"):
            self.player.vx, self.player.direction = -speed, -1
        if self.keys.get("ArrowUp") or self.keys.get("KeyW") and self.player.on_ground:
            self.player.vy = JUMP_FORCE
        self.player.update()

        for enemy in self.enemies[:]:
            enemy.update(self.player.x)
            if abs(self.player.x - enemy.x) < 50 and abs(self.player.y - enemy.y) < 60:
                self.player.take_damage(0.6 if enemy.type != "shinryu" else 2)

        for p in self.projectiles[:]:
            p.update()
            for enemy in self.enemies[:]:
                if abs(p.x - (enemy.x + 32)) < 50 and abs(p.y - (enemy.y + 32)) < 50:
                    self.hit_enemy(enemy, p.dmg)
                    if p in self.projectiles: self.projectiles.remove(p)
            if p.life <= 0 and p in self.projectiles: self.projectiles.remove(p)

        for c in self.chests: c.update_physics()
        for pt in list(self.particles):
            pt.update()
            if pt.life <= 0: self.particles.remove(pt)
        
        if self.player.hp <= 0:
            self.game_over = True
            self.show_dialogue("GAME OVER - Pressione para recomeçar")

        js.window.updateHUD(max(0, self.player.hp/self.player.max_hp*100), self.player.exp/self.player.next_exp*100, self.player.lvl)
        js.document.getElementById('mp-fill').style.width = f"{self.player.mp/self.player.max_mp*100}%"
        self.frame += 1

    def draw(self):
        self.ctx.clearRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT)
        bg = self.images.get(f"background_act{min(self.act,3)}")
        if bg and getattr(bg,'complete',False):
            off = -(self.player.x*0.2)%CANVAS_WIDTH
            self.ctx.drawImage(bg,off,0,CANVAS_WIDTH,CANVAS_HEIGHT)
            self.ctx.drawImage(bg,off+CANVAS_WIDTH,0,CANVAS_WIDTH,CANVAS_HEIGHT)
        
        sp = 300
        for c in self.chests:
            sx = (c.x - self.player.x) + sp
            if self.images.get("chest") and getattr(self.images["chest"],'complete',False):
                if c.is_opened: self.ctx.globalAlpha = 0.5
                self.ctx.drawImage(self.images["chest"], sx, c.y, 48, 48)
                self.ctx.globalAlpha = 1.0

        p_img = self.images.get("player")
        if p_img and getattr(p_img,'complete',False):
            self.ctx.save()
            if self.player.direction == -1:
                self.ctx.translate(sp+64, self.player.y)
                self.ctx.scale(-1,1)
                self.ctx.drawImage(p_img, 0, 0, 64, 64)
            else: self.ctx.drawImage(p_img, sp, self.player.y, 64, 64)
            self.ctx.restore()

        if self.player.is_attacking:
            self.ctx.fillStyle = "rgba(255,255,255,0.2)"
            self.ctx.beginPath()
            self.ctx.arc(sp+(80 if self.player.direction==1 else -20), self.player.y+32, 45, 0, 6.28)
            self.ctx.fill()

        for f in self.projectiles:
            sx = (f.x - self.player.x) + sp
            self.ctx.fillStyle = "#ff5500"
            self.ctx.beginPath()
            self.ctx.arc(sx, f.y, 15, 0, 6.28)
            self.ctx.fill()

        for e in self.enemies:
            sx = (e.x - self.player.x) + sp
            img_key = "boss_shinryu" if e.type == "shinryu" else ("boss_garland" if self.act==1 else "boss_chimera")
            img = self.images.get(img_key if e.type != "goblin" else "enemy_goblin")
            if img and getattr(img,'complete',False):
                dim = 120 if e.type == "shinryu" else 64
                self.ctx.drawImage(img, sx, e.y - (dim-64), dim, dim)

        for pt in self.particles:
            self.ctx.fillStyle = pt.color
            self.ctx.globalAlpha = pt.life/pt.max_life
            self.ctx.fillRect(pt.x, pt.y, 5, 5)
        self.ctx.globalAlpha = 1.0

    def loop(self, _):
        self.update(); self.draw()
        js.window.requestAnimationFrame(self.loop_proxy)

game = Game()
