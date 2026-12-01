"""맵과 카메라.

맵은 글자로 그린다.  '.' = 바닥,  '#' = 맵 테두리 벽,  'B' = 상자
한 글자가 24x24 픽셀 한 칸이다. (30칸 x 30칸 = 720 x 720 픽셀, 화면보다 넓다)
플레이어는 벽과 상자를 지나갈 수 없다. 좀비는 상자를 느리게 타고 넘어온다.
"""
from PIL import Image

import config as C
from assets import load_image

MAP = [
    "##############################",
    "#............................#",
    "#..............B.............#",
    "#............................#",
    "#...BBBBBB..........BBBBBB...#",
    "#...B....................B...#",
    "#...B....................B...#",
    "#...B....................B...#",
    "#...B....................B...#",
    "#............BBBB............#",
    "#............................#",
    "#......BB.........BB.........#",
    "#............................#",
    "#............................#",
    "#........B..........B........#",
    "#.BB.....B..........B.....BB.#",
    "#............................#",
    "#............................#",
    "#.........BB.........BB......#",
    "#............................#",
    "#............BBBB............#",
    "#...B....................B...#",
    "#...B....................B...#",
    "#...B....................B...#",
    "#...B....................B...#",
    "#...BBBBBB..........BBBBBB...#",
    "#............................#",
    "#..............B.............#",
    "#............................#",
    "##############################",
]
# 좀비가 나오는 입구 12곳. (가로 칸 번호, 세로 칸 번호)
# 맵 네 모서리와 네 변의 가운데 8곳 + 가운데 쪽 4곳 (가장자리만 있으면 처음에 좀비가 오래 안 온다)
SPAWN_TILES = [(1, 1), (14, 1), (28, 1), (1, 14), (28, 14), (1, 28), (14, 28), (28, 28),
               (8, 8), (21, 8), (8, 21), (21, 21)]

ROWS = len(MAP)             # 세로 칸 수
COLS = len(MAP[0])          # 가로 칸 수
MAP_W = COLS * C.TILE       # 맵 전체 가로 크기 (px)
MAP_H = ROWS * C.TILE


class World:
    def __init__(self):
        # 맵 전체를 큰 이미지 한 장으로 미리 그려 둔다.
        # 게임 중에는 이 이미지에서 화면에 보이는 부분만 잘라 쓰면 되므로 빠르다.
        floor = load_image("tile.png")
        wall = load_image("wall.png")
        crate = load_image("crate.png")
        self.image = Image.new("RGB", (MAP_W, MAP_H))
        for row in range(ROWS):
            for col in range(COLS):
                x = col * C.TILE
                y = row * C.TILE
                self.image.paste(floor, (x, y))
                if MAP[row][col] == "#":
                    self.image.paste(wall, (x, y))
                elif MAP[row][col] == "B":
                    self.image.paste(crate, (x, y))

    def is_wall(self, x, y):
        """맵의 (x, y) 위치가 벽이나 상자인지 알려준다. 맵 밖도 벽으로 본다."""
        col = int(x // C.TILE)
        row = int(y // C.TILE)
        if col < 0 or col >= COLS or row < 0 or row >= ROWS:
            return True
        return MAP[row][col] != "."

    def blocked(self, x, y, half):
        """중심이 (x, y) 이고 절반 크기가 half 인 사각형이 벽에 걸리는지 확인한다.
        사각형의 네 모서리 중 하나라도 벽이면 걸린 것이다."""
        return (self.is_wall(x - half, y - half) or self.is_wall(x + half, y - half) or
                self.is_wall(x - half, y + half) or self.is_wall(x + half, y + half))


class Camera:
    """화면이 맵의 어느 부분을 보여줄지 정한다. (x, y) 는 화면 왼쪽 위의 맵 좌표."""

    def __init__(self):
        self.x = 0
        self.y = 0

    def follow(self, target):
        # 대상(플레이어)이 화면 가운데에 오도록
        self.x = int(target.x - C.SCREEN / 2)
        self.y = int(target.y - C.SCREEN / 2)
        # 맵 밖이 보이지 않도록 범위를 제한
        self.x = max(0, min(self.x, MAP_W - C.SCREEN))
        self.y = max(0, min(self.y, MAP_H - C.SCREEN))


def touching(ax, ay, a_half, bx, by, b_half):
    """두 사각형(중심 좌표와 절반 크기)이 겹치는지 확인한다."""
    return abs(ax - bx) < a_half + b_half and abs(ay - by) < a_half + b_half
