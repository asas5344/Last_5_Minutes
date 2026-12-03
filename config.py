"""게임 설정값 모음. 여기 숫자를 바꾸면 난이도와 게임 느낌이 바뀐다."""

# ---------- 화면 ----------
SCREEN = 240            # 화면 가로, 세로 크기 (px)
FPS = 30
TILE = 24               # 맵 한 칸 크기 (px)

# ---------- 스테이지 ----------
STAGE_TIME = [60, 120, 0]       # 스테이지별로 버텨야 하는 시간 (초). 3스테이지는 보스를 잡을 때까지
STAGE_START_LEVEL = [1, 4, 8]   # 시작 화면에서 그 스테이지를 바로 골랐을 때의 레벨
STAGE1_ZOMBIES = 100            # 1스테이지 시작과 동시에 한 번에 나오는 좀비 수
INTRO_TIME = 2.5                # 'STAGE 1' 안내 화면을 보여주는 시간
CLEAR_TEXT_TIME = 2.5           # 'Survive!', 'Boss Cut!' 글자를 보여주는 시간
MESSAGE_TIME = 1.5              # 'LEVEL UP!' 글자를 보여주는 시간

# ---------- 플레이어 ----------
PLAYER_HALF = 8         # 충돌 크기의 절반 (16 x 16 사각형)
PLAYER_SPEED = 90       # 1초에 움직이는 거리 (px)
PLAYER_HP = 100
ANIM_TIME = 0.15        # 걷는 그림을 바꾸는 간격 (초)
INVINCIBLE_TIME = 0.7   # 맞은 뒤 잠깐 무적인 시간

# ---------- 총알 ----------
FIRE_DELAY = 0.45       # 총알 발사 간격 (공격속도는 레벨이 올라도 그대로)
FIRE_RANGE = 125        # 이 거리 안에 있는 적만 조준 (화면 절반쯤: 보이는 적만 쏜다)
BULLET_SPEED = 230
BULLET_SPREAD = 0.16    # 총알이 여러 발일 때 벌어지는 각도 (라디안)
MAX_BULLETS = 9         # 한 번에 나가는 총알 최대 개수 (2레벨마다 1발씩 늘어난다)

# ---------- 대쉬 스킬 ----------
DASH_LEVEL = 3          # 이 레벨이 되면 대쉬를 쓸 수 있다
DASH_SPEED = 430
DASH_TIME = 0.15        # 대쉬가 이어지는 시간 (430 x 0.15 = 약 64px 이동)
DASH_COOLDOWN = 3.0     # 다시 쓸 수 있을 때까지 걸리는 시간

# ---------- 2스테이지 조준 ----------
AIM_SPEED = 1.5         # 조이스틱 위/아래를 누르는 동안 총구가 돌아가는 속도 (라디안/초)
AIM_LIMIT = 1.2         # 총구가 돌아갈 수 있는 한계 (약 70도). 오른쪽 위 ~ 오른쪽 아래

# ---------- 좀비 ----------
MAX_ZOMBIES = 200
ZOMBIE_HALF = 6
ZOMBIE_SPEED = 38
ZOMBIE_HP = 2
ZOMBIE_DAMAGE = 8
CLIMB_SLOW = 0.3        # 상자를 타고 넘는 동안의 속도 (평소의 30%)
GRID_CELL = 32          # 충돌 검사용 격자 한 칸 크기 (px)

# ---------- 특수 좀비 (2스테이지) ----------
RUNNER_CHANCE = 0.2     # 2스테이지에서 나오는 좀비 중 러너 비율 (20%)
RUNNER_SPEED = 80       # 보통 좀비(38)의 두 배쯤
RUNNER_HP = 1
RUNNER_DAMAGE = 6
TANK_CHANCE = 0.1       # 탱커 비율 (10%)
TANK_SPEED = 22
TANK_HP = 12
TANK_HALF = 10          # 그림이 1.5배라 충돌 크기도 크다
TANK_DAMAGE = 15
TANK_EXP = 5

# ---------- 수류탄 (2스테이지, A 버튼) ----------
GRENADE_COOLDOWN = 4.0  # 다시 던질 수 있을 때까지 걸리는 시간
GRENADE_DISTANCE = 100  # 총구 방향으로 이만큼 앞에서 터진다
GRENADE_RADIUS = 45     # 폭발 범위
GRENADE_DAMAGE = 6      # 보통 좀비, 러너는 한 방. 탱커는 두 방
GRENADE_FLASH = 0.25    # 폭발 그림을 보여주는 시간

# ---------- 보스 (3스테이지) ----------
BOSS_HP = 350
BOSS_SPEED = 30         # 플레이어(90)와 좀비(38)보다 느리게 쫓아온다
BOSS_HALF = 30          # 거대한 보스 (그림 68 x 68)
BOSS_DAMAGE = 15        # 몸에 닿았을 때
BOSS_ATTACK_DELAY = 0.9 # 사방으로 총알을 쏘는 간격
BOSS_BULLET_COUNT = 12  # 한 번에 쏘는 총알 수
BOSS_BULLET_SPEED = 95
BOSS_BULLET_DAMAGE = 12
BOSS_SPIN = 0.13        # 쏠 때마다 탄막을 조금씩 돌린다 (라디안). 빈틈이 움직여서 피하는 재미가 생긴다

# ---------- 색 (빨강, 초록, 파랑) ----------
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (40, 40, 40)
RED = (220, 40, 40)
DARK_RED = (90, 0, 0)
YELLOW = (255, 220, 60)
ORANGE = (255, 120, 0)
BLUE = (70, 160, 255)
PINK = (255, 60, 200)
PURPLE = (190, 60, 220)
