"""좀비. 플레이어를 향해 곧장 걸어온다. 상자는 타고 넘어오는데, 넘는 동안은 느려진다.

2스테이지에는 특수 좀비 두 종류가 섞여 나온다.
  러너 (Runner) : 빨간색. 빠르지만 한 방에 죽는다
  탱커 (Tank)   : 크고 어두운색. 느리지만 단단하다
"""
import math

import config as C
from assets import load_image

def make_8_directions(image):
    """오른쪽을 보는 그림 하나를 45도씩 돌려서 8방향 그림 리스트를 만든다.
    0 = 오른쪽, 1 = 오른쪽 아래, 2 = 아래, 3 = 왼쪽 아래, 4 = 왼쪽, 5 = 왼쪽 위, 6 = 위, 7 = 오른쪽 위
    (게임 중에 좀비 200마리 그림을 매번 돌리면 느리기 때문에 처음에 한 번만 만든다)"""
    images = []
    for i in range(8):
        images.append(image.rotate(-45 * i))     # rotate 는 반시계 방향이라 - 를 붙인다
    return images


ZOMBIE_IMAGES = make_8_directions(load_image("zombie.png"))
RUNNER_IMAGES = make_8_directions(load_image("zombie_runner.png"))
TANK_IMAGES = make_8_directions(load_image("zombie_tank.png"))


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


class Runner(Zombie):
    """빠르지만 약한 좀비 (2스테이지)."""
    def __init__(self, x, y):
        Zombie.__init__(self, x, y, C.RUNNER_HP)
        self.speed = C.RUNNER_SPEED
        self.damage = C.RUNNER_DAMAGE
        self.images = RUNNER_IMAGES
        self.image = self.images[0]


class Tank(Zombie):
    """느리지만 단단한 좀비 (2스테이지). 잡으면 경험치를 많이 준다."""
    def __init__(self, x, y):
        Zombie.__init__(self, x, y, C.TANK_HP)
        self.half = C.TANK_HALF
        self.speed = C.TANK_SPEED
        self.damage = C.TANK_DAMAGE
        self.exp = C.TANK_EXP
        self.images = TANK_IMAGES
        self.image = self.images[0]
