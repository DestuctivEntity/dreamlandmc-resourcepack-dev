"""Generate Bedrock + Java assets for the seasonal Frostbound set and the
Bedrock 3D Mjolnir attachable.

Run from the repository root (requires Pillow):
    python generate_seasonal_assets.py
"""
from pathlib import Path
import json
import random
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
BED = ROOT / "bedrock"
JAVA = ROOT / "assets"

# Vanilla armor layer layout templates (BetterModel ships the vanilla diamond sheets)
TEMPLATE_DIR = ROOT.parents[1] / "plugins" / "BetterModel" / "armors" / "armors" / "diamond"

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
OUT = (11, 28, 54, 255)
D = (22, 52, 96, 255)
M = (36, 86, 144, 255)
B = (58, 130, 196, 255)
L = (116, 196, 238, 255)
H = (188, 238, 252, 255)
W = (246, 254, 255, 255)
STEEL = (182, 202, 220, 255)
STEEL_D = (104, 126, 152, 255)
GEM = (127, 226, 255, 255)

FROST_RAMP = [
    (18, 46, 88), (26, 62, 112), (35, 84, 146), (46, 110, 178),
    (60, 138, 205), (82, 168, 226), (112, 198, 240), (156, 224, 250),
    (202, 243, 255), (240, 253, 255),
]


def ensure(p: Path):
    p.parent.mkdir(parents=True, exist_ok=True)


def save(img: Image.Image, path: Path):
    ensure(path)
    img.save(path)


def save_json(path: Path, data):
    ensure(path)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Worn armor layer sheets (64x32 vanilla humanoid layout)
# ---------------------------------------------------------------------------

def armor_layer(seed: int, template_name: str) -> Image.Image:
    """Frost-themed armor layer: recolour the vanilla armor UV layout with the
    ice ramp, then stamp frost emblems on helmet/chest regions."""
    template = TEMPLATE_DIR / template_name
    if not template.is_file():
        # fallback: flat sheet if templates are unavailable
        rnd = random.Random(seed)
        img = Image.new("RGBA", (64, 32), M)
        px = img.load()
        for y in range(32):
            for x in range(64):
                n = rnd.random()
                c = L if n > 0.93 else (D if n > 0.80 else B)
                px[x, y] = c
        return img

    src = Image.open(template).convert("RGBA")
    w, h = src.size
    sp = src.load()
    opaque = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = sp[x, y]
            if a > 0:
                opaque.append((0.299 * r + 0.587 * g + 0.114 * b, x, y))
    lums = sorted({round(l, 1) for l, _, _ in opaque})
    lo, hi = lums[0], lums[-1]

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    op = out.load()
    mask = Image.new("L", (w, h), 0)
    mp = mask.load()
    for l, x, y in opaque:
        t = (l - lo) / (hi - lo) if hi > lo else 0.0
        idx = min(len(FROST_RAMP) - 1, int(round(t * (len(FROST_RAMP) - 1))))
        r, g, b = FROST_RAMP[idx]
        # rim light where a pixel sits under a transparent edge
        if y > 0 and sp[x, y - 1][3] == 0:
            r, g, b = FROST_RAMP[min(len(FROST_RAMP) - 1, idx + 2)]
        # frost sparkles
        if t > 0.62 and ((x * 7 + y * 13 + seed) % 17 == 0):
            r, g, b = (255, 255, 255)
        elif t > 0.45 and ((x * 5 + y * 11 + seed) % 29 == 0):
            r, g, b = FROST_RAMP[8]
        op[x, y] = (r, g, b, 255)
        mp[x, y] = 255

    def paint(x, y, col):
        if 0 <= x < w and 0 <= y < h and mp[x, y]:
            op[x, y] = col

    def stamp_star(cx, cy, r):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            for k in range(1, r + 1):
                if dx and dy and k > max(1, r - 1):
                    continue
                paint(cx + dx * k, cy + dy * k, FROST_RAMP[9])
        paint(cx, cy, FROST_RAMP[8])
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            paint(cx + dx, cy + dy, FROST_RAMP[7])

    if template_name == "armor.png":
        # Helmet top (x8..15, y0..7): frost star
        stamp_star(11, 3, 2)
        # Helmet front (x8..15, y8..15): brow trim + gem
        for x in range(8, 16):
            paint(x, 11, FROST_RAMP[8])
            paint(x, 12, FROST_RAMP[7])
        paint(11, 13, FROST_RAMP[9]); paint(12, 13, FROST_RAMP[9])
        # Chestplate front (x20..27, y20..31): snowflake emblem
        stamp_star(23, 23, 2)
        stamp_star(23, 24, 1)
        # Chestplate back (x32..39, y20..31): vertical rune
        for y in range(22, 29):
            paint(35, y, FROST_RAMP[8] if y % 2 == 0 else FROST_RAMP[6])
        # Boots trim (leg front/back lower rows x0..15, y20..31)
        for x in list(range(0, 4)) + list(range(8, 12)):
            paint(x, 29, FROST_RAMP[8])
            paint(x, 30, FROST_RAMP[7])
    else:
        # Leggings: frost stars on leg fronts (x4..7 / x20..23) and cuffs
        for cx in (5, 21):
            stamp_star(cx, 23, 2)
        for x in list(range(0, 16)):
            paint(x, 30, FROST_RAMP[8])
    return out


# ---------------------------------------------------------------------------
# Atlases and snowflake icon helpers
# ---------------------------------------------------------------------------

def armor_layer_icon_helpers():
    pass


def mjolnir_atlas():
    tiles = ["mjolnir_head_side", "mjolnir_head_top", "mjolnir_head_end",
             "mjolnir_handle", "mjolnir_cap", "mjolnir_band"]
    atlas = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    src = JAVA / "dreamland" / "textures" / "item"
    positions = [(0, 0), (16, 0), (32, 0), (0, 16), (16, 16), (32, 16)]
    for name, pos in zip(tiles, positions):
        t = Image.open(src / f"{name}.png").convert("RGBA")
        if t.size != (16, 16):
            t = t.resize((16, 16))
        atlas.paste(t, pos)
    save(atlas, BED / "textures" / "items" / "mjolnir_atlas.png")


def sword_atlas():
    """64x64 atlas (32x32 tiles): blade (0,0), guard (32,0), grip (0,32), gem (32,32)."""
    atlas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))

    # --- blade tile: icy gradient, bevel edges, bright fuller, frost runes
    blade = Image.new("RGBA", (32, 32), B)
    d = ImageDraw.Draw(blade)
    for y in range(32):
        t = y / 31.0
        c = tuple(int(W[i] * (1 - t) + L[i] * t) for i in range(3))
        d.line((0, y, 31, y), fill=(c[0], c[1], c[2], 255))
    d.line((0, 0, 0, 31), fill=OUT)
    d.line((31, 0, 31, 31), fill=D)
    d.line((2, 0, 2, 31), fill=(255, 255, 255, 255))
    d.line((29, 0, 29, 31), fill=B)
    d.rectangle((13, 0, 18, 31), fill=H)
    d.line((15, 0, 15, 31), fill=(255, 255, 255, 255))
    d.line((16, 0, 16, 31), fill=GEM)
    for y in (5, 11, 17, 23, 29):
        d.point((10, y), fill=W); d.point((21, y + 2), fill=W)
        d.point((9, y + 1), fill=L); d.point((22, y + 3), fill=L)
    atlas.paste(blade, (0, 0))

    # --- guard tile: steel gradient, rivets, engraving
    guard = Image.new("RGBA", (32, 32), STEEL)
    d = ImageDraw.Draw(guard)
    for y in range(32):
        t = y / 31.0
        c = tuple(int(W[i] * (1 - t) + STEEL[i] * t) for i in range(3))
        d.line((0, y, 31, y), fill=(c[0], c[1], c[2], 255))
    d.rectangle((0, 0, 31, 2), fill=(255, 255, 255, 255))
    d.rectangle((0, 27, 31, 31), fill=D)
    d.line((0, 15, 31, 15), fill=L)
    d.line((0, 16, 31, 16), fill=GEM)
    for x in (3, 28):
        d.rectangle((x - 1, 6, x + 1, 8), fill=STEEL_D)
        d.point((x - 1, 6), fill=W)
    for x in range(8, 24, 3):
        d.line((x, 21, x + 1, 21), fill=STEEL_D)
    atlas.paste(guard, (32, 0))

    # --- grip tile: dark leather wrap with bands and stitching
    grip = Image.new("RGBA", (32, 32), D)
    d = ImageDraw.Draw(grip)
    for y in range(0, 32, 6):
        d.line((0, y, 31, y + 4), fill=M)
        d.line((0, y + 1, 31, y + 5), fill=(13, 34, 66, 255))
    for x in range(0, 32, 4):
        d.point((x, 3), fill=L); d.point((x + 2, 9), fill=L)
    d.line((3, 0, 3, 31), fill=L)
    d.line((28, 0, 28, 31), fill=OUT)
    atlas.paste(grip, (0, 32))

    # --- gem tile: faceted ice crystal
    gem = Image.new("RGBA", (32, 32), M)
    d = ImageDraw.Draw(gem)
    d.polygon([(16, 1), (28, 16), (16, 31), (4, 16)], fill=GEM, outline=OUT)
    d.polygon([(16, 4), (24, 16), (16, 28), (8, 16)], fill=L)
    d.polygon([(16, 7), (21, 16), (16, 25), (11, 16)], fill=H)
    d.polygon([(16, 10), (18, 16), (16, 22), (14, 16)], fill=(255, 255, 255, 255))
    d.line((16, 1, 16, 31), fill=W)
    d.line((4, 16, 28, 16), fill=W)
    atlas.paste(gem, (32, 32))

    save(atlas, BED / "textures" / "items" / "frostbound_sword_atlas.png")
    out = JAVA / "dreamland" / "textures" / "item"
    save(blade, out / "frostbound_blade.png")
    save(guard, out / "frostbound_guard.png")
    save(grip, out / "frostbound_grip.png")
    save(gem, out / "frostbound_gem.png")


