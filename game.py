"""게임 전체 흐름.

스테이지는 세 개다.
  1스테이지  고립         1분 버티기. 시작하자마자 좀비 100마리가 한꺼번에 나온다
  2스테이지  군부대       2분 버티기. 플레이어는 방어선에 고정, 위/아래로 총구 각도 조절, A 로 수류탄.
                          좀비가 오른쪽에서 끊임없이 온다. 러너, 탱커가 섞여 나온다 (관통탄)
  3스테이지  보스 레이드   천천히 쫓아오는 보스(체력 350)를 잡으면 엔딩

상태(state)는 일곱 가지다.
  title    시작 화면       ← → 로 스테이지 고르기, A 또는 가운데 버튼으로 시작 → intro
  intro    스테이지 안내    잠시 뒤 → play
  play     게임 진행       B 버튼 → pause / 체력 0 → gameover / 시간 끝, 보스 처치 → clear
  pause    일시정지        B 버튼 → play
  clear    'Survive!', 'Boss Cut!'   잠시 뒤 → 다음 스테이지 intro (3스테이지였으면 ending)
  ending   엔딩 화면       아무 버튼 → title
  gameover 'Game Over'     아무 버튼 → title (죽은 스테이지가 골라져 있다)

main.py 가 매 프레임 update() 를 부르고, 이어서 draw() 가 만든 그림을 화면에 보낸다.
"""
import math
import random

from PIL import Image, ImageDraw

import config as C
import hud
from assets import load_image
from boss import Boss
from enemy import Zombie, Runner, Tank
from grid import Grid
from player import Player
from world import World, Camera, SPAWN_TILES, SPAWN_TILES_RIGHT, MAP_W, MAP_H, touching

STAGE_NAMES = ["ISOLATED", "THE BASE", "BOSS RAID"]
STAGE_GOALS = ["Survive for 1 minute", "Hold the line for 2 minutes", "Take down the boss"]
STAGE_TIPS = ["Joystick: move   A: dash (Lv 3)", "Up/Down: aim   A: grenade", "Joystick: move   A: dash"]
RANK_COLORS = {"S": C.YELLOW, "A": C.BLUE, "B": C.WHITE, "C": C.ORANGE, "D": C.RED}


def get_rank(hp):
    """보스를 잡은 순간 남은 체력 비율로 등급을 매긴다.
    보스 총알은 한 번에 12 라서 2대 맞을 때마다 한 등급씩 내려간다. (S 는 한 대도 안 맞았을 때만)"""
    ratio = hp / C.PLAYER_HP
    if ratio >= 0.9:
        return "S"          # 0대
    if ratio >= 0.7:
        return "A"          # 1 ~ 2대
    if ratio >= 0.5:
        return "B"          # 3 ~ 4대
    if ratio >= 0.25:
        return "C"          # 5 ~ 6대
    return "D"              # 7 ~ 8대


