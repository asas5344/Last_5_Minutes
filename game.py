"""게임 전체 흐름.

상태(state)는 여섯 가지다.
  title    시작 화면      → 아무 버튼 → play
  play     게임 진행      → B 버튼 → pause / 체력 0 → gameover / 5분 → survive
  pause    일시정지       → B 버튼 → play
  survive  'Survive!'     → 잠시 뒤 → ending
  ending   엔딩 화면      → 아무 버튼 → title
  gameover 'Game Over'    → 아무 버튼 → title

main.py 가 매 프레임 update() 를 부르고, 이어서 draw() 가 만든 그림을 화면에 보낸다.
"""
import math
import random

from PIL import Image, ImageDraw

import config as C
import hud
from assets import load_image
from enemy import Zombie
from grid import Grid
from player import Player
from world import World, Camera, SPAWN_TILES, touching


class Game:
    def __init__(self):
        self.world = World()
        self.camera = Camera()
        self.grid = Grid()
        self.title_image = load_image("title.png").convert("RGB")
        self.ending_image = load_image("ending.png").convert("RGB")
        self.red_image = Image.new("RGB", (C.SCREEN, C.SCREEN), C.DARK_RED)
        self.old_held = set()       # 바로 전 프레임에 눌려 있던 버튼들
        self.state = "title"
        self.state_time = 0         # 지금 상태가 된 뒤로 흐른 시간

    def change_state(self, state):
        self.state = state
        self.state_time = 0

    def new_game(self):
        """게임을 처음부터 시작한다."""
        self.player = Player()
        self.zombies = []
        self.bullets = []
        self.spawn_timer = 0
        self.time = 0               # 게임이 진행된 시간 (일시정지 중에는 멈춘다)
        self.message = ""           # 화면 위쪽에 잠깐 띄우는 글자
        self.message_timer = 0
        self.camera.follow(self.player)
        self.change_state("play")

    def show_message(self, text):
        self.message = text
        self.message_timer = C.MESSAGE_TIME

    # ================================================================ 업데이트
    def update(self, dt, held):
        # 이번 프레임에 '새로' 눌린 버튼만 골라낸다 (지금 눌린 것 - 전에 눌려 있던 것).
        # 버튼을 계속 누르고 있어도 한 번만 동작하게 하기 위해서다.
        pressed = held - self.old_held
        self.old_held = held
        self.state_time += dt

        if self.state == "title":
            if len(pressed) > 0:
                self.new_game()

        elif self.state == "play":
            if "B" in pressed:
                self.change_state("pause")
            else:
                self.update_play(dt, held, pressed)

        elif self.state == "pause":
            if "B" in pressed:
                self.change_state("play")

        elif self.state == "survive":
            if self.state_time > C.SURVIVE_TEXT_TIME:
                self.change_state("ending")

        elif self.state == "ending" or self.state == "gameover":
            # 실수로 바로 넘어가지 않도록 1초 뒤부터 버튼을 받는다
            if self.state_time > 1 and len(pressed) > 0:
                self.change_state("title")

    def update_play(self, dt, held, pressed):
        p = self.player
        self.time += dt
        self.message_timer -= dt

        # 1. 플레이어 이동, 대쉬
        if "A" in pressed:
            p.start_dash()
        p.update(dt, held, self.world)
        self.camera.follow(p)

        # 2. 좀비 만들기: 시간이 갈수록 더 자주, 더 많이
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_timer = max(0.15, 1.2 - self.time / 300)
            for i in range(1 + int(self.time / 60)):
                self.spawn_zombie()

        # 3. 좀비 이동, 그리고 충돌 검사용 격자 다시 만들기
        for z in self.zombies:
            z.update(dt, p, self.world)
        self.grid.build(self.zombies)

        # 4. 가장 가까운 적에게 자동 공격
        target = self.find_target()
        if target is not None:
            self.bullets += p.shoot(target)

        # 5. 총알 이동, 좀비와 충돌
        self.update_bullets(dt)

        # 6. 죽은 좀비 치우기, 경험치 주기
        self.remove_dead()

        # 7. 좀비가 플레이어에 닿으면 피해
        for z in self.grid.nearby(p.x, p.y):
            if z.hp > 0 and touching(p.x, p.y, C.PLAYER_HALF, z.x, z.y, z.half):
                p.hurt(z.damage)
                break

        # 8. 게임이 끝났는지 확인
        if p.hp <= 0:
            self.change_state("gameover")
        elif self.time >= C.SURVIVE_TIME:
            self.change_state("survive")

    def spawn_points(self):
        """좀비 입구 중에서 화면 밖에 있는 곳들만 (x, y) 리스트로 돌려준다.
        화면 안에 있는 입구에서 나오면 눈앞에 갑자기 생기는 것처럼 보이기 때문이다."""
        p = self.player
        points = []
        for col, row in SPAWN_TILES:
            x = col * C.TILE + C.TILE / 2                # 그 칸의 가운데
            y = row * C.TILE + C.TILE / 2
            if abs(x - p.x) > 135 or abs(y - p.y) > 135:
                points.append((x, y))
        return points

    def spawn_zombie(self):
        if len(self.zombies) >= C.MAX_ZOMBIES:
            return
        x, y = random.choice(self.spawn_points())
        # 같은 입구에서 나온 좀비가 한 점에 겹치지 않도록 조금씩 흩어 놓는다
        x += random.randint(-10, 10)
        y += random.randint(-10, 10)
        self.zombies.append(Zombie(x, y, C.ZOMBIE_HP))

    def find_target(self):
        """사거리 안에서 가장 가까운 적을 찾는다. 없으면 None."""
        p = self.player
        target = None
        best = C.FIRE_RANGE
        for z in self.zombies:
            dist = math.hypot(z.x - p.x, z.y - p.y)
            if dist < best:
                best = dist
                target = z
        return target

    def update_bullets(self, dt):
        p = self.player
        alive = []                                       # 살아남은 총알만 여기에 모은다
        for b in self.bullets:
            b.update(dt)
            if abs(b.x - p.x) > C.SCREEN or abs(b.y - p.y) > C.SCREEN:
                continue                                 # 화면 밖으로 나간 총알은 바로 지운다
            hit = False
            for z in self.grid.nearby(b.x, b.y):         # 주변 칸의 좀비하고만 비교
                if z.hp > 0 and touching(b.x, b.y, 2, z.x, z.y, z.half):
                    z.hp -= b.damage
                    hit = True
                    break
            if not hit:
                alive.append(b)
        self.bullets = alive

    def remove_dead(self):
        p = self.player
        alive = []
        exp = 0
        for z in self.zombies:
            if z.hp > 0:
                alive.append(z)
            else:
                exp += z.exp
        self.zombies = alive

        if exp > 0:
            if p.add_exp(exp):
                self.show_message("LEVEL UP!")

    # ================================================================ 그리기
    def draw(self):
        """지금 상태에 맞는 240x240 그림을 만들어 돌려준다."""
        if self.state == "title":
            frame = self.title_image.copy()
            draw = ImageDraw.Draw(frame)
            hud.draw_text_center(draw, 30, "LAST", hud.FONT_BIG, C.RED)
            hud.draw_text_center(draw, 66, "5 MINUTES", hud.FONT_BIG, C.WHITE)
            hud.draw_text_center(draw, 200, "PRESS ANY BUTTON", hud.FONT_MID, C.YELLOW)
            return frame

        if self.state == "ending":
            frame = self.ending_image.copy()
            draw = ImageDraw.Draw(frame)
            hud.draw_text_center(draw, 105, "SURVIVED", hud.FONT_BIG, C.YELLOW)
            if self.state_time > 1:          # 버튼을 받기 시작하면 글자를 보여준다
                hud.draw_text_center(draw, 205, "PRESS ANY BUTTON", hud.FONT_MID, C.WHITE)
            return frame

        # 나머지 상태(play, pause, survive, gameover)는 게임 화면 위에 글자를 얹는다
        frame = self.draw_play()

        if self.state == "pause":
            draw = ImageDraw.Draw(frame)
            hud.draw_text_center(draw, 95, "PAUSED", hud.FONT_BIG, C.WHITE)
            hud.draw_text_center(draw, 135, "Press B to resume", hud.FONT_SMALL, C.WHITE)

        elif self.state == "survive":
            draw = ImageDraw.Draw(frame)
            hud.draw_text_center(draw, 95, "Survive!", hud.FONT_BIG, C.YELLOW)

        elif self.state == "gameover":
            frame = Image.blend(frame, self.red_image, 0.7)        # 화면을 붉게
            self.player.draw(frame, self.camera)                    # 쓰러진 플레이어는 또렷하게 다시 그린다
            draw = ImageDraw.Draw(frame)
            hud.draw_text_center(draw, 55, "Game Over", hud.FONT_BIG, C.RED)     # 쓰러진 플레이어가 보이도록 위쪽에
            if self.state_time > 1:          # 버튼을 받기 시작하면 글자를 보여준다
                hud.draw_text_center(draw, 200, "PRESS ANY BUTTON", hud.FONT_MID, C.WHITE)

        return frame

    def draw_play(self):
        cam = self.camera
        # 미리 그려 둔 맵에서 카메라가 보는 부분만 잘라낸다
        frame = self.world.image.crop((cam.x, cam.y, cam.x + C.SCREEN, cam.y + C.SCREEN))
        draw = ImageDraw.Draw(frame)

        for z in self.zombies:
            # 화면 근처에 있는 좀비만 그린다
            if abs(z.x - cam.x - 120) < 140 and abs(z.y - cam.y - 120) < 140:
                z.draw(frame, cam)
        for b in self.bullets:
            b.draw(draw, cam)
        self.player.draw(frame, cam)

        # 'LEVEL UP!' 글자
        if self.message_timer > 0:
            hud.draw_text_center(draw, 55, self.message, hud.FONT_MID, C.YELLOW)

        hud.draw_hud(draw, self.player, C.SURVIVE_TIME - self.time)
        return frame