# ---------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------

def face_uv(tile_xy, size=16):
    u, v = tile_xy
    return {"uv": [u, v], "uv_size": [size, size]}


def cube(origin, size, faces):
    return {"origin": origin, "size": size, "uv": faces}


def all_faces(tile_xy, size=16):
    f = face_uv(tile_xy, size)
    return {k: dict(f) for k in ("north", "south", "east", "west", "up", "down")}


def bedrock_geo(identifier, tex_w, tex_h, bone_name, cubes, pivot=(0, 4, 0)):
    return {
        "format_version": "1.16.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": identifier,
                    "texture_width": tex_w,
                    "texture_height": tex_h,
                    "visible_bounds_width": 3,
                    "visible_bounds_height": 3,
                    "visible_bounds_offset": [0, 1.5, 0],
                },
                "bones": [
                    {
                        "name": bone_name,
                        "pivot": list(pivot),
                        "binding": "query.item_slot_to_bone_name(context.item_slot)",
                        "cubes": cubes,
                    }
                ],
            }
        ],
    }


def write_mjolnir_geo():
    # Atlas tiles: head_side (0,0), head_top (16,0), head_end (32,0),
    # handle (0,16), cap (16,16), band (32,16)
    head = {
        "north": face_uv((0, 0)), "south": face_uv((0, 0)),
        "east": face_uv((32, 0)), "west": face_uv((32, 0)),
        "up": face_uv((16, 0)), "down": face_uv((16, 0)),
    }
    cubes = [
        cube([-6, 9, -3], [12, 7, 6], head),
        cube([-1.5, 0, -1.5], [3, 10, 3], all_faces((0, 16))),
        cube([-2, 0, -2], [4, 1.5, 4], all_faces((16, 16))),
        cube([-1.8, 7.8, -1.8], [3.6, 1.4, 3.6], all_faces((32, 16))),
    ]
    geo = bedrock_geo("geometry.dreamland.mjolnir", 48, 32, "mjolnir", cubes)
    save_json(BED / "models" / "entity" / "mjolnir.geo.json", geo)


# Aurora Edge cubes: (origin, size, tile) in Bedrock space; tiles are 32x32 in a 64x64 atlas
SWORD_TILES = {"blade": (0, 0), "guard": (32, 0), "grip": (0, 32), "gem": (32, 32)}
SWORD_CUBES = [
    # blade: three tapering crystal segments ending in an icicle point
    ([-1.0, 6.6, -0.35], [2.0, 7.0, 0.7], "blade"),
    ([-0.8, 13.6, -0.32], [1.6, 2.6, 0.64], "blade"),
    ([-0.55, 16.2, -0.28], [1.1, 1.6, 0.56], "blade"),
    ([-0.3, 17.8, -0.22], [0.6, 1.4, 0.44], "gem"),
    # clean frost bevels hugging the blade edges
    ([-1.55, 8.2, -0.22], [0.55, 4.4, 0.44], "gem"),
    ([1.0, 8.2, -0.22], [0.55, 4.4, 0.44], "gem"),
    ([-1.25, 13.2, -0.2], [0.45, 2.6, 0.4], "gem"),
    ([0.8, 13.2, -0.2], [0.45, 2.6, 0.4], "gem"),
    # glowing crystal core running up the blade
    ([-0.22, 6.9, -0.42], [0.44, 9.9, 0.84], "gem"),
    # crossguard: ice-crystal fork
    ([-2.0, 5.3, -0.75], [4.0, 1.2, 1.5], "guard"),
    ([-4.2, 5.9, -0.55], [2.2, 0.9, 1.1], "gem"),
    ([2.0, 5.9, -0.55], [2.2, 0.9, 1.1], "gem"),
    # grip + crystal pommel + icicle tail
    ([-0.7, 3.6, -0.7], [1.4, 1.75, 1.4], "grip"),
    ([-0.65, 1.9, -0.65], [1.3, 1.7, 1.3], "grip"),
    ([-1.3, -0.4, -1.3], [2.6, 2.3, 2.6], "gem"),
    ([-0.45, -1.8, -0.45], [0.9, 1.4, 0.9], "gem"),
]


def write_sword_geo():
    cubes = [cube(list(o), list(s), all_faces(SWORD_TILES[tile], 32)) for o, s, tile in SWORD_CUBES]
    geo = bedrock_geo("geometry.dreamland.frostbound_sword", 64, 64,
                      "frostbound_sword", cubes)
    save_json(BED / "models" / "entity" / "frostbound_sword.geo.json", geo)


def item_attachable(identifier, geo_id, texture, anim_prefix):
    return {
        "format_version": "1.10.0",
        "minecraft:attachable": {
            "description": {
                "identifier": identifier,
                "materials": {"default": "entity", "enchanted": "entity_alphatest_glint"},
                "textures": {
                    "default": texture,
                    "enchanted": "textures/misc/enchanted_item_glint",
                },
                "geometry": {"default": geo_id},
                "animations": {
                    "hold_first_person": f"{anim_prefix}.hold_first_person",
                    "hold_third_person": f"{anim_prefix}.hold_third_person",
                },
                "scripts": {
                    "animate": [
                        {"hold_first_person": "context.is_first_person == 1.0"},
                        {"hold_third_person": "context.is_first_person == 0.0"},
                    ]
                },
                "render_controllers": ["controller.render.item_default"],
            }
        },
    }


def write_item_attachables():
    save_json(BED / "attachables" / "mjolnir.json",
              item_attachable("dreamland:mjolnir", "geometry.dreamland.mjolnir",
                              "textures/items/mjolnir_atlas",
                              "animation.dreamland.mjolnir"))
    anims = {}
    for anim_name, bone in (("mjolnir", "mjolnir"),):
        anims[f"animation.dreamland.{anim_name}.hold_first_person"] = {
            "loop": True,
            "bones": {bone: {"rotation": [27, -39, -159],
                             "position": [0, 14.5, 2.4]}},
        }
        anims[f"animation.dreamland.{anim_name}.hold_third_person"] = {
            "loop": True,
            "bones": {bone: {"rotation": [-20, -32.5, 0],
                             "position": [0, 19, -4], "scale": 0.65}},
        }
    save_json(BED / "animations" / "seasonal_items.animation.json",
              {"format_version": "1.10.0", "animations": anims})


