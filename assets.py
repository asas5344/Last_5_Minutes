"""이미지와 글꼴을 불러오는 함수."""
import os

from PIL import Image, ImageFont

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"   # 라즈베리파이 기본 글꼴


def load_image(name):
    """assets 폴더의 이미지를 불러온다. RGBA 는 투명한 부분까지 포함한 형식이다."""
    return Image.open(os.path.join(ASSET_DIR, name)).convert("RGBA")


def load_font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except OSError:
        return ImageFont.load_default()       # 글꼴 파일이 없으면 기본 글꼴 사용
