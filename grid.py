"""충돌 검사를 빠르게 하기 위한 격자.

좀비가 200마리일 때 총알마다 모든 좀비와 비교하면 너무 느리다.
그래서 맵을 32px 칸으로 나누고 좀비를 칸별로 정리해 둔 다음,
총알이 있는 칸과 그 주변 칸(총 9칸)에 있는 좀비하고만 비교한다.
"""
import config as C


class Grid:
    def __init__(self):
        self.cells = {}        # (칸 x, 칸 y) → 그 칸에 있는 좀비 리스트

    def build(self, zombies):
        """좀비들이 움직인 뒤 매 프레임 다시 정리한다."""
        self.cells = {}
        for z in zombies:
            key = (int(z.x // C.GRID_CELL), int(z.y // C.GRID_CELL))
            if key not in self.cells:
                self.cells[key] = []
            self.cells[key].append(z)

    def nearby(self, x, y):
        """(x, y) 가 있는 칸과 주변 8칸에 있는 좀비들을 돌려준다."""
        result = []
        cx = int(x // C.GRID_CELL)
        cy = int(y // C.GRID_CELL)
        for gy in range(cy - 1, cy + 2):
            for gx in range(cx - 1, cx + 2):
                if (gx, gy) in self.cells:
                    result += self.cells[(gx, gy)]
        return result