ARMOR_ATTACHABLES = {
    "frostbound_helmet": ("helm", "geometry.humanoid.armor.helmet",
                          "v.helmet_layer_visible = false;", "frostbound_layer_1"),
    "frostbound_chestplate": ("chest", "geometry.humanoid.armor.chestplate",
                              "v.chest_layer_visible = false;", "frostbound_layer_1"),
    "frostbound_leggings": ("leg", "geometry.humanoid.armor.leggings",
                            "v.leg_layer_visible = false;", "frostbound_layer_2"),
    "frostbound_boots": ("boot", "geometry.humanoid.armor.boots",
                         "v.boot_layer_visible = false;", "frostbound_layer_1"),
}


BEDROCK_ARMOR = {
    "frostbound_helmet": ("head", "helmet", "v.helmet_layer_visible = 0.0;", "frostbound_layer_1"),
    "frostbound_chestplate": ("chest", "chestplate", "v.chest_layer_visible = 0.0;", "frostbound_layer_1"),
    "frostbound_leggings": ("legs", "leggings", "v.leg_layer_visible = 0.0;", "frostbound_layer_2"),
    "frostbound_boots": ("feet", "boots", "v.boot_layer_visible = 0.0;", "frostbound_layer_1"),
}


def write_armor_attachables():
    """Bedrock 1.21.50+ custom armor attachables (current Geyser example schema)."""
    for ident, (slot, geo_slot, parent_setup, tex) in BEDROCK_ARMOR.items():
        data = {
            "format_version": "1.21.50",
            "minecraft:attachable": {
                "description": {
                    "identifier": f"dreamland:{ident}",
                    "materials": {"default": "armor", "enchanted": "armor_enchanted"},
                    "textures": {
                        "default": f"textures/equipment/{tex}",
                        "enchanted": "textures/misc/enchanted_actor_glint",
                    },
                    "geometry": {
                        "default": f"geometry.player.armor.{geo_slot}",
                    },
                    "scripts": {
                        "parent_setup": parent_setup,
                    },
                    "render_controllers": ["controller.render.armor"],
                }
            },
        }
        save_json(BED / "attachables" / f"{ident}.json", data)


# ---------------------------------------------------------------------------
# Icons (32x32 pixel art)
# ---------------------------------------------------------------------------

def icon_canvas():
    return Image.new("RGBA", (32, 32), (0, 0, 0, 0))


def poly(d, pts, fill, outline=OUT, width=1):
    d.polygon(pts, fill=fill)
    if outline:
        d.line(pts + [pts[0]], fill=outline, width=width, joint="curve")


def snowflake(d, cx, cy, r, col=W, thick=1):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        for k in range(1, r + 1):
            if dx != 0 and dy != 0 and k > max(1, r - 1):
                continue
            x = cx + dx * k
            y = cy + dy * k
            d.point((x, y), fill=col)
            if thick > 1:
                d.point((x + 1, y), fill=col)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.point((cx + dx, cy + dy), fill=col)
    d.point((cx, cy), fill=col)


def draw_helmet():
    im = icon_canvas(); d = ImageDraw.Draw(im)
    d.ellipse((3, 3, 28, 25), fill=D, outline=OUT, width=2)
    d.ellipse((5, 5, 26, 23), fill=M)
    d.arc((5, 4, 26, 24), 190, 300, fill=L, width=2)
    d.arc((7, 6, 24, 22), 200, 280, fill=H, width=1)
    d.polygon([(5, 15), (12, 15), (12, 28), (7, 28), (5, 24)], fill=M)
    d.line([(5, 15), (5, 24), (7, 28), (12, 28)], fill=OUT, width=2)
    d.line([(7, 17), (7, 25)], fill=L)
    d.line([(9, 17), (9, 26)], fill=B)
    d.polygon([(20, 15), (27, 15), (27, 24), (25, 28), (20, 28)], fill=M)
    d.line([(20, 15), (27, 15), (27, 24), (25, 28), (20, 28)], fill=OUT, width=2)
    d.line([(25, 17), (25, 25)], fill=L)
    d.line([(23, 17), (23, 26)], fill=B)
    d.rectangle((12, 15, 20, 27), fill=(10, 24, 46, 255))
    d.rectangle((13, 19, 15, 21), fill=GEM)
    d.point((14, 20), fill=W)
    d.rectangle((17, 19, 19, 21), fill=GEM)
    d.point((18, 20), fill=W)
    d.rectangle((10, 12, 22, 14), fill=H)
    d.line((10, 14, 22, 14), fill=L)
    d.polygon([(16, 1), (19, 6), (16, 11), (13, 6)], fill=H, outline=OUT)
    d.polygon([(16, 3), (17, 6), (16, 9), (15, 6)], fill=W)
    snowflake(d, 8, 9, 2, col=H)
    snowflake(d, 23, 9, 2, col=H)
    for x in (6, 9, 22, 25):
        d.polygon([(x, 28), (x + 2, 28), (x + 1, 31)], fill=H, outline=OUT)
    return im


def draw_chestplate():
    im = icon_canvas(); d = ImageDraw.Draw(im)
    body = [(9, 3), (23, 3), (29, 6), (30, 13), (25, 14), (24, 29), (8, 29), (7, 14), (2, 13), (3, 6)]
    poly(d, body, M, OUT, 2)
    d.polygon([(4, 5), (10, 3), (10, 11), (3, 12)], fill=B)
    d.polygon([(28, 5), (22, 3), (22, 11), (29, 12)], fill=B)
    d.line((4, 6, 9, 4), fill=L)
    d.line((28, 6, 23, 4), fill=L)
    d.point((5, 10), fill=H); d.point((27, 10), fill=H)
    d.polygon([(13, 2), (19, 2), (16, 8)], fill=D)
    d.line([(13, 2), (16, 8), (19, 2)], fill=OUT, width=2)
    d.polygon([(11, 8), (21, 8), (20, 26), (12, 26)], fill=B)
    d.line((11, 8, 21, 8), fill=L)
    d.line((11, 8, 12, 26), fill=D)
    d.line((21, 8, 20, 26), fill=D)
    snowflake(d, 16, 15, 3, col=W, thick=2)
    d.polygon([(16, 11), (18, 15), (16, 19), (14, 15)], fill=H)
    d.point((16, 15), fill=W)
    d.line((7, 16, 10, 16), fill=L); d.line((7, 18, 10, 18), fill=L)
    d.line((22, 16, 25, 16), fill=L); d.line((22, 18, 25, 18), fill=L)
    d.rectangle((8, 25, 24, 27), fill=H)
    d.line((8, 27, 24, 27), fill=B)
    d.line((8, 25, 24, 25), fill=W)
    d.polygon([(16, 23), (18, 25), (16, 28), (14, 25)], fill=GEM, outline=OUT)
    return im


def draw_leggings():
    im = icon_canvas(); d = ImageDraw.Draw(im)
    poly(d, [(6, 4), (26, 4), (25, 10), (7, 10)], B, OUT, 2)
    d.line((7, 6, 25, 6), fill=L)
    d.rectangle((7, 9, 25, 10), fill=D)
    d.polygon([(16, 5), (19, 8), (16, 11), (13, 8)], fill=H, outline=OUT)
    d.point((16, 8), fill=W)
    poly(d, [(7, 10), (15, 10), (14, 29), (8, 29)], M, OUT, 2)
    poly(d, [(17, 10), (25, 10), (24, 29), (18, 29)], M, OUT, 2)
    d.polygon([(9, 15), (14, 15), (13, 21), (9, 21)], fill=B)
    d.polygon([(18, 15), (23, 15), (23, 21), (19, 21)], fill=B)
    d.line((10, 16, 13, 16), fill=L); d.line((19, 16, 22, 16), fill=L)
    snowflake(d, 11, 18, 1, col=H); snowflake(d, 21, 18, 1, col=H)
    d.line((8, 12, 9, 26), fill=L); d.line((24, 12, 23, 26), fill=L)
    d.line((11, 12, 11, 15), fill=D); d.line((21, 12, 21, 15), fill=D)
    d.rectangle((8, 26, 14, 28), fill=H)
    d.rectangle((18, 26, 24, 28), fill=H)
    d.line((8, 28, 14, 28), fill=B); d.line((18, 28, 24, 28), fill=B)
    return im


