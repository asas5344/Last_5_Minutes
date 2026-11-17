"""라즈베리파이에 꽂은 TFT Bonnet (240x240 화면 + 조이스틱 + A/B 버튼) 을 다루는 코드.

실행:  ~/tftenv/bin/python main.py
"""
import board
import digitalio
from adafruit_rgb_display import st7789
from PIL import Image


def make_button(pin):
    """버튼 하나를 입력으로 설정한다. 안 누르면 True, 누르면 False 가 읽힌다 (풀업)."""
    button = digitalio.DigitalInOut(pin)
    button.direction = digitalio.Direction.INPUT
    button.pull = digitalio.Pull.UP
    return button


class Bonnet:
    def __init__(self):
        # 화면 (SPI 통신)
        cs = digitalio.DigitalInOut(board.CE0)
        dc = digitalio.DigitalInOut(board.D25)
        self.backlight = digitalio.DigitalInOut(board.D26)
        self.backlight.switch_to_output()
        self.backlight.value = True
        self.display = st7789.ST7789(board.SPI(), cs=cs, dc=dc, rst=None,
                                     baudrate=24000000, width=240, height=240,
                                     y_offset=80, rotation=0)

        # 버튼. 보드를 돌려서 쓰기 때문에 조이스틱 방향을 반대로 연결했다.
        # 방향이 반대로 움직이면 여기서 두 핀 번호를 서로 바꾸면 된다.
        self.buttons = {
            "up": make_button(board.D22),
            "down": make_button(board.D17),
            "left": make_button(board.D23),
            "right": make_button(board.D27),
            "center": make_button(board.D4),
            "A": make_button(board.D5),
            "B": make_button(board.D6),
        }

    def show(self, image):
        """240x240 이미지를 화면에 보낸다."""
        self.display.image(image)

    def read_buttons(self):
        """지금 눌려 있는 버튼 이름들을 집합(set)으로 돌려준다."""
        held = set()
        for name in self.buttons:
            if self.buttons[name].value == False:
                held.add(name)
        return held

    def off(self):
        """게임을 끌 때 화면을 검게 지우고 불을 끈다."""
        self.display.image(Image.new("RGB", (240, 240)))
        self.backlight.value = False
