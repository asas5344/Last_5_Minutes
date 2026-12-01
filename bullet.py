"""총알. 플레이어 총알과 보스 총알이 같이 쓴다."""
import math

import config as C


class Bullet:
    def __init__(self, x, y, angle, speed, damage, color, pierce=False):
        self.x = x
        self.y = y
        # 각도(angle) 방향으로 speed 만큼 → x, y 방향 속도로 나눈다
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = damage
        self.color = color
        self.pierce = pierce        # True 면 관통탄: 맞혀도 사라지지 않고 계속 날아간다
        self.hit = []               # 관통탄이 이미 맞힌 좀비들 (같은 좀비를 두 번 맞히지 않도록)

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt

    def draw(self, draw, camera):
        sx = self.x - camera.x          # 맵 좌표 → 화면 좌표
        sy = self.y - camera.y
        # 검은 테두리를 둘러서 밝은 바닥 위에서도 잘 보이게 한다
        draw.ellipse((sx - 3, sy - 3, sx + 3, sy + 3), fill=self.color, outline=C.BLACK)
