"""화면에 겹쳐 그리는 글자와 막대 (체력, 경험치, 시간 등)."""
import config as C
from assets import load_font

FONT_SMALL = load_font(11)
FONT_MID = load_font(16)
FONT_BIG = load_font(30)
FONT_HUGE = load_font(56)


def draw_text(draw, x, y, text, font, color):
    """검은 테두리가 있는 글자. 맵 위에서도 잘 보인다."""
    draw.text((x, y), text, font=font, fill=color, stroke_width=2, stroke_fill=C.BLACK)


def draw_text_center(draw, y, text, font, color):
    """화면 가로 가운데에 글자를 쓴다."""
    width = draw.textlength(text, font=font)
    draw_text(draw, (C.SCREEN - width) / 2, y, text, font, color)


def draw_bar(draw, x, y, w, h, ratio, color):
    """ratio(0~1) 만큼 채워진 막대를 그린다."""
    ratio = max(0, min(ratio, 1))
    draw.rectangle((x, y, x + w, y + h), fill=C.GRAY, outline=C.WHITE)
    if ratio > 0:
        draw.rectangle((x + 1, y + 1, x + 1 + (w - 2) * ratio, y + h - 1), fill=color)


def draw_hud(draw, player, time_left, boss):
    # 체력 (왼쪽 위), 경험치 (맨 아래)
    draw_bar(draw, 4, 4, 90, 8, player.hp / C.PLAYER_HP, C.RED)
    draw_bar(draw, 0, C.SCREEN - 6, C.SCREEN - 1, 5, player.exp / player.exp_need, C.BLUE)
    draw_text(draw, 4, 16, "Lv %d" % player.level, FONT_SMALL, C.WHITE)

    # 남은 시간 (오른쪽 위). 3스테이지는 시간 대신 보스 체력
    if time_left is not None:
        seconds = int(time_left + 0.99)
        draw_text(draw, 196, 3, "%d:%02d" % (seconds // 60, seconds % 60), FONT_MID, C.WHITE)
    if boss is not None:
        draw_bar(draw, 110, 4, 125, 8, boss.hp / C.BOSS_HP, C.PURPLE)
        draw_text(draw, 110, 14, "BOSS", FONT_SMALL, C.PURPLE)

    # 왼쪽 아래: 2스테이지는 수류탄, 나머지는 대쉬 (배운 뒤에만)
    if player.fixed:
        if player.grenade_cooldown > 0:
            draw_text(draw, 4, 216, "BOMB %.1f" % player.grenade_cooldown, FONT_SMALL, C.WHITE)
        else:
            draw_text(draw, 4, 216, "BOMB OK", FONT_SMALL, C.ORANGE)
    elif player.level >= C.DASH_LEVEL:
        if player.dash_cooldown > 0:
            draw_text(draw, 4, 216, "DASH %.1f" % player.dash_cooldown, FONT_SMALL, C.WHITE)
        else:
            draw_text(draw, 4, 216, "DASH OK", FONT_SMALL, C.BLUE)