def draw_boots():
    im = icon_canvas(); d = ImageDraw.Draw(im)

    def boot(off, mirror=False):
        xs = lambda x: off + (x if not mirror else (30 - x))
        def P(pts): return [(xs(x), y) for x, y in pts]
        poly(d, P([(5, 4), (13, 4), (13, 17), (15, 21), (15, 28), (3, 28), (3, 21), (5, 17)]), M, OUT, 2)
        d.polygon(P([(4, 4), (14, 4), (14, 8), (4, 8)]), fill=H)
        d.line(P([(4, 8), (14, 8)]), fill=L)
        d.line(P([(5, 6), (13, 6)]), fill=W)
        d.line(P([(6, 10), (6, 16)]), fill=L)
        d.line(P([(12, 10), (12, 16)]), fill=D)
        d.line(P([(5, 12), (13, 12)]), fill=D)
        d.line(P([(5, 15), (13, 15)]), fill=D)
        d.polygon(P([(3, 22), (9, 22), (9, 26), (3, 26)]), fill=B)
        d.line(P([(4, 23), (8, 23)]), fill=L)
        d.line(P([(3, 28), (15, 28)]), fill=OUT, width=2)
        d.point(P([(12, 24)])[0], fill=GEM)

    boot(0); boot(14)
    return im


def draw_sword_icon():
    im = icon_canvas(); d = ImageDraw.Draw(im)
    blade = [(21, 2), (29, 2), (30, 3), (12, 21), (9, 18), (11, 15)]
    poly(d, blade, B, OUT, 2)
    d.line((27, 4, 12, 19), fill=W)
    d.line((25, 4, 11, 18), fill=L)
    d.line((28, 6, 13, 21), fill=D)
    for x, y in ((23, 7), (26, 10), (19, 13), (16, 16)):
        d.polygon([(x, y), (x + 3, y - 2), (x + 1, y + 1)], fill=H, outline=OUT)
    poly(d, [(4, 15), (12, 13), (17, 18), (15, 22), (10, 17), (5, 18)], STEEL, OUT, 2)
    d.line((6, 16, 11, 15), fill=W)
    d.line((13, 17, 15, 20), fill=STEEL_D)
    d.point((5, 16), fill=GEM); d.point((14, 20), fill=GEM)
    poly(d, [(4, 19), (8, 23), (5, 26), (1, 22)], D, OUT, 2)
    d.line((5, 20, 2, 23), fill=L)
    d.line((6, 22, 4, 24), fill=GEM)
    poly(d, [(2, 25), (6, 27), (5, 31), (1, 29)], H, OUT, 2)
    d.point((3, 28), fill=W)
    d.point((22, 4), fill=W); d.point((20, 3), fill=H)
    return im


def write_icons():
    icons = {
        "frostbound_helmet": draw_helmet(),
        "frostbound_chestplate": draw_chestplate(),
        "frostbound_leggings": draw_leggings(),
        "frostbound_boots": draw_boots(),
        "frostbound_sword": draw_sword_icon(),
    }
    for name, im in icons.items():
        save(im, BED / "textures" / "items" / f"{name}.png")
        save(im, JAVA / "dreamland" / "textures" / "item" / f"{name}.png")


# ---------------------------------------------------------------------------
# JSON patching: Bedrock atlas/lang/mappings + Java item models
# ---------------------------------------------------------------------------

def patch_json(path: Path, fn):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    fn(data)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def patch_java_models():
    for piece in ("helmet", "chestplate", "leggings", "boots"):
        model = {
            "parent": "minecraft:item/generated",
            "textures": {"layer0": f"dreamland:item/frostbound_{piece}"},
        }
        save_json(JAVA / "dreamland" / "models" / "item" / f"frostbound_{piece}.json", model)

    # Aurora Edge is a normal flat handheld item model using its pixel-art sprite
    save_json(JAVA / "dreamland" / "models" / "item" / "frostbound_sword.json", {
        "parent": "minecraft:item/handheld",
        "textures": {"layer0": "dreamland:item/frostbound_sword"},
    })
    # Item definitions so the dreamland:frostbound_<piece> item_model component resolves
    for piece in ("helmet", "chestplate", "leggings", "boots", "sword"):
        save_json(JAVA / "dreamland" / "items" / f"frostbound_{piece}.json", {
            "model": {
                "type": "minecraft:model",
                "model": f"dreamland:item/frostbound_{piece}",
            }
        })

    equippable = {
        "layers": {
            "humanoid": [{"texture": "dreamland:frostbound"}],
            "humanoid_leggings": [{"texture": "dreamland:frostbound"}],
        }
    }
    # 1.21.10 equipment assets live under assets/<namespace>/equipment/<name>.json
    save_json(JAVA / "dreamland" / "equipment" / "frostbound.json", equippable)
    stale = JAVA / "dreamland" / "equippable" / "frostbound.json"
    if stale.exists():
        stale.unlink()

    base_models = {
        "diamond_helmet": ("frostbound_helmet", 2001),
        "diamond_chestplate": ("frostbound_chestplate", 2002),
        "diamond_leggings": ("frostbound_leggings", 2003),
        "diamond_boots": ("frostbound_boots", 2004),
        "diamond_sword": ("frostbound_sword", 2005),
    }
    for base, (custom, threshold) in base_models.items():
        doc = {
            "model": {
                "type": "minecraft:range_dispatch",
                "property": "minecraft:custom_model_data",
                "index": 0,
                "entries": [
                    {
                        "threshold": threshold,
                        "model": {
                            "type": "minecraft:model",
                            "model": f"dreamland:item/{custom}",
                        },
                    }
                ],
                "fallback": {
                    "type": "minecraft:model",
                    "model": f"minecraft:item/{base}",
                },
            }
        }
        save_json(JAVA / "minecraft" / "items" / f"{base}.json", doc)


def patch_bedrock():
    atlas_path = BED / "textures" / "item_texture.json"

    def add_atlas(data):
        td = data.setdefault("texture_data", {})
        for name in ("frostbound_helmet", "frostbound_chestplate",
                     "frostbound_leggings", "frostbound_boots",
                     "frostbound_sword"):
            td[f"dreamland:{name}"] = {"textures": [f"textures/items/{name}"]}

    patch_json(atlas_path, add_atlas)

    lang = BED / "texts" / "en_US.lang"
    text = lang.read_text(encoding="utf-8")
    marker = "item.dreamland:frostbound_helmet=Frostbound Crown"
    if marker not in text:
        if not text.endswith("\n"):
            text += "\n"
        text += (
            "item.dreamland:frostbound_helmet=Frostbound Crown\n"
            "item.dreamland:frostbound_chestplate=Frostbound Mantle\n"
            "item.dreamland:frostbound_leggings=Frostbound Legwraps\n"
            "item.dreamland:frostbound_boots=Frostbound Treads\n"
            "item.dreamland:frostbound_sword=Aurora Edge\n"
        )
        lang.write_text(text, encoding="utf-8")

    # NOTE: bedrock/manifest.json is managed manually (shared vs DEV forks carry
    # different identities/versions); do not rewrite it from this generator.
    maps_path = ROOT / "bedrock-mappings.json"

    def add_maps(data):
        items = data.setdefault("items", {})
        armor = [
            ("diamond_helmet", "head", 2001, "dreamland:frostbound_helmet", "Frostbound Crown", 3,
             "itemGroup.name.helmet"),
            ("diamond_chestplate", "chest", 2002, "dreamland:frostbound_chestplate", "Frostbound Mantle", 8,
             "itemGroup.name.chestplate"),
            ("diamond_leggings", "legs", 2003, "dreamland:frostbound_leggings", "Frostbound Legwraps", 6,
             "itemGroup.name.leggings"),
            ("diamond_boots", "feet", 2004, "dreamland:frostbound_boots", "Frostbound Treads", 3,
             "itemGroup.name.boots"),
        ]
        for java_item, slot, cmd, ident, name, prot, group in armor:
            # Geyser v2 definition mapping keyed by the Nexo item_model component (nexo:<item id>)
            entry = {
                "type": "definition",
                "model": "nexo:" + ident.split(":", 1)[1],
                "bedrock_identifier": ident,
                "display_name": name,
                "bedrock_options": {
                    "icon": ident,
                    "protection_value": prot,
                    "creative_category": "equipment",
                    "creative_group": group,
                },
                "components": {
                    "minecraft:equippable": {"slot": slot},
                    "minecraft:max_stack_size": 1,
                },
            }
            items.pop(java_item, None)
            items[f"minecraft:{java_item}"] = [entry]
        items["minecraft:diamond_sword"] = [{
            "type": "definition",
            "model": "nexo:aurora_edge",
            "bedrock_identifier": "dreamland:frostbound_sword",
            "display_name": "\u00a7b\u00a7lAurora Edge",
            "bedrock_options": {
                "icon": "dreamland:frostbound_sword",
                "display_handheld": True,
                "creative_category": "equipment",
                "creative_group": "itemGroup.name.sword",
            },
        }]

    patch_json(maps_path, add_maps)


