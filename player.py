"""플레이어. 조이스틱 이동, 자동 공격, 피해, 경험치와 레벨업, 대쉬 스킬.

2스테이지에서는 제자리에 고정되고(self.fixed), 조이스틱 위/아래로 총구 각도만 바꾼다.
"""
import config as C
from assets import load_image
from bullet import Bullet
from world import MAP_W, MAP_H


class Player:
    def __init__(self):
        self.x = MAP_W / 2              # 맵 한가운데에서 시작
        self.y = MAP_H / 2
        self.hp = C.PLAYER_HP
        self.level = 1
        self.exp = 0
        self.exp_need = 10              # 다음 레벨까지 필요한 경험치
        self.dir_x = 1                  # 마지막으로 움직인 방향 (대쉬할 때 쓴다)
        self.dir_y = 0
        self.fixed = False              # True 면 움직이지 않는다 (2스테이지)
        self.aim = 0                    # 2스테이지 총구 각도 (라디안). 0 = 오른쪽, - = 위쪽, + = 아래쪽
        self.pierce = False             # True 면 총알이 좀비를 뚫고 지나간다 (2스테이지부터)
        self.fire_timer = 0             # 0 이하가 되면 총을 쏠 수 있다
        self.invincible = 0             # 0 보다 크면 무적
        self.dash_timer = 0             # 0 보다 크면 대쉬 중
        self.dash_cooldown = 0          # 0 이하가 되면 대쉬를 쓸 수 있다
        self.grenade_cooldown = 0       # 0 이하가 되면 수류탄을 던질 수 있다 (2스테이지)
        # 애니메이션 그림들. 걸을 때 이 리스트의 그림을 차례대로 보여준다
        self.front_images = [load_image("player_walk1.png"), load_image("player_walk2.png"),
                             load_image("player_walk3.png"), load_image("player_walk4.png")]
        self.back_images = [load_image("player_back1.png"), load_image("player_back2.png")]
        self.images = self.front_images     # 지금 쓰는 그림 리스트 (앞모습 / 뒷모습)
        self.walk_time = 0                  # 걷기 시작한 뒤로 흐른 시간
        self.image = self.front_images[0]   # 지금 화면에 그릴 그림
        self.dead_image = load_image("player_dead.png")

    def set_level(self, level):
        """시작 화면에서 2, 3스테이지를 바로 골랐을 때 레벨을 맞춘다."""
        self.level = level
        self.exp = 0
        self.exp_need = 5 + level * 5

    def update(self, dt, held, world):
        # 시간이 흐른 만큼 타이머 줄이기
        self.fire_timer -= dt
        self.invincible -= dt
        self.dash_timer -= dt
        self.dash_cooldown -= dt
        self.grenade_cooldown -= dt

        if self.fixed:
            # 2스테이지: 움직이지 않고 위/아래로 총구 각도만 천천히 돌린다
            if "up" in held:
                self.aim -= C.AIM_SPEED * dt
            if "down" in held:
                self.aim += C.AIM_SPEED * dt
            self.aim = max(-C.AIM_LIMIT, min(self.aim, C.AIM_LIMIT))   # 한계를 넘지 않게
            self.image = self.front_images[0]
            return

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
        if dx != 0 or dy != 0:
            self.dir_x = dx
            self.dir_y = dy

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

        speed = C.PLAYER_SPEED
        if self.dash_timer > 0:         # 대쉬 중에는 마지막 방향으로 빠르게 이동
            dx = self.dir_x
            dy = self.dir_y
            speed = C.DASH_SPEED

        # 가로, 세로를 따로 움직인다 → 벽에 비스듬히 부딪혀도 벽을 따라 미끄러진다
        new_x = self.x + dx * speed * dt
        if not world.blocked(new_x, self.y, C.PLAYER_HALF):
            self.x = new_x
        new_y = self.y + dy * speed * dt
        if not world.blocked(self.x, new_y, C.PLAYER_HALF):
            self.y = new_y

    def start_dash(self):
        """A 버튼을 눌렀을 때. 레벨이 되고 쿨타임이 끝났을 때만 대쉬한다."""
        if self.level >= C.DASH_LEVEL and self.dash_cooldown <= 0 and not self.fixed:
            self.dash_timer = C.DASH_TIME
            self.dash_cooldown = C.DASH_COOLDOWN

    def shoot(self, angle):
        """angle 방향으로 총알을 쏜다. 새로 만든 총알 리스트를 돌려준다."""
        if self.fire_timer > 0:
            return []
        self.fire_timer = C.FIRE_DELAY
        count = min(1 + (self.level - 1) // 2, C.MAX_BULLETS)     # 2레벨마다 1발씩: Lv1 1발, Lv3 2발, Lv5 3발 ...
        bullets = []
        for i in range(count):
            # 가운데를 기준으로 부채꼴 모양으로 조금씩 벌린다
            a = angle + (i - (count - 1) / 2) * C.BULLET_SPREAD
            bullets.append(Bullet(self.x, self.y, a, C.BULLET_SPEED, 1, C.ORANGE, self.pierce))
        return bullets

    def hurt(self, damage):
        if self.invincible > 0 or self.dash_timer > 0:
            return                      # 무적이거나 대쉬 중이면 안 맞는다
        self.hp -= damage
        self.invincible = C.INVINCIBLE_TIME

    def add_exp(self, amount):
        """경험치를 얻는다. 레벨이 올랐으면 True 를 돌려준다."""
        self.exp += amount
        leveled_up = False
        while self.exp >= self.exp_need:        # 경험치를 한 번에 많이 얻으면 여러 번 오를 수 있다
            self.exp -= self.exp_need
            self.level += 1
            self.exp_need = 5 + self.level * 5
            leveled_up = True
        return leveled_up

    def draw(self, frame, camera):
        image = self.image
        if self.hp <= 0:
            image = self.dead_image         # 쓰러진 모습 (Game Over)
        sx = int(self.x - camera.x - image.width / 2)           # 맵 좌표 → 화면 좌표
        sy = int(self.y - camera.y - image.height / 2)
        frame.paste(image, (sx, sy), image)