class Game:
    def __init__(self):
        # 스테이지별 맵을 미리 그려 둔다 (게임 중에 다시 그리지 않도록)
        self.worlds = [World(1), World(2), World(3)]
        self.camera = Camera()
        self.grid = Grid()
        self.title_image = load_image("title.png").convert("RGB")
        self.ending_image = load_image("ending.png").convert("RGB")
        self.black_image = Image.new("RGB", (C.SCREEN, C.SCREEN), C.BLACK)
        self.red_image = Image.new("RGB", (C.SCREEN, C.SCREEN), C.DARK_RED)
        self.old_held = set()       # 바로 전 프레임에 눌려 있던 버튼들
        self.selected = 1           # 시작 화면에서 고른 스테이지
        self.state = "title"
        self.state_time = 0         # 지금 상태가 된 뒤로 흐른 시간

    def change_state(self, state):
        self.state = state
        self.state_time = 0

    def start_stage(self, stage, player):
        """stage 번 스테이지를 준비한다.
        player 가 None 이면 시작 화면에서 바로 고른 것이므로 플레이어를 새로 만든다.
        아니면 앞 스테이지의 플레이어(레벨, 경험치)를 그대로 이어서 쓴다."""
        if player is None:
            player = Player()
            player.set_level(C.STAGE_START_LEVEL[stage - 1])
        self.stage = stage
        self.world = self.worlds[stage - 1]
        self.player = player
        p = player
        p.hp = C.PLAYER_HP          # 스테이지마다 체력은 가득 채운다
        p.invincible = 0
        p.dash_timer = 0
        p.dash_cooldown = 0
        p.grenade_cooldown = 0
        p.fire_timer = 0
        p.fixed = (stage == 2)      # 2스테이지: 제자리 고정
        p.pierce = (stage >= 2)     # 2스테이지부터 관통탄
        p.x = MAP_W / 2
        p.y = MAP_H / 2
        p.aim = 0                   # 총구는 오른쪽을 보고 시작
        if stage == 2:
            p.x = 3.5 * C.TILE      # 왼쪽 방어선 뒤, 세로로 가운데
        self.zombies = []
        self.bullets = []
        self.boss_bullets = []
        self.boss = None
        self.spawn_timer = 0
        self.time = 0               # 이번 스테이지가 진행된 시간 (일시정지 중에는 멈춘다)
        self.message = ""           # 화면 위쪽에 잠깐 띄우는 글자
        self.message_timer = 0
        self.clear_text = ""        # 스테이지를 끝냈을 때 띄우는 글자
        self.rank = ""              # 보스를 잡았을 때의 등급 (엔딩 화면에 보여준다)
        self.rank_hp = 0            # 그때 남은 체력
        self.explosion_x = 0        # 수류탄이 터진 자리
        self.explosion_y = 0
        self.explosion_timer = 0    # 0 보다 크면 폭발 그림을 그린다

        if stage == 1:
            for i in range(C.STAGE1_ZOMBIES):   # 시작하자마자 100마리
                self.spawn_zombie()
        elif stage == 3:
            self.boss = Boss(MAP_W / 2, MAP_H / 2)    # 맵 한가운데에서 나타난다
            self.zombies.append(self.boss)           # 좀비 리스트에 넣어 총알 충돌을 같이 처리
            p.y = MAP_H / 2 + 75                     # 플레이어는 보스 바로 아래에서 시작 (보스가 화면에 보이게)

        self.camera.follow(p)
        self.change_state("intro")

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
            if "left" in pressed and self.selected > 1:
                self.selected -= 1
            if "right" in pressed and self.selected < 3:
                self.selected += 1
            if "A" in pressed or "center" in pressed:
                self.start_stage(self.selected, None)

        elif self.state == "intro":
            if self.state_time > C.INTRO_TIME:
                self.change_state("play")

        elif self.state == "play":
            if "B" in pressed:
                self.change_state("pause")
            else:
                self.update_play(dt, held, pressed)

        elif self.state == "pause":
            if "B" in pressed:
                self.change_state("play")

        elif self.state == "clear":
            if self.state_time > C.CLEAR_TEXT_TIME:
                if self.stage < 3:
                    self.start_stage(self.stage + 1, self.player)   # 다음 스테이지로 (레벨 이어짐)
                else:
                    self.change_state("ending")

        elif self.state == "ending":
            # 실수로 바로 넘어가지 않도록 1초 뒤부터 버튼을 받는다
            if self.state_time > 1 and len(pressed) > 0:
                self.selected = 1
                self.change_state("title")

        elif self.state == "gameover":
            if self.state_time > 1 and len(pressed) > 0:
                self.selected = self.stage      # 시작 화면에서 죽은 스테이지가 골라져 있게
                self.change_state("title")

    def update_play(self, dt, held, pressed):
        p = self.player
        self.time += dt
        self.message_timer -= dt
        self.explosion_timer -= dt

        # 1. 플레이어 이동, A 버튼 (2스테이지는 수류탄, 나머지는 대쉬)
        if "A" in pressed:
            if self.stage == 2:
                self.throw_grenade()
            else:
                p.start_dash()
        p.update(dt, held, self.world)
        self.camera.follow(p)

        # 2. 2스테이지: 좀비가 오른쪽에서 끊임없이 몰려온다 (시간이 갈수록 더 자주)
        if self.stage == 2:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                self.spawn_timer = max(0.15, 0.6 - self.time / 200)
                self.spawn_zombie()

        # 3. 좀비(보스 포함) 이동, 그리고 충돌 검사용 격자 다시 만들기
        for z in self.zombies:
            z.update(dt, p, self.world)
        self.grid.build(self.zombies)

        # 4. 자동 공격
        angle = self.aim_angle()
        if angle is not None:
            self.bullets += p.shoot(angle)

        # 5. 총알 이동, 좀비와 충돌
        self.update_bullets(dt)

        # 6. 죽은 좀비 치우기, 경험치 주기
        self.remove_dead()

        # 7. 보스의 원거리 공격 (3스테이지)
        self.update_boss_bullets(dt)

        # 8. 좀비나 보스가 플레이어에 닿으면 피해
        for z in self.grid.nearby(p.x, p.y):
            if z.hp > 0 and touching(p.x, p.y, C.PLAYER_HALF, z.x, z.y, z.half):
                if self.stage == 2:
                    # 2스테이지는 플레이어가 피할 수 없으니, 닿은 좀비는 한 번 피해를 주고 사라진다
                    p.hp -= z.damage
                    z.hp = 0
                    z.exp = 0           # 직접 잡은 게 아니니 경험치는 없다
                else:
                    p.hurt(z.damage)
                    break
        if self.boss is not None and touching(p.x, p.y, C.PLAYER_HALF, self.boss.x, self.boss.y, self.boss.half):
            p.hurt(self.boss.damage)

        # 9. 스테이지가 끝났는지 확인
        if p.hp <= 0:
            self.change_state("gameover")
        elif self.stage == 3 and self.boss is None:
            self.clear_text = "Boss Cut!"
            self.rank = get_rank(p.hp)
            self.rank_hp = p.hp
            self.change_state("clear")
        elif self.stage < 3 and self.time >= C.STAGE_TIME[self.stage - 1]:
            self.clear_text = "Survive!"
            self.change_state("clear")

    def throw_grenade(self):
        """2스테이지 A 버튼: 총구 방향 앞쪽에서 수류탄이 터져 둘레의 좀비에게 큰 피해를 준다."""
        p = self.player
        if p.grenade_cooldown > 0:
            return                                       # 쿨타임 중
        p.grenade_cooldown = C.GRENADE_COOLDOWN
        x = p.x + math.cos(p.aim) * C.GRENADE_DISTANCE    # 터지는 자리
        y = p.y + math.sin(p.aim) * C.GRENADE_DISTANCE
        for z in self.zombies:
            if math.hypot(z.x - x, z.y - y) < C.GRENADE_RADIUS:
                z.hp -= C.GRENADE_DAMAGE                 # 죽은 좀비는 6번(remove_dead)에서 치운다
        self.explosion_x = x
        self.explosion_y = y
        self.explosion_timer = C.GRENADE_FLASH

    def aim_angle(self):
        """총을 쏠 방향(각도)을 정한다. 쏠 대상이 없으면 None."""
        p = self.player
        if self.stage == 2:
            return p.aim                                 # 위/아래로 돌린 총구 각도
        if self.stage == 3:
            target = self.boss                           # 보스만 노린다
        else:
            target = self.find_target()                  # 가장 가까운 좀비
        if target is None:
            return None
        return math.atan2(target.y - p.y, target.x - p.x)

    def spawn_points(self):
        """좀비 입구 중에서 화면 밖에 있는 곳들만 (x, y) 리스트로 돌려준다.
        화면 안에 있는 입구에서 나오면 눈앞에 갑자기 생기는 것처럼 보이기 때문이다.
        2스테이지는 오른쪽 입구만 쓴다."""
        p = self.player
        tiles = SPAWN_TILES
        if self.stage == 2:
            tiles = SPAWN_TILES_RIGHT
        points = []
        for col, row in tiles:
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
        if self.stage == 2:
            # 2스테이지: 러너 20%, 탱커 10%, 나머지는 보통 좀비
            r = random.random()
            if r < C.RUNNER_CHANCE:
                self.zombies.append(Runner(x, y))
                return
            if r < C.RUNNER_CHANCE + C.TANK_CHANCE:
                self.zombies.append(Tank(x, y))
                return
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
                if z.hp > 0 and z not in b.hit and touching(b.x, b.y, 2, z.x, z.y, z.half):
                    z.hp -= b.damage
                    if b.pierce:
                        b.hit.append(z)                  # 관통탄: 맞힌 좀비만 기억하고 계속 날아간다
                    else:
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

        if self.boss is not None and self.boss.hp <= 0:
            self.boss = None                             # 보스 처치 → 9번에서 'Boss Cut!'

    def update_boss_bullets(self, dt):
        p = self.player
        if self.boss is not None:
            self.boss_bullets += self.boss.attack(dt)
        alive = []
        for b in self.boss_bullets:
            b.update(dt)
            if abs(b.x - p.x) > C.SCREEN or abs(b.y - p.y) > C.SCREEN:
                continue                                 # 화면 밖으로 나간 총알은 지운다
            if touching(b.x, b.y, 2, p.x, p.y, C.PLAYER_HALF):
                p.hurt(b.damage)
                continue
            alive.append(b)
        self.boss_bullets = alive

    # ================================================================ 그리기
    def draw(self):
        """지금 상태에 맞는 240x240 그림을 만들어 돌려준다."""
        if self.state == "title":
            frame = self.title_image.copy()
            draw = ImageDraw.Draw(frame)
            hud.draw_text_center(draw, 14, "MAYDAY", hud.FONT_BIG, C.RED)
            hud.draw_text_center(draw, 44, "Z", hud.FONT_HUGE, C.WHITE)
            hud.draw_text_center(draw, 160, "<  STAGE %d  >" % self.selected, hud.FONT_MID, C.YELLOW)
            hud.draw_text_center(draw, 184, STAGE_NAMES[self.selected - 1], hud.FONT_SMALL, C.WHITE)
            hud.draw_text_center(draw, 210, "PRESS A TO START", hud.FONT_SMALL, C.YELLOW)
            return frame

        if self.state == "intro":
            if self.stage == 3:
                frame = self.red_image.copy()             # 보스 스테이지는 붉은 화면 + 경고
                draw = ImageDraw.Draw(frame)
                hud.draw_text_center(draw, 30, "WARNING!", hud.FONT_BIG, C.RED)
            else:
                frame = self.black_image.copy()
                draw = ImageDraw.Draw(frame)
            hud.draw_text_center(draw, 85, "STAGE %d" % self.stage, hud.FONT_BIG, C.WHITE)
            hud.draw_text_center(draw, 125, STAGE_NAMES[self.stage - 1], hud.FONT_MID, C.YELLOW)
            hud.draw_text_center(draw, 155, STAGE_GOALS[self.stage - 1], hud.FONT_SMALL, C.WHITE)
            hud.draw_text_center(draw, 195, STAGE_TIPS[self.stage - 1], hud.FONT_SMALL, C.YELLOW)
            return frame

        if self.state == "ending":
            frame = self.ending_image.copy()
            draw = ImageDraw.Draw(frame)
            hud.draw_text_center(draw, 95, "RESCUED", hud.FONT_BIG, C.YELLOW)
            hud.draw_text_center(draw, 132, "RANK " + self.rank, hud.FONT_BIG, RANK_COLORS[self.rank])
            hud.draw_text_center(draw, 170, "HP %d / %d" % (self.rank_hp, C.PLAYER_HP), hud.FONT_SMALL, C.WHITE)
            if self.state_time > 1:          # 버튼을 받기 시작하면 글자를 보여준다
                hud.draw_text_center(draw, 205, "PRESS ANY BUTTON", hud.FONT_MID, C.WHITE)
            return frame

        # 나머지 상태(play, pause, clear, gameover)는 게임 화면 위에 글자를 얹는다
        frame = self.draw_play()

        if self.state == "pause":
            draw = ImageDraw.Draw(frame)
            hud.draw_text_center(draw, 95, "PAUSED", hud.FONT_BIG, C.WHITE)
            hud.draw_text_center(draw, 135, "Press B to resume", hud.FONT_SMALL, C.WHITE)

        elif self.state == "clear":
            draw = ImageDraw.Draw(frame)
            hud.draw_text_center(draw, 95, self.clear_text, hud.FONT_BIG, C.YELLOW)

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
        p = self.player
        # 미리 그려 둔 맵에서 카메라가 보는 부분만 잘라낸다
        frame = self.world.image.crop((cam.x, cam.y, cam.x + C.SCREEN, cam.y + C.SCREEN))
        draw = ImageDraw.Draw(frame)

        for z in self.zombies:
            # 화면 근처에 있는 좀비만 그린다
            if abs(z.x - cam.x - 120) < 160 and abs(z.y - cam.y - 120) < 160:
                z.draw(frame, cam)
        for b in self.bullets:
            b.draw(draw, cam)
        for b in self.boss_bullets:
            b.draw(draw, cam)

        # 2스테이지: 총구 방향을 짧은 선으로, 수류탄이 떨어질 자리를 작은 동그라미로 보여준다
        if self.stage == 2:
            sx = p.x - cam.x
            sy = p.y - cam.y
            draw.line((sx, sy, sx + math.cos(p.aim) * 28, sy + math.sin(p.aim) * 28), fill=C.ORANGE, width=2)
            if p.grenade_cooldown <= 0:
                gx = sx + math.cos(p.aim) * C.GRENADE_DISTANCE
                gy = sy + math.sin(p.aim) * C.GRENADE_DISTANCE
                draw.ellipse((gx - 5, gy - 5, gx + 5, gy + 5), outline=C.ORANGE, width=2)

        # 수류탄 폭발
        if self.explosion_timer > 0:
            ex = self.explosion_x - cam.x
            ey = self.explosion_y - cam.y
            r = C.GRENADE_RADIUS
            draw.ellipse((ex - r, ey - r, ex + r, ey + r), fill=C.YELLOW, outline=C.ORANGE, width=3)
        p.draw(frame, cam)

        # 'LEVEL UP!' 글자
        if self.message_timer > 0:
            hud.draw_text_center(draw, 55, self.message, hud.FONT_MID, C.YELLOW)

        time_left = None                                 # 3스테이지는 시간 제한이 없다
        if self.stage < 3:
            time_left = C.STAGE_TIME[self.stage - 1] - self.time
        hud.draw_hud(draw, p, time_left, self.boss)
        return frame