# ---------------------------------------------------------------------------
# BetterModel worn 3D armor (Java): players/frostbound_armor.bbmodel
# ---------------------------------------------------------------------------
ARMOR_TILES = {"plate": (0, 0), "trim": (32, 0), "fur": (0, 32), "gem": (32, 32)}
ARMOR_CUBES = {
    "h_ph_head": [
        ("helmet_crown", [-4.1, 28.4, -4.1], [4.1, 30.7, 4.1], "plate"),
        ("helmet_back", [-4.05, 23.2, 3.35], [4.05, 28.4, 4.2], "plate"),
        ("helmet_side_r", [3.72, 23.2, -3.4], [4.2, 28.4, 3.4], "plate"),
        ("helmet_side_l", [-4.2, 23.2, -3.4], [-3.72, 28.4, 3.4], "plate"),
        ("helmet_brow", [-4.2, 25.8, -4.25], [4.2, 26.75, -3.5], "trim"),
        ("helmet_cheek_r", [3.0, 22.75, -4.15], [4.2, 25.8, -3.4], "plate"),
        ("helmet_cheek_l", [-4.2, 22.75, -4.15], [-3.0, 25.8, -3.4], "plate"),
        ("helmet_crest", [-0.6, 30.4, -3.0], [0.6, 33.6, 1.4], "gem"),
        ("helmet_horn_r", [2.5, 30.5, -0.9], [3.5, 32.9, 0.1], "gem"),
        ("helmet_horn_l", [-3.5, 30.5, -0.9], [-2.5, 32.9, 0.1], "gem"),
    ],
    "pc_chest": [
        ("chest_front", [-4.08, 13.2, -2.28], [4.08, 21.6, -1.72], "plate"),
        ("chest_back", [-4.08, 13.2, 1.72], [4.08, 21.6, 2.28], "plate"),
        ("chest_side_r", [3.72, 14.2, -1.72], [4.18, 21.0, 1.72], "plate"),
        ("chest_side_l", [-4.18, 14.2, -1.72], [-3.72, 21.0, 1.72], "plate"),
        ("chest_collar", [-4.3, 21.0, -2.35], [4.3, 22.5, 2.35], "fur"),
        ("chest_belt", [-4.14, 12.3, -2.3], [4.14, 13.5, 2.3], "trim"),
        ("chest_emblem", [-1.0, 15.8, -2.42], [1.0, 18.9, -2.22], "gem"),
    ],
    "pw_waist": [
        ("waist_buckle", [-0.95, 12.25, -2.42], [0.95, 13.55, -2.28], "gem"),
    ],
    "pra_right_arm": [
        ("pauldron_r", [3.55, 20.2, -2.2], [7.95, 23.0, 2.2], "plate"),
        ("pauldron_trim_r", [7.75, 19.5, -1.95], [8.25, 21.3, 1.95], "trim"),
        ("pauldron_spike_r", [6.5, 23.0, -0.8], [7.5, 25.6, 0.2], "gem"),
    ],
    "pla_left_arm": [
        ("pauldron_l", [-7.95, 20.2, -2.2], [-3.55, 23.0, 2.2], "plate"),
        ("pauldron_trim_l", [-8.25, 19.5, -1.95], [-7.75, 21.3, 1.95], "trim"),
        ("pauldron_spike_l", [-7.5, 23.0, -0.8], [-6.5, 25.6, 0.2], "gem"),
    ],
    "prfa_right_forearm": [
        ("bracer_r", [3.72, 12.4, -2.05], [7.62, 14.5, 2.05], "plate"),
        ("cuff_r", [3.65, 11.5, -2.12], [7.7, 12.4, 2.12], "trim"),
    ],
    "plfa_left_forearm": [
        ("bracer_l", [-7.62, 12.4, -2.05], [-3.72, 14.5, 2.05], "plate"),
        ("cuff_l", [-7.7, 11.5, -2.12], [-3.65, 12.4, 2.12], "trim"),
    ],
    "prl_right_leg": [
        ("tasset_r", [-0.15, 7.6, -2.15], [3.95, 11.1, 2.15], "plate"),
        ("knee_trim_r", [-0.1, 6.3, -2.2], [3.9, 7.65, 2.2], "trim"),
    ],
    "pll_left_leg": [
        ("tasset_l", [-3.95, 7.6, -2.15], [0.15, 11.1, 2.15], "plate"),
        ("knee_trim_l", [-3.9, 6.3, -2.2], [0.1, 7.65, 2.2], "trim"),
    ],
    "prfl_right_foreleg": [
        ("boot_r", [-0.08, 0.05, -2.12], [3.82, 5.4, 2.12], "plate"),
        ("boot_fur_r", [-0.12, 5.0, -2.18], [3.86, 6.05, 2.18], "fur"),
        ("toe_r", [0.0, 0.0, -2.3], [3.75, 1.5, -2.0], "trim"),
    ],
    "plfl_left_foreleg": [
        ("boot_l", [-3.82, 0.05, -2.12], [0.08, 5.4, 2.12], "plate"),
        ("boot_fur_l", [-3.86, 5.0, -2.18], [0.12, 6.05, 2.18], "fur"),
        ("toe_l", [-3.75, 0.0, -2.3], [0.0, 1.5, -2.0], "trim"),
    ],
}


def armor_model_atlas() -> Image.Image:
    """64x64 BetterModel armor palette: plate (0,0), trim (32,0), fur (0,32), gem (32,32)."""
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # plate tile
    for y in range(32):
        t = y / 31.0
        c = tuple(int(FROST_RAMP[4][i] * (1 - t) + FROST_RAMP[1][i] * t) for i in range(3))
        d.line((0, y, 31, y), fill=(c[0], c[1], c[2], 255))
    d.rectangle((0, 0, 31, 31), outline=FROST_RAMP[0])
    d.line((1, 1, 30, 1), fill=FROST_RAMP[7])
    d.line((1, 2, 1, 30), fill=FROST_RAMP[6])
    d.line((2, 30, 30, 30), fill=FROST_RAMP[0])
    for x, y in ((4, 4), (27, 4), (4, 27), (27, 27)):
        d.point((x, y), fill=FROST_RAMP[9])
        d.point((x + 1, y), fill=FROST_RAMP[5])
    stamp = ImageDraw.Draw(im)
    snowflake(stamp, 16, 16, 6, col=FROST_RAMP[8], thick=1)
    d.line((8, 23, 23, 23), fill=FROST_RAMP[6])

    # trim tile (x 32..63, y 0..31)
    for y in range(32):
        t = y / 31.0
        c = tuple(int(255 * (1 - t) + STEEL[2] * t) for i in range(3))
        d.line((32, y, 63, y), fill=(c[0], c[1], c[2], 255))
    d.line((32, 0, 63, 0), fill=(255, 255, 255, 255))
    d.line((32, 31, 63, 31), fill=STEEL_D)
    for x in range(35, 62, 6):
        d.line((x, 6, x + 2, 6), fill=(255, 255, 255, 255))
        d.line((x, 25, x + 2, 25), fill=STEEL_D)
    d.line((32, 16, 63, 16), fill=L)

    # fur tile (x 0..31, y 32..63)
    d.rectangle((0, 32, 31, 63), fill=(223, 246, 255, 255))
    for y in range(34, 63, 5):
        for x in range(0, 32, 4):
            d.line((x, y, x + 2, y + 1), fill=(255, 255, 255, 255))
            d.line((x + 1, y + 2, x + 3, y + 2), fill=(183, 226, 247, 255))

    # gem tile (x 32..63, y 32..63)
    d.rectangle((32, 32, 63, 63), fill=M)
    d.polygon([(48, 33), (60, 48), (48, 63), (36, 48)], fill=GEM, outline=OUT)
    d.polygon([(48, 36), (56, 48), (48, 60), (40, 48)], fill=L)
    d.polygon([(48, 39), (53, 48), (48, 57), (43, 48)], fill=H)
    d.polygon([(48, 42), (50, 48), (48, 54), (46, 48)], fill=(255, 255, 255, 255))
    d.line((48, 33, 48, 63), fill=W)
    d.line((36, 48, 60, 48), fill=W)
    return im


