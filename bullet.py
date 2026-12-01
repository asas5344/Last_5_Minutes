"""총알. 한 방향으로 곧게 날아간다."""
import math


class Bullet:
    def __init__(self, x, y, angle, speed, damage, color):
        self.x = x
        self.y = y
        # 각도(angle) 방향으로 speed 만큼 → x, y 방향 속도로 나눈다
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = damage
        self.color = color

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt

    def draw(self, draw, camera):
        sx = self.x - camera.x          # 맵 좌표 → 화면 좌표
        sy = self.y - camera.y
        draw.ellipse((sx - 2, sy - 2, sx + 2, sy + 2), fill=self.color)
