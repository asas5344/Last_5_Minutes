"""게임 설정값 모음. 여기 숫자를 바꾸면 난이도와 게임 느낌이 바뀐다."""

# ---------- 화면 ----------
SCREEN = 240            # 화면 가로, 세로 크기 (px)
FPS = 30
TILE = 24               # 맵 한 칸 크기 (px)

# ---------- 시간 (초) ----------
SURVIVE_TIME = 300      # 5분 버티면 생존 (테스트할 때는 30 정도로 줄이면 편하다)
SURVIVE_TEXT_TIME = 2.5 # 'Survive!' 글자를 보여주는 시간
MESSAGE_TIME = 1.5      # 'LEVEL UP!' 같은 글자를 보여주는 시간

# ---------- 플레이어 ----------
PLAYER_HALF = 8         # 충돌 크기의 절반 (16 x 16 사각형)
PLAYER_SPEED = 90       # 1초에 움직이는 거리 (px)
PLAYER_HP = 100
ANIM_TIME = 0.15        # 걷는 그림을 바꾸는 간격 (초)
INVINCIBLE_TIME = 0.7   # 맞은 뒤 잠깐 무적인 시간

# ---------- 총알 ----------
FIRE_DELAY = 0.45       # 총알 발사 간격 (Lv 1)
FIRE_DELAY_STEP = 0.03  # 레벨이 하나 오를 때마다 줄어드는 발사 간격
MIN_FIRE_DELAY = 0.15   # 발사 간격은 이보다 짧아지지 않는다 (Lv 11 부터)
FIRE_RANGE = 125        # 이 거리 안에 있는 적만 조준 (화면 절반쯤: 보이는 적만 쏜다)
BULLET_SPEED = 230
BULLET_SPREAD = 0.16    # 총알이 여러 발일 때 벌어지는 각도 (라디안)
MAX_BULLETS = 9         # 한 번에 나가는 총알 최대 개수

# ---------- 대쉬 스킬 ----------
DASH_LEVEL = 3          # 이 레벨이 되면 대쉬를 쓸 수 있다
DASH_SPEED = 430
DASH_TIME = 0.15        # 대쉬가 이어지는 시간 (430 x 0.15 = 약 64px 이동)
DASH_COOLDOWN = 3.0     # 다시 쓸 수 있을 때까지 걸리는 시간

# ---------- 좀비 ----------
MAX_ZOMBIES = 200
ZOMBIE_HALF = 6
ZOMBIE_SPEED = 38
ZOMBIE_HP = 2
ZOMBIE_DAMAGE = 8
CLIMB_SLOW = 0.3        # 상자를 타고 넘는 동안의 속도 (평소의 30%)
GRID_CELL = 32          # 충돌 검사용 격자 한 칸 크기 (px)

# ---------- 색 (빨강, 초록, 파랑) ----------
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (40, 40, 40)
RED = (220, 40, 40)
DARK_RED = (90, 0, 0)
YELLOW = (255, 220, 60)
ORANGE = (255, 120, 0)
BLUE = (70, 160, 255)
