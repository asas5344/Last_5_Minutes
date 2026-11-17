"""게임 전체 흐름.

상태(state)는 다섯 가지다.
  title    시작 화면      → 아무 버튼 → play
  play     게임 진행      → B 버튼 → pause / 5분 → survive
  pause    일시정지       → B 버튼 → play
  survive  'Survive!'     → 잠시 뒤 → ending
  ending   엔딩 화면      → 아무 버튼 → title

main.py 가 매 프레임 update() 를 부르고, 이어서 draw() 가 만든 그림을 화면에 보낸다.
"""
from PIL import ImageDraw

import config as C
import hud
from assets import load_image
from player import Player
from world import World, Camera


class Game:
    def __init__(self):
        self.world = World()
        self.camera = Camera()
        self.title_image = load_image("title.png").convert("RGB")
        self.ending_image = load_image("ending.png").convert("RGB")
        self.old_held = set()       # 바로 전 프레임에 눌려 있던 버튼들
        self.state = "title"
        self.state_time = 0         # 지금 상태가 된 뒤로 흐른 시간

    def change_state(self, state):
        self.state = state
        self.state_time = 0

    def new_game(self):
        """게임을 처음부터 시작한다."""
        self.player = Player()
        self.time = 0               # 게임이 진행된 시간 (일시정지 중에는 멈춘다)
        self.camera.follow(self.player)
        self.change_state("play")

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
                self.update_play(dt, held)

        elif self.state == "pause":
            if "B" in pressed:
                self.change_state("play")

        elif self.state == "survive":
            if self.state_time > C.SURVIVE_TEXT_TIME:
                self.change_state("ending")

        elif self.state == "ending":
            # 실수로 바로 넘어가지 않도록 1초 뒤부터 버튼을 받는다
            if self.state_time > 1 and len(pressed) > 0:
                self.change_state("title")

    def update_play(self, dt, held):
        self.time += dt

        # 플레이어 이동, 카메라가 따라가기
        self.player.update(dt, held, self.world)
        self.camera.follow(self.player)

        # 5분이 지났는지 확인
        if self.time >= C.SURVIVE_TIME:
            self.change_state("survive")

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

        # 나머지 상태(play, pause, survive)는 게임 화면 위에 글자를 얹는다
        frame = self.draw_play()

        if self.state == "pause":
            draw = ImageDraw.Draw(frame)
            hud.draw_text_center(draw, 95, "PAUSED", hud.FONT_BIG, C.WHITE)
            hud.draw_text_center(draw, 135, "Press B to resume", hud.FONT_SMALL, C.WHITE)

        elif self.state == "survive":
            draw = ImageDraw.Draw(frame)
            hud.draw_text_center(draw, 95, "Survive!", hud.FONT_BIG, C.YELLOW)

        return frame

    def draw_play(self):
        cam = self.camera
        # 미리 그려 둔 맵에서 카메라가 보는 부분만 잘라낸다
        frame = self.world.image.crop((cam.x, cam.y, cam.x + C.SCREEN, cam.y + C.SCREEN))
        draw = ImageDraw.Draw(frame)
        self.player.draw(frame, cam)
        hud.draw_hud(draw, self.player, C.SURVIVE_TIME - self.time)
        return frame
