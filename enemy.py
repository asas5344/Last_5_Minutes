"""좀비. 플레이어를 향해 곧장 걸어온다. 상자는 타고 넘어오는데, 넘는 동안은 느려진다."""
import math

import config as C
from assets import load_image

# 좀비 그림은 오른쪽을 보고 있다. 45도씩 돌린 8방향 그림을 미리 만들어 둔다.
# (게임 중에 좀비 200마리 그림을 매번 돌리면 느리기 때문이다)
# 0 = 오른쪽, 1 = 오른쪽 아래, 2 = 아래, 3 = 왼쪽 아래, 4 = 왼쪽, 5 = 왼쪽 위, 6 = 위, 7 = 오른쪽 위
ZOMBIE_IMAGE = load_image("zombie.png")
ZOMBIE_IMAGES = []
for i in range(8):
    ZOMBIE_IMAGES.append(ZOMBIE_IMAGE.rotate(-45 * i))     # rotate 는 반시계 방향이라 - 를 붙인다


class Zombie:
    def __init__(self, x, y, hp):
        self.x = x
        self.y = y
        self.hp = hp
        self.half = C.ZOMBIE_HALF
        self.speed = C.ZOMBIE_SPEED
        self.damage = C.ZOMBIE_DAMAGE
        self.exp = 1                    # 잡으면 주는 경험치
        self.images = ZOMBIE_IMAGES     # 8방향 그림
        self.image = self.images[0]

    def update(self, dt, player, world):
        # 플레이어까지의 방향과 거리
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        if dist < 1:
            return

        # 플레이어 쪽을 보는 그림 고르기: 방향 각도를 45도씩 8칸으로 나눈다
        angle = math.atan2(dy, dx)                          # 라디안, -pi ~ pi
        number = round(angle / (math.pi / 4)) % 8
        self.image = self.images[number]

        step = self.speed * dt
        if world.is_wall(self.x, self.y):
            step = step * C.CLIMB_SLOW  # 상자 위에 있으면 타고 넘느라 느려진다

        # dx / dist, dy / dist 는 길이가 1인 방향이다. 그 방향으로 step 만큼 움직인다
        self.x += dx / dist * step
        self.y += dy / dist * step

    def draw(self, frame, camera):
        sx = int(self.x - camera.x - self.image.width / 2)      # 맵 좌표 → 화면 좌표
        sy = int(self.y - camera.y - self.image.height / 2)
        frame.paste(self.image, (sx, sy), self.image)