def write_bettermodel_armor():
    import base64
    import io
    import uuid as uuidlib
    players_dir = ROOT.parents[1] / "plugins" / "BetterModel" / "players"
    template_path = players_dir / "steve.bbmodel"
    if not template_path.is_file():
        print("BetterModel steve.bbmodel missing; skipping armor model")
        return
    template = json.loads(template_path.read_text(encoding="utf-8-sig"))
    atlas = armor_model_atlas()
    buf = io.BytesIO()
    atlas.save(buf, format="PNG")
    source = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

    elements = []
    by_group = {}
    for group_name, cubes in ARMOR_CUBES.items():
        ids = by_group.setdefault(group_name, [])
        for name, frm, to, tile in cubes:
            uid = str(uuidlib.uuid4())
            ids.append(uid)
            tx, ty = ARMOR_TILES[tile]
            uv = [tx, ty, tx + 32, ty + 32]
            faces = {face: {"uv": list(uv), "texture": 0}
                     for face in ("north", "east", "south", "west", "up", "down")}
            elements.append({
                "name": name,
                "box_uv": False,
                "render_order": "default",
                "locked": False,
                "allow_mirror_modeling": True,
                "from": frm,
                "to": to,
                "autouv": 0,
                "color": 0,
                "origin": [0, 0, 0],
                "uv_offset": [tx, ty],
                "faces": faces,
                "type": "cube",
                "uuid": uid,
            })

    groups = template.get("groups", [])
    group_by_uuid = {g["uuid"]: g["name"] for g in groups}

    def rebuild(nodes):
        out = []
        for node in nodes:
            if not isinstance(node, dict):
                continue  # drop old element refs
            new_node = {"uuid": node["uuid"], "isOpen": node.get("isOpen", True), "children": []}
            name = group_by_uuid.get(node["uuid"], "")
            child_nodes = rebuild(node.get("children", []))
            new_node["children"] = by_group.get(name, []) + child_nodes
            out.append(new_node)
        return out

    model = dict(template)
    model["name"] = "frostbound_armor"
    model["model_identifier"] = ""
    model["elements"] = elements
    model["outliner"] = rebuild(template.get("outliner", []))
    model["textures"] = [{
        "name": "frostbound_armor.png",
        "path": "",
        "folder": "",
        "namespace": "",
        "id": "0",
        "group": "",
        "width": 64,
        "height": 64,
        "uv_width": 64,
        "uv_height": 64,
        "particle": False,
        "use_as_default": False,
        "layers_enabled": False,
        "sync_to_project": "",
        "render_mode": "default",
        "render_sides": "auto",
        "pbr_channel": "color",
        "frame_time": 1,
        "frame_order_type": "loop",
        "frame_order": "",
        "frame_interpolate": False,
        "visible": True,
        "internal": True,
        "saved": False,
        "uuid": str(uuidlib.uuid4()),
        "source": source,
    }]
    model["animations"] = []
    out_path = players_dir / "frostbound_armor.bbmodel"
    out_path.write_text(json.dumps(model, indent=1), encoding="utf-8")
    print(f"Wrote {out_path}")


