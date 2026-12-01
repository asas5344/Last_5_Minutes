"""보스 (3스테이지). 맵 한가운데에서 나타나 플레이어를 천천히 쫓아오면서 사방으로 총알을 계속 쏜다.

쏠 때마다 탄막을 조금씩 돌려서(BOSS_SPIN) 빈틈이 움직인다.
플레이어는 그 빈틈을 따라 피하면서 보스를 맞혀야 한다.
"""
import math

import config as C
from assets import load_image
from bullet import Bullet
from enemy import Zombie

BOSS_IMAGE = load_image("boss.png")


class Boss(Zombie):                       # 쫓아오는 이동, 체력, 그리기는 Zombie 것을 그대로 쓴다
    def __init__(self, x, y):
        Zombie.__init__(self, x, y, C.BOSS_HP)
        self.half = C.BOSS_HALF
        self.speed = C.BOSS_SPEED
        self.damage = C.BOSS_DAMAGE
        self.images = [BOSS_IMAGE] * 8    # 보스는 어느 쪽을 봐도 같은 그림
        self.image = BOSS_IMAGE
        self.attack_timer = C.BOSS_ATTACK_DELAY
        self.spin = 0                     # 탄막을 돌린 각도

    def attack(self, dt):
        """공격할 시간이 되면 총알 리스트를 돌려준다. 아니면 빈 리스트."""
        self.attack_timer -= dt
        if self.attack_timer > 0:
            return []
        self.attack_timer = C.BOSS_ATTACK_DELAY
        self.spin += C.BOSS_SPIN

        # 360도를 총알 수만큼 나눠서 사방으로 쏜다
        bullets = []
        for i in range(C.BOSS_BULLET_COUNT):
            angle = self.spin + 2 * math.pi * i / C.BOSS_BULLET_COUNT
            bullets.append(Bullet(self.x, self.y, angle, C.BOSS_BULLET_SPEED,
                                  C.BOSS_BULLET_DAMAGE, C.PINK))
        return bullets
