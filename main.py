"""Last 5 Minutes 실행 파일.

실행:  ~/tftenv/bin/python main.py      (끌 때는 Ctrl + C)
"""
import time

import config as C
from bonnet import Bonnet
from game import Game

bonnet = Bonnet()
game = Game()
print("게임 실행 중 - TFT 화면을 보세요 (종료: Ctrl + C)")

last = time.time()
try:
    while True:
        # dt = 지난 프레임부터 흐른 시간(초). 모든 움직임에 dt 를 곱해서
        # 프레임 속도가 달라져도 게임 속도는 같게 만든다.
        now = time.time()
        dt = now - last
        last = now
        if dt > 0.08:
            dt = 0.08                   # 한 번에 너무 많이 움직여 벽을 통과하지 않도록 제한

        game.update(dt, bonnet.read_buttons())
        bonnet.show(game.draw())

        # 1초에 FPS 번만 돌도록 남는 시간은 쉰다
        spare = 1 / C.FPS - (time.time() - now)
        if spare > 0:
            time.sleep(spare)
except KeyboardInterrupt:
    bonnet.off()
