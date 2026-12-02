"""Build the cursor collection's bilingual animated preview."""
from PIL import Image, ImageDraw, ImageFont

PREVIEW_FILENAME = "投喂猫.gif"
LIGHT = "#f6e8cf"
DARK = "#35263b"
WHITE = "#fff0cf"
MINT = "#81ded3"
PINK = "#f38c9f"
ENGLISH_LABELS = {
    "arrow": "Normal Select",
    "link": "Link Select",
    "wait": "Busy",
    "progress": "Working in Background",
    "help": "Help Select",
    "blocked": "Unavailable",
    "text": "Text Select",
    "precision": "Precision Select",
    "pen": "Handwriting",
    "move": "Move",
    "resize-ns": "Vertical Resize",
    "resize-ew": "Horizontal Resize",
    "resize-nwse": "Diagonal Resize 1",
    "resize-nesw": "Diagonal Resize 2",
    "alternate": "Alternate Select",
    "location": "Location Select",
    "person": "Person Select",
    "grab": "Grab / Drag",
}


def font(candidates, size):
    for path, index in candidates:
        try:
            return ImageFont.truetype(path, size, index=index)
        except OSError:
            continue
    raise OSError(f"No preview font found. Tried {candidates}")


def caption(image, xy, value, typeface, color, anchor="mm"):
    # Limit text antialiasing shades so the GIF can also retain every sprite color.
    left, top, right, bottom = typeface.getbbox(value, anchor=anchor)
    mask = Image.new("L", (right - left, bottom - top))
    ImageDraw.Draw(mask).text((-left, -top), value, font=typeface, anchor=anchor, fill=255)
    mask = mask.point([round(value / 51) * 51 for value in range(256)])
    image.paste(color, (xy[0] + left, xy[1] + top, xy[0] + right, xy[1] + bottom), mask)


def layout(states, sprite_size):
    cjk_fonts = (
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", 2),
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 2),
        ("C:/Windows/Fonts/msyhbd.ttc", 0),
    )
    latin_fonts = (("/System/Library/Fonts/Avenir Next.ttc", 5), ("DejaVuSans.ttf", 0))
    main_font = font(cjk_fonts, 22)
    card_font = font(cjk_fonts, 16)
    detail_font = font(latin_fonts, 12)
    tag_font = font(latin_fonts, 13)
    mark_font = font(latin_fonts, 16)

    image = Image.new("RGB", (1160, 666), "#faf6ef")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((14, 14, 1145, 651), radius=29, fill="#241929", outline="#826674", width=2)
    draw.line((16, 58, 1143, 58), fill=MINT)
    draw.rounded_rectangle((30, 28, 46, 44), radius=4, fill=MINT)
    draw.polygon([(34, 34), (34, 31), (37, 34), (40, 34), (43, 31), (43, 40), (34, 40)], fill="#291b30")
    title = "投喂猫 · 全套 18 枚像素动态光标"
    caption(image, (54, 36), title, main_font, WHITE, "lm")

    info = "32 / 48 / 64 / 96 px  ·  Win / macOS / Linux"
    pill_left = 72 + round(main_font.getlength(title))
    pill_right = pill_left + round(tag_font.getlength(info)) + 20
    draw.rounded_rectangle((pill_left, 24, pill_right, 48), radius=12,
                           fill="#24413f", outline="#5aaba3")
    caption(image, ((pill_left + pill_right) // 2, 36), info, tag_font, MINT)
    draw.rounded_rectangle((1007, 23, 1128, 49), radius=13, fill="#40283d", outline=PINK)
    caption(image, (1068, 36), "@guochen622", mark_font, WHITE)

    for index, (name, label, _, _) in enumerate(states):
        row, col = divmod(index, 6)
        x, y = 30 + 185 * col, 72 + 191 * row
        draw.rounded_rectangle((x, y, x + 173, y + 179), radius=10,
                               fill="#302238", outline="#5f4a61", width=1)
        stage = sprite_size + 8
        left = x + (174 - stage) // 2
        top = y + 12
        split = Image.new("RGB", (stage, stage), DARK)
        ImageDraw.Draw(split).rectangle((0, 0, stage // 2 - 1, stage - 1), fill=LIGHT)
        mask = Image.new("1", split.size)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, stage - 1, stage - 1), radius=9, fill=1)
        image.paste(split, (left, top), mask)
        draw.rounded_rectangle((left, top, left + stage - 1, top + stage - 1),
                               radius=9, outline="#6b5667")
        caption(image, (x + 87, y + 148), f"{index + 1:02d} · {label}", card_font, WHITE)
        caption(image, (x + 87, y + 166), ENGLISH_LABELS[name], detail_font, "#cdbac9")
    return image


def save_gif(path, frames, states, sprite_size, frame_count):
    chrome = layout(states, sprite_size)
    previews = []
    for tick in range(36):
        image = chrome.copy()
        for index, (name, _, _, delay) in enumerate(states):
            row, col = divmod(index, 6)
            frame = frames[name][(tick * 50 // delay) % frame_count]
            x = 30 + 185 * col + (174 - sprite_size) // 2
            y = 72 + 191 * row + 16
            image.paste(frame, (x, y), frame)
        previews.append(image)
    # Keep the design and sprite colors exact through GIF encoding.
    colors = set()
    for preview in previews:
        entries = preview.getcolors()
        if entries is None:
            raise ValueError("A GIF frame exceeds 256 colors")
        colors.update(color for _, color in entries)
    if len(colors) > 256:
        raise ValueError(f"GIF uses {len(colors)} colors")
    ordered_colors = sorted(colors)
    indexes = {color: index for index, color in enumerate(ordered_colors)}
    palette = [channel for color in ordered_colors for channel in color]
    indexed = []
    for preview in previews:
        pixels = bytes(indexes[color] for color in preview.getdata())
        frame = Image.frombytes("P", preview.size, pixels)
        frame.putpalette(palette)
        indexed.append(frame)
    indexed[0].save(path, save_all=True, append_images=indexed[1:], duration=50, loop=0, optimize=False)
