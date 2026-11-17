"""플레이어. 조이스틱으로 움직이고, 벽은 통과하지 못한다."""
import config as C
from assets import load_image
from world import MAP_W, MAP_H


class Player:
    def __init__(self):
        self.x = MAP_W / 2              # 맵 한가운데에서 시작
        self.y = MAP_H / 2
        self.hp = C.PLAYER_HP
        # 애니메이션 그림들. 걸을 때 이 리스트의 그림을 차례대로 보여준다
        self.front_images = [load_image("player_walk1.png"), load_image("player_walk2.png"),
                             load_image("player_walk3.png"), load_image("player_walk4.png")]
        self.back_images = [load_image("player_back1.png"), load_image("player_back2.png")]
        self.images = self.front_images     # 지금 쓰는 그림 리스트 (앞모습 / 뒷모습)
        self.walk_time = 0                  # 걷기 시작한 뒤로 흐른 시간
        self.image = self.front_images[0]   # 지금 화면에 그릴 그림

    def update(self, dt, held, world):
        # 조이스틱 방향
        dx = 0
        dy = 0
        if "left" in held:
            dx -= 1
        if "right" in held:
            dx += 1
        if "up" in held:
            dy -= 1
        if "down" in held:
            dy += 1
        if dx != 0 and dy != 0:
            dx *= 0.707                 # 대각선으로 갈 때 더 빨라지지 않도록 (1 / 루트2)
            dy *= 0.707

        # 애니메이션: 위로 가면 뒷모습, 아래나 옆으로 가면 앞모습
        if dy < 0:
            self.images = self.back_images
        elif dy > 0 or dx != 0:
            self.images = self.front_images
        if dx != 0 or dy != 0:
            self.walk_time += dt
        else:
            self.walk_time = 0              # 멈추면 첫 번째 그림(서 있는 모습)
        number = int(self.walk_time / C.ANIM_TIME) % len(self.images)   # 몇 번째 그림인지
        self.image = self.images[number]

        # 가로, 세로를 따로 움직인다 → 벽에 비스듬히 부딪혀도 벽을 따라 미끄러진다
        new_x = self.x + dx * C.PLAYER_SPEED * dt
        if not world.blocked(new_x, self.y, C.PLAYER_HALF):
            self.x = new_x
        new_y = self.y + dy * C.PLAYER_SPEED * dt
        if not world.blocked(self.x, new_y, C.PLAYER_HALF):
            self.y = new_y

    def draw(self, frame, camera):
        sx = int(self.x - camera.x - self.image.width / 2)      # 맵 좌표 → 화면 좌표
        sy = int(self.y - camera.y - self.image.height / 2)
        frame.paste(self.image, (sx, sy), self.image)
