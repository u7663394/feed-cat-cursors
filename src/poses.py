"""Artwork and four motion keyframes for each Feed Cat cursor state."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from PIL import Image


@dataclass(frozen=True)
class Pose:
    label: str
    bounds: tuple
    motion: tuple


# Each keyframe is (x shift, y shift, width change, height change, rotation).
# The order matches the sprite atlases, from left to right and then top to bottom.
POSES = {
    "arrow": Pose("仰头大叫", (10, 7, 21, 24),
                  ((0,0,0,0,0),(0,0,0,1,-3),(0,2,0,-2,2),(0,1,0,0,3))),
    "link": Pose("眨眼挥爪", (8, 8, 23, 23),
                 ((0,0,0,0,-4),(0,-2,0,0,6),(-1,0,1,0,-7),(0,-1,0,0,4))),
    "wait": Pose("蜷尾打盹", (8, 14, 23, 17),
                 ((0,0,0,0,0),(0,-1,0,1,0),(1,-2,0,2,0),(0,1,0,-1,0))),
    "progress": Pose("甩尾冲刺", (5, 14, 24, 16),
                     ((0,1,0,0,-2),(2,0,0,0,5),(1,-2,1,0,-7),(-1,0,1,0,3))),
    "help": Pose("歪头犯迷糊", (9, 8, 22, 23),
                 ((0,0,0,0,0),(0,0,0,0,9),(0,1,0,0,-10),(1,-1,0,0,-4))),
    "blocked": Pose("炸毛哈气", (10, 12, 21, 19),
                    ((0,0,0,0,0),(-1,-2,2,1,-5),(0,-1,0,1,4),(0,1,0,-1,1))),
    "text": Pose("低头读书", (12, 8, 19, 23),
                 ((0,0,0,0,0),(0,1,0,-1,2),(0,2,0,-2,5),(0,1,0,-1,-2))),
    "precision": Pose("拿放大镜观察", (9, 12, 22, 19),
                      ((0,0,0,0,0),(-1,-1,1,1,3),(-2,-2,2,2,-3),(0,-1,0,1,4))),
    "pen": Pose("吐舌写字", (9, 7, 22, 24),
                ((0,0,0,0,0),(-1,0,0,0,-7),(0,1,0,-1,2),(1,0,0,0,6))),
    "move": Pose("四爪腾空", (7, 12, 23, 19),
                 ((0,2,0,-2,-3),(1,0,0,0,4),(2,-3,0,0,8),(0,-1,1,0,-6))),
    "resize-ns": Pose("踮脚向上伸", (14, 6, 16, 25),
                      ((0,3,0,-3,0),(0,1,0,-1,1),(0,-1,0,1,-3),(0,2,0,-2,1))),
    "resize-ew": Pose("趴地伸懒腰", (6, 15, 24, 16),
                      ((2,0,-2,0,0),(1,0,-1,0,0),(0,-1,1,1,2),(-1,1,2,-1,-2))),
    "resize-nwse": Pose("沿左斜线翻滚", (9, 7, 22, 24),
                        ((0,0,0,0,-5),(-1,-1,0,0,4),(0,1,0,-1,10),(1,0,0,0,5))),
    "resize-nesw": Pose("沿右斜线扑爪", (8, 10, 23, 21),
                        ((0,1,0,-1,-3),(1,-1,0,0,4),(1,-3,0,0,8),(-1,-1,0,1,0))),
    "alternate": Pose("举爪向上指", (10, 6, 21, 25),
                      ((0,0,0,0,0),(0,-1,0,1,2),(0,-2,0,1,-4),(0,1,0,-1,0))),
    "location": Pose("捧地图找路", (10, 9, 21, 22),
                     ((0,0,0,0,0),(0,0,0,0,7),(0,1,0,-1,-7),(1,-1,0,0,3))),
    "person": Pose("抱着一颗爱心", (10, 9, 21, 22),
                   ((0,0,0,0,-3),(-1,-1,1,1,-8),(0,-2,0,2,4),(0,-1,0,0,7))),
    "grab": Pose("双爪往前扑", (6, 12, 24, 19),
                 ((2,1,-3,-1,0),(0,0,0,0,-3),(-1,-2,2,2,0),(1,-1,-1,0,4))),
}

PALETTE = tuple(tuple(bytes.fromhex(hex_color)) for hex_color in (
    "35192d", "5c2b46", "803050", "a53554", "c74465", "e25e78", "f18093",
    "faa1ac", "f6bdb8", "f3d1bb", "f8e1c7", "fff4dc", "cb9298", "e5aaa1",
    "7c7145", "978a50", "b3a66a", "c9b777", "dbca9a", "7b8e57", "9dbd8e",
    "c2d1a8", "29635f", "4a9c88", "81c7b4", "c68b44", "f6c66e",
))
INDEXED_COLORS = Image.new("P", (1, 1))
INDEXED_COLORS.putpalette([channel for color in PALETTE for channel in color])


def load_poses(source: Path):
    names = list(POSES)
    artwork = {}
    for index in range(3):
        with Image.open(source / f"atlas-{index + 1}.png") as art:
            sheet = art.convert("RGBA")
        width, height = sheet.width // 3, sheet.height // 2
        for cell in range(6):
            row, col = divmod(cell, 3)
            image = sheet.crop((col * width, row * height, (col + 1) * width, (row + 1) * height))
            mask = image.getchannel("A").point(lambda opacity: 255 if opacity >= 160 else 0)
            bounds = mask.getbbox()
            if bounds is None or any(pos == edge for pos, edge in zip(bounds, (0, 0, width, height))):
                raise ValueError(f"Unexpected sprite bounds in atlas {index + 1}, cell {cell + 1}")
            image.putalpha(mask)
            artwork[names[index * 6 + cell]] = image.crop(bounds)
    return artwork


def crisp_pixels(art, size):
    """Pick intact palette colors from a small grid instead of averaging eye and fur colors."""
    width, height = size
    samples = art.resize((width * 3, height * 3), Image.Resampling.NEAREST)
    colors = samples.convert("RGB").quantize(palette=INDEXED_COLORS, dither=Image.Dither.NONE)
    opacity = samples.getchannel("A")
    pixel_colors = colors.load()
    pixel_alpha = opacity.load()
    distilled = Image.new("RGBA", size)
    result = distilled.load()
    for row in range(height):
        for col in range(width):
            x, y = col * 3, row * 3
            middle = (x + 1, y + 1)
            votes = Counter(
                pixel_colors[i, j]
                for j in range(y, y + 3)
                for i in range(x, x + 3)
                if pixel_alpha[i, j]
            )
            if sum(votes.values()) < 5:
                continue
            if votes[0] >= 3:
                # Dark outlines and facial marks can be narrower than one output pixel.
                chosen = 0
            else:
                if pixel_alpha[middle]:
                    votes[pixel_colors[middle]] += 2
                chosen = votes.most_common(1)[0][0]
            result[col, row] = (*PALETTE[chosen], 255)
    return distilled


def draw_pose(name, art, frame, resolution):
    pose = POSES[name]
    x, y, width, height = pose.bounds
    dx, dy, dw, dh, angle = pose.motion[frame]
    oriented = art.rotate(angle, expand=True)
    oriented = oriented.crop(oriented.getbbox())
    scale = resolution / 32
    left = round((x + dx) * scale)
    bottom = round((y + dy + height + dh) * scale)
    width = round((width + dw) * scale)
    height = round((height + dh) * scale)
    ratio = min(width / oriented.width, height / oriented.height)
    size = (round(oriented.width * ratio), round(oriented.height * ratio))
    origin = (left + (width - size[0]) // 2, bottom - size[1])
    return crisp_pixels(oriented, size), origin