def sword_sprite() -> Image.Image:
    """Flat pixel-art icicle crystal sword sprite (64x64), rotated 45 degrees."""
    # vertical sword 30x64: icy jagged blade, crystal guard, dark wrapped grip, pommel
    w, h = 30, 64
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = 15

    # blade body: jagged ice crystal with serrations
    # main blade shape
    blade = []
    for y in range(2, 43):
        # width profile: point at top, widest around y 8-30, tapers toward guard
        if y < 7:
            half = 1 + (y - 2) // 2
        elif y < 30:
            half = 5
        else:
            half = max(2, 5 - (y - 30) // 5)
        blade.append((y, half))
    for y, half in blade:
        # base colour gradient: white-cyan tip -> cyan mid -> deeper blue near guard with streaks
        t = (y - 2) / 40.0
        if t < 0.35:
            base = (196, 244, 255, 255)
        elif t < 0.7:
            base = (108, 206, 240, 255)
        else:
            base = (60, 140, 208, 255)
        d.line((cx - half, y, cx + half, y), fill=base)
        # bright left edge, dark right edge
        d.point((cx - half, y), fill=(236, 253, 255, 255))
        d.point((cx + half, y), fill=(30, 78, 132, 255))
        # inner crystal streaks
        if 6 <= y <= 40:
            if (y + 1) % 7 < 2:
                d.line((cx - 1, y, cx + 1, y), fill=(206, 246, 255, 255))
            if (y + 4) % 9 < 2:
                d.point((cx + 2, y), fill=(244, 254, 255, 255))
            if (y + 2) % 8 < 2:
                d.point((cx - 3, y), fill=(150, 230, 250, 255))
            # dark core streak
            d.point((cx + 1, y), fill=(42, 110, 170, 255))
    # jagged frost teeth along both edges
    for ty, side, length in ((8, -1, 4), (13, 1, 4), (18, -1, 3), (23, 1, 5), (28, -1, 4), (33, 1, 3), (37, -1, 3)):
        x0 = cx + side * 5
        if side < 0:
            pts = [(x0, ty), (x0 - length + 1, ty + 1), (x0, ty + 2)]
        else:
            pts = [(x0, ty), (x0 + length - 1, ty + 1), (x0, ty + 2)]
        d.polygon(pts, fill=(190, 242, 255, 255), outline=(27, 58, 99, 255))
    # tiny snowflake sparkles on blade
    for sx, sy in ((cx - 3, 10), (cx + 2, 15), (cx - 2, 21), (cx + 3, 27), (cx - 3, 33)):
        d.point((sx, sy), fill=(255, 255, 255, 255))
        d.point((sx + 1, sy), fill=(200, 246, 255, 255))

    # crossguard: icy swept crystal fork
    d.polygon([(4, 43), (12, 41), (18, 41), (26, 43), (24, 46), (19, 45), (18, 48), (12, 48), (11, 45), (6, 46)],
              fill=(182, 208, 228, 255), outline=(27, 58, 99, 255))
    d.line((6, 44, 13, 42), fill=(240, 253, 255, 255))
    d.line((17, 42, 24, 44), fill=(240, 253, 255, 255))
    d.line((6, 46, 24, 46), fill=(96, 118, 146, 255))
    d.rectangle((14, 43, 16, 45), fill=(127, 226, 255, 255))
    # side crystal prongs pointing up
    d.polygon([(3, 43), (6, 37), (7, 43)], fill=(190, 242, 255, 255), outline=(27, 58, 99, 255))
    d.polygon([(27, 43), (24, 37), (23, 43)], fill=(190, 242, 255, 255), outline=(27, 58, 99, 255))

    # grip: dark wrapped handle with bands
    d.rectangle((12, 48, 18, 59), fill=(74, 62, 86, 255), outline=(27, 30, 48, 255))
    for y in range(50, 59, 3):
        d.line((13, y, 17, y + 1), fill=(136, 118, 150, 255))
        d.line((13, y + 1, 17, y + 2), fill=(48, 40, 62, 255))
    d.line((13, 49, 13, 58), fill=(156, 140, 172, 255))

    # pommel block
    d.rectangle((10, 59, 20, 63), fill=(108, 118, 146, 255), outline=(27, 30, 48, 255))
    d.line((11, 60, 19, 60), fill=(186, 202, 222, 255))
    d.line((11, 62, 19, 62), fill=(64, 72, 96, 255))

    # dark outline: dilate alpha mask by 1px
    px = im.load()
    solid = [[px[x, y][3] > 0 for x in range(w)] for y in range(h)]
    out = im.copy()
    op = out.load()
    for y in range(h):
        for x in range(w):
            if not solid[y][x]:
                near = False
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and solid[ny][nx]:
                        near = True
                        break
                if near:
                    op[x, y] = OUT

    # rotate 45 deg clockwise so tip points top-right, handle bottom-left
    rot = out.rotate(-45, resample=Image.NEAREST, expand=True)
    canvas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    canvas.alpha_composite(rot, ((64 - rot.width) // 2, (64 - rot.height) // 2))
    return canvas


def armor_layer_v2(seed: int, template_name: str) -> Image.Image:
    """Detailed worn armor sheet: closed UV mask (fewer skin gaps), bevel shading,
    helmet visor with glowing eyes, chest snowflake, leg stars and trim bands."""
    from PIL import ImageFilter
    template = TEMPLATE_DIR / template_name
    if not template.is_file():
        return armor_layer(seed, template_name)
    src = Image.open(template).convert("RGBA")
    w, h = src.size
    sp = src.load()
    mask = Image.new("L", (w, h), 0)
    mp = mask.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] > 0:
                mp[x, y] = 255
    closed = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    cp = closed.load()

    lum_grid = {}
    lums = []
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] > 0:
                r, g, b, _ = sp[x, y]
                l = 0.299 * r + 0.587 * g + 0.114 * b
                lum_grid[(x, y)] = l
                lums.append(l)
    lo, hi = min(lums), max(lums)

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    op = out.load()
    for y in range(h):
        for x in range(w):
            if cp[x, y] == 0:
                continue
            if (x, y) in lum_grid:
                t = (lum_grid[(x, y)] - lo) / (hi - lo) if hi > lo else 0.3
            else:
                near = [lum_grid[(x + dx, y + dy)] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                        if (x + dx, y + dy) in lum_grid]
                if near:
                    t = (sum(near) / len(near) - lo) / (hi - lo) if hi > lo else 0.3
                else:
                    t = 0.35
            idx = min(len(FROST_RAMP) - 1, int(round(t * (len(FROST_RAMP) - 1))))
            r, g, b = FROST_RAMP[idx]
            # bevel: top edges bright, bottom edges dark
            if y > 0 and cp[x, y - 1] == 0:
                r, g, b = FROST_RAMP[8]
            elif y + 1 < h and cp[x, y + 1] == 0:
                r, g, b = FROST_RAMP[1]
            elif x > 0 and cp[x - 1, y] == 0:
                r, g, b = FROST_RAMP[min(9, idx + 1)]
            elif x + 1 < w and cp[x + 1, y] == 0:
                r, g, b = FROST_RAMP[max(0, idx - 1)]
            if t > 0.55 and ((x * 7 + y * 13 + seed) % 19 == 0):
                r, g, b = (255, 255, 255)
            op[x, y] = (r, g, b, 255)

    def paint(x, y, col):
        if 0 <= x < w and 0 <= y < h and cp[x, y]:
            op[x, y] = col

    def stamp_star(cx, cy, r):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            for k in range(1, r + 1):
                if dx and dy and k > max(1, r - 1):
                    continue
                paint(cx + dx * k, cy + dy * k, FROST_RAMP[9])
        paint(cx, cy, FROST_RAMP[8])
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            paint(cx + dx, cy + dy, FROST_RAMP[7])

    if template_name == "armor.png":
        # snowflake on helmet crown
        stamp_star(11, 3, 2)
        # helmet face: dark visor slit + glowing ice eyes, trim brow
        for x in range(8, 16):
            paint(x, 9, FROST_RAMP[8])
        for y in range(10, 14):
            for x in range(8, 16):
                paint(x, y, (10, 22, 42, 255))
        for ey in (11, 12):
            paint(10, ey, GEM); paint(11, ey, W)
            paint(13, ey, GEM); paint(14, ey, W)
        paint(8, 10, FROST_RAMP[7]); paint(15, 10, FROST_RAMP[7])
        # chest front snowflake emblem + trim line
        stamp_star(23, 23, 2); stamp_star(23, 24, 1)
        for x in range(20, 28):
            paint(x, 30, FROST_RAMP[8])
        # back rune
        for y in range(22, 29):
            paint(35, y, FROST_RAMP[8] if y % 2 == 0 else FROST_RAMP[6])
        # shoulder/boot trim
        for x in list(range(0, 4)) + list(range(8, 12)):
            paint(x, 29, FROST_RAMP[8]); paint(x, 30, FROST_RAMP[7])
    else:
        for cx in (5, 21):
            stamp_star(cx, 23, 2)
        for x in range(0, 16):
            paint(x, 30, FROST_RAMP[8])
    return out


def armor_layer_v3(seed: int, template_name: str) -> Image.Image:
    """Java/Bedrock worn armor sheet v3: brighter frost ramp, plate bands, trim,
    visor eyes, snowflake emblem, rune, leg stars."""
    from PIL import ImageFilter
    template = TEMPLATE_DIR / template_name
    if not template.is_file():
        return armor_layer_v2(seed, template_name)
    src = Image.open(template).convert("RGBA")
    w, h = src.size
    sp = src.load()
    mask = Image.new("L", (w, h), 0)
    mp = mask.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] > 0:
                mp[x, y] = 255
    closed = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    cp = closed.load()

    lum_grid = {}
    lums = []
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] > 0:
                r, g, b, _ = sp[x, y]
                l = 0.299 * r + 0.587 * g + 0.114 * b
                lum_grid[(x, y)] = l
                lums.append(l)
    lo, hi = min(lums), max(lums)

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    op = out.load()
    for y in range(h):
        for x in range(w):
            if cp[x, y] == 0:
                continue
            if (x, y) in lum_grid:
                t = (lum_grid[(x, y)] - lo) / (hi - lo) if hi > lo else 0.3
            else:
                near = [lum_grid[(x + dx, y + dy)] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                        if (x + dx, y + dy) in lum_grid]
                t = ((sum(near) / len(near) - lo) / (hi - lo)) if near and hi > lo else 0.35
            # brighter, more contrasty frost ramp
            t2 = min(1.0, 0.16 + 0.98 * t)
            idx = min(len(FROST_RAMP) - 1, int(round(t2 * (len(FROST_RAMP) - 1))))
            r, g, b = FROST_RAMP[idx]
            if y > 0 and cp[x, y - 1] == 0:
                r, g, b = FROST_RAMP[9]
            elif y + 1 < h and cp[x, y + 1] == 0:
                r, g, b = FROST_RAMP[1]
            elif x > 0 and cp[x - 1, y] == 0:
                r, g, b = FROST_RAMP[min(9, idx + 2)]
            elif x + 1 < w and cp[x + 1, y] == 0:
                r, g, b = FROST_RAMP[max(0, idx - 2)]
            if t > 0.5 and ((x * 7 + y * 13 + seed) % 23 == 0):
                r, g, b = (255, 255, 255)
            op[x, y] = (r, g, b, 255)

    def paint(x, y, col):
        if 0 <= x < w and 0 <= y < h and cp[x, y]:
            op[x, y] = col

    def line(x1, y1, x2, y2, col):
        if x1 == x2:
            for y in range(min(y1, y2), max(y1, y2) + 1):
                paint(x1, y, col)
        else:
            for x in range(min(x1, x2), max(x1, x2) + 1):
                paint(x, y1, col)

    def stamp_star(cx, cy, r):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            for k in range(1, r + 1):
                if dx and dy and k > max(1, r - 1):
                    continue
                paint(cx + dx * k, cy + dy * k, FROST_RAMP[9])
        paint(cx, cy, FROST_RAMP[8])
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            paint(cx + dx, cy + dy, FROST_RAMP[7])

    if template_name == "armor.png":
        # helmet crown snowflake
        stamp_star(11, 3, 2)
        # helmet band: bright bottom brim + brow + visor eyes
        line(0, 14, 31, 14, FROST_RAMP[8])
        line(0, 13, 31, 13, FROST_RAMP[5])
        for x in range(8, 16):
            paint(x, 9, FROST_RAMP[8])
        for y in range(10, 14):
            for x in range(8, 16):
                paint(x, y, (10, 22, 42, 255))
        for ey in (11, 12):
            paint(10, ey, GEM); paint(11, ey, W)
            paint(13, ey, GEM); paint(14, ey, W)
        paint(8, 10, FROST_RAMP[7]); paint(15, 10, FROST_RAMP[7])
        # chest front: emblem + belt trim + edge seams
        stamp_star(23, 23, 2); stamp_star(23, 24, 1)
        line(20, 27, 27, 27, FROST_RAMP[8])
        line(20, 28, 27, 28, FROST_RAMP[6])
        line(20, 17, 27, 17, FROST_RAMP[8])
        # back rune + belt
        for y in range(22, 28):
            paint(35, y, FROST_RAMP[9] if y % 2 == 0 else FROST_RAMP[6])
        line(32, 28, 39, 28, FROST_RAMP[8])
        # shoulder / arm trim bands
        line(40, 21, 55, 21, FROST_RAMP[8])
        line(40, 29, 55, 29, FROST_RAMP[6])
        for x in (43, 47, 51):
            for y in range(23, 28, 2):
                paint(x, y, FROST_RAMP[8])
        # boot cuffs
        for x in list(range(0, 4)) + list(range(8, 12)):
            paint(x, 26, FROST_RAMP[9]); paint(x, 27, FROST_RAMP[7])
        line(0, 30, 15, 30, FROST_RAMP[8])
        # helmet face window: fully open so the whole face shows (no visor)
        # (also clear the bottom row to remove a stray 4-pixel chin strip at x=8..11)
        for y in range(10, 16):
            for x in range(8, 16):
                op[x, y] = (0, 0, 0, 0)
    else:
        for cx in (5, 21):
            stamp_star(cx, 23, 2)
        line(0, 30, 39, 30, FROST_RAMP[8])
        line(0, 22, 39, 22, FROST_RAMP[6])
        for x in (3, 15, 23, 35):
            line(x, 24, x, 29, FROST_RAMP[8])
    return out


