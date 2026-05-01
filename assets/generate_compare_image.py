from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

W, H = 1200, 1500
BG = (255, 255, 255)
LEFT_BG = (227, 242, 253)
LEFT_BORDER = (25, 118, 210)
RIGHT_BG = (255, 243, 224)
RIGHT_BORDER = (255, 107, 53)
TEXT_DARK = (38, 39, 48)
TEXT_GRAY = (102, 102, 102)
ARROW_GRAY = (153, 153, 153)

FONT_PATH = "/System/Library/Fonts/PingFang.ttc"


def font(size, bold=False):
    candidates = [
        (FONT_PATH, 6 if bold else 3),
        ("/System/Library/Fonts/STHeiti Medium.ttc", 0),
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", 1 if bold else 0),
    ]
    for path, idx in candidates:
        try:
            return ImageFont.truetype(path, size, index=idx)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


def draw_text_centered(draw, text, x, y, fnt, color):
    bbox = draw.textbbox((0, 0), text, font=fnt)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.text((x - w / 2, y - h / 2), text, font=fnt, fill=color)


def draw_arrow(draw, x1, y, x2, color, width=3):
    draw.line([(x1, y), (x2, y)], fill=color, width=width)
    arrow_size = 12
    draw.polygon([
        (x2, y),
        (x2 - arrow_size, y - arrow_size // 2),
        (x2 - arrow_size, y + arrow_size // 2),
    ], fill=color)


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = font(54, bold=True)
    f_subtitle = font(28, bold=False)
    f_section = font(40, bold=True)
    f_caption = font(22, bold=False)
    f_item = font(28, bold=False)
    f_footer_main = font(32, bold=True)
    f_footer_sub = font(22, bold=False)

    draw_text_centered(draw, "Google 演算法 vs LLM 演算法",
                       W // 2, 80, f_title, TEXT_DARK)
    draw_text_centered(draw, "為什麼 SEO 第一,AI 卻不推薦你?",
                       W // 2, 145, f_subtitle, TEXT_GRAY)

    box_y_top = 220
    box_y_bottom = 1300
    box_height = box_y_bottom - box_y_top
    left_x = 60
    right_x = 620
    box_w = 520

    draw.rounded_rectangle(
        [(left_x, box_y_top), (left_x + box_w, box_y_bottom)],
        radius=20, fill=LEFT_BG, outline=LEFT_BORDER, width=4,
    )
    draw.rounded_rectangle(
        [(right_x, box_y_top), (right_x + box_w, box_y_bottom)],
        radius=20, fill=RIGHT_BG, outline=RIGHT_BORDER, width=4,
    )

    draw_text_centered(draw, "Google SEO",
                       left_x + box_w // 2, box_y_top + 60,
                       f_section, LEFT_BORDER)
    draw_text_centered(draw, "(傳統搜尋演算法)",
                       left_x + box_w // 2, box_y_top + 115,
                       f_caption, TEXT_GRAY)

    draw_text_centered(draw, "LLM GEO",
                       right_x + box_w // 2, box_y_top + 60,
                       f_section, RIGHT_BORDER)
    draw_text_centered(draw, "(AI 引用演算法)",
                       right_x + box_w // 2, box_y_top + 115,
                       f_caption, TEXT_GRAY)

    items = [
        ("反向連結數量", "權威來源驗證"),
        ("關鍵字密度", "答案密度 + 結構化"),
        ("點擊率 (CTR)", "引用率 (Citation Rate)"),
        ("Domain Authority", "Wikipedia / Reddit 提及"),
        ("Sitemap.xml", "llms.txt + Schema.org"),
        ("排名 (Ranking)", "引用 (Citation)"),
        ("關鍵字優化", "Topic Cluster 寫透"),
    ]

    items_start_y = box_y_top + 200
    items_end_y = box_y_bottom - 60
    item_spacing = (items_end_y - items_start_y) / len(items)

    for i, (left_text, right_text) in enumerate(items):
        y = int(items_start_y + i * item_spacing + item_spacing / 2)
        draw_text_centered(draw, left_text,
                           left_x + box_w // 2, y, f_item, TEXT_DARK)
        draw_text_centered(draw, right_text,
                           right_x + box_w // 2, y, f_item, TEXT_DARK)
        arrow_start = left_x + box_w + 5
        arrow_end = right_x - 5
        draw_arrow(draw, arrow_start, y, arrow_end, ARROW_GRAY, width=3)

    footer_y = 1370
    draw_text_centered(draw, "GEO Checker",
                       W // 2, footer_y, f_footer_main, RIGHT_BORDER)
    draw_text_centered(draw, "你的網站,AI 看得到嗎? 30 秒檢測 + 改善建議",
                       W // 2, footer_y + 50, f_footer_sub, TEXT_GRAY)

    out_path = Path(__file__).parent / "google_vs_llm.png"
    img.save(out_path, format="PNG", optimize=True)
    print(f"saved: {out_path}")
    print(f"size: {W}x{H}")


if __name__ == "__main__":
    main()