def long_sword_sprite() -> Image.Image:
    """Longer flat pixel-art icicle crystal sword sprite (64x64), rotated 45 deg."""
    w, h = 26, 64
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = 13

    # long tapered crystal blade (y 1..50)
    for y in range(1, 51):
        if y < 6:
            half = 1 + y // 2
        elif y < 34:
            half = 4
        else:
            half = max(1, 4 - (y - 34) // 5)
        t = (y - 1) / 49.0
        if t < 0.3:
            base = (196, 244, 255, 255)
        elif t < 0.65:
            base = (108, 206, 240, 255)
        else:
            base = (60, 140, 208, 255)
        d.line((cx - half, y, cx + half, y), fill=base)
        d.point((cx - half, y), fill=(236, 253, 255, 255))
        d.point((cx + half, y), fill=(30, 78, 132, 255))
        if 6 <= y <= 48:
            if (y + 1) % 7 < 2:
                d.line((cx - 1, y, cx + 1, y), fill=(206, 246, 255, 255))
            if (y + 4) % 9 < 2:
                d.point((cx + 2, y), fill=(244, 254, 255, 255))
            if (y + 2) % 8 < 2:
                d.point((cx - 2, y), fill=(150, 230, 250, 255))
            d.point((cx + 1, y), fill=(42, 110, 170, 255))

    # jagged frost teeth along both edges
    for ty, side, length in ((7, -1, 4), (12, 1, 4), (18, -1, 4), (24, 1, 4),
                             (30, -1, 4), (36, 1, 4), (42, -1, 3), (46, 1, 3)):
        x0 = cx + side * 4
        if side < 0:
            pts = [(x0, ty), (x0 - length + 1, ty + 1), (x0, ty + 2)]
        else:
            pts = [(x0, ty), (x0 + length - 1, ty + 1), (x0, ty + 2)]
        d.polygon(pts, fill=(190, 242, 255, 255), outline=(27, 58, 99, 255))

    # snowflake sparkles
    for sx, sy in ((cx - 3, 9), (cx + 2, 14), (cx - 2, 20), (cx + 2, 26),
                   (cx - 3, 32), (cx + 1, 38), (cx - 2, 44)):
        d.point((sx, sy), fill=(255, 255, 255, 255))
        d.point((sx + 1, sy), fill=(200, 246, 255, 255))

    # crystal guarded fork at y 50
    d.polygon([(2, 51), (10, 49), (16, 49), (24, 51), (22, 54), (17, 53), (16, 56), (10, 56), (9, 53), (4, 54)],
              fill=(182, 208, 228, 255), outline=(27, 58, 99, 255))
    d.line((4, 52, 11, 50), fill=(240, 253, 255, 255))
    d.line((15, 50, 22, 52), fill=(240, 253, 255, 255))
    d.line((4, 54, 22, 54), fill=(96, 118, 146, 255))
    d.rectangle((12, 51, 14, 53), fill=(127, 226, 255, 255))
    d.polygon([(1, 51), (4, 45), (5, 51)], fill=(190, 242, 255, 255), outline=(27, 58, 99, 255))
    d.polygon([(25, 51), (22, 45), (21, 51)], fill=(190, 242, 255, 255), outline=(27, 58, 99, 255))

    # dark wrapped grip (y 55..61) + pommel (y 60..63)
    d.rectangle((10, 56, 16, 61), fill=(74, 62, 86, 255), outline=(27, 30, 48, 255))
    for y in range(57, 61, 2):
        d.line((11, y, 15, y + 1), fill=(136, 118, 150, 255))
        d.line((11, y + 1, 15, y + 2), fill=(48, 40, 62, 255))
    d.line((11, 57, 11, 60), fill=(156, 140, 172, 255))
    d.rectangle((8, 60, 18, 63), fill=(108, 118, 146, 255), outline=(27, 30, 48, 255))
    d.line((9, 61, 17, 61), fill=(186, 202, 222, 255))
    d.line((9, 63, 17, 63), fill=(64, 72, 96, 255))

    # dark outline
    px = im.load()
    solid = [[px[x, y][3] > 0 for x in range(w)] for y in range(h)]
    out = im.copy()
    op = out.load()
    for y in range(h):
        for x in range(w):
            if not solid[y][x]:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and solid[ny][nx]:
                        op[x, y] = OUT
                        break

    rot = out.rotate(-45, resample=Image.NEAREST, expand=True)
    if rot.width > 64 or rot.height > 64:
        scale = min(64 / rot.width, 64 / rot.height)
        rot = rot.resize((max(1, int(rot.width * scale)), max(1, int(rot.height * scale))), Image.NEAREST)
    canvas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    canvas.alpha_composite(rot, ((64 - rot.width) // 2, (64 - rot.height) // 2))
    return canvas


def main():
    mjolnir_atlas()
    write_mjolnir_geo()
    write_item_attachables()
    write_armor_attachables()
    layer1 = armor_layer_v3(1, "armor.png")
    layer2 = armor_layer_v3(2, "leggings.png")
    save(layer1, BED / "textures" / "equipment" / "frostbound_layer_1.png")
    save(layer2, BED / "textures" / "equipment" / "frostbound_layer_2.png")
    for stale in (BED / "textures" / "models" / "armor" / "frostbound_layer_1.png",
                  BED / "textures" / "models" / "armor" / "frostbound_layer_2.png"):
        if stale.exists():
            stale.unlink()
    save(layer1, JAVA / "dreamland" / "textures" / "entity" / "equipment" / "humanoid" / "frostbound.png")
    save(layer2, JAVA / "dreamland" / "textures" / "entity" / "equipment" / "humanoid_leggings" / "frostbound.png")
    write_icons()
    spr = long_sword_sprite()
    save(spr, BED / "textures" / "items" / "frostbound_sword.png")
    save(spr, JAVA / "dreamland" / "textures" / "item" / "frostbound_sword.png")
    # remove the retired 3D sword attachable/geo so Bedrock renders the flat item
    for stale in (BED / "attachables" / "frostbound_sword.json",
                  BED / "models" / "entity" / "frostbound_sword.geo.json",
                  BED / "textures" / "items" / "frostbound_sword_atlas.png"):
        if stale.exists():
            stale.unlink()
    patch_java_models()
    patch_bedrock()
    print("Seasonal assets generated.")


if __name__ == "__main__":
    main()
