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
    # blade core + tapered tip
    ([-0.8, 7.0, -0.35], [1.6, 10.8, 0.7], "blade"),
    ([-0.5, 17.8, -0.25], [1.0, 1.6, 0.5], "blade"),
    # serrated ice shards
    ([-1.9, 9.0, -0.25], [1.1, 0.9, 0.5], "blade"),
    ([-1.9, 12.0, -0.25], [1.1, 0.9, 0.5], "blade"),
    ([-1.7, 15.0, -0.25], [0.9, 0.8, 0.5], "blade"),
    ([0.8, 9.0, -0.25], [1.1, 0.9, 0.5], "blade"),
    ([0.8, 12.0, -0.25], [1.1, 0.9, 0.5], "blade"),
    ([0.8, 15.0, -0.25], [0.9, 0.8, 0.5], "blade"),
    # glowing crystal fuller
    ([-0.25, 7.6, -0.45], [0.5, 9.4, 0.9], "gem"),
    # crossguard: center, swept wings, wing gems
    ([-2.6, 5.2, -0.8], [5.2, 1.4, 1.6], "guard"),
    ([-5.4, 5.7, -0.6], [2.8, 1.0, 1.2], "guard"),
    ([2.6, 5.7, -0.6], [2.8, 1.0, 1.2], "guard"),
    ([-5.7, 6.1, -0.45], [0.9, 1.6, 0.9], "gem"),
    ([4.8, 6.1, -0.45], [0.9, 1.6, 0.9], "gem"),
    # wrapped grip segments
    ([-0.75, 3.4, -0.75], [1.5, 1.8, 1.5], "grip"),
    ([-0.8, 1.8, -0.8], [1.6, 1.6, 1.6], "grip"),
    ([-0.7, 0.6, -0.7], [1.4, 1.2, 1.4], "grip"),
    # pommel crystal + spike
    ([-1.6, -1.8, -1.6], [3.2, 2.4, 3.2], "gem"),
    ([-0.7, -3.2, -0.7], [1.4, 1.4, 1.4], "gem"),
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
    save_json(BED / "attachables" / "frostbound_sword.json",
              item_attachable("dreamland:frostbound_sword",
                              "geometry.dreamland.frostbound_sword",
                              "textures/items/frostbound_sword_atlas",
                              "animation.dreamland.frostbound_sword"))
    anims = {}
    for anim_name, bone in (("mjolnir", "mjolnir"),
                            ("frostbound_sword", "frostbound_sword")):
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


def write_armor_attachables():
    for ident, (layer, geo, parent_setup, tex) in ARMOR_ATTACHABLES.items():
        data = {
            "format_version": "1.8.0",
            "minecraft:attachable": {
                "description": {
                    "identifier": f"dreamland:{ident}",
                    "materials": {"default": "armor", "enchanted": "armor_enchanted"},
                    "textures": {
                        "default": f"textures/models/armor/{tex}",
                        "enchanted": "textures/misc/enchanted_actor_glint",
                        "baby": f"textures/models/armor/{tex}",
                    },
                    "geometry": {
                        "default": geo,
                        "baby": geo.replace("geometry.humanoid.armor",
                                            "geometry.humanoid.baby.armor"),
                    },
                    "scripts": {
                        "parent_setup": parent_setup,
                        "pre_animation": [
                            "v.use_baby_geo = q.is_baby && c.owning_entity->v.use_dedicated_baby_armor;"
                        ],
                    },
                    "render_controllers": ["controller.render.armor.v2"],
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

    # 3D Aurora Edge sword model generated from the same cube spec as Bedrock
    def cube3d(origin, size, tex):
        frm = [round(origin[0] + 8, 2), round(origin[1] + 8, 2), round(origin[2] + 8, 2)]
        to = [round(origin[0] + 8 + size[0], 2), round(origin[1] + 8 + size[1], 2),
              round(origin[2] + 8 + size[2], 2)]
        f = {"uv": [0, 0, 32, 32], "texture": f"#{tex}"}
        return {
            "from": frm,
            "to": to,
            "faces": {k: dict(f) for k in ("north", "south", "east", "west", "up", "down")},
        }

    sword_model = {
        "gui_light": "side",
        "textures": {
            "particle": "dreamland:item/frostbound_blade",
            "blade": "dreamland:item/frostbound_blade",
            "guard": "dreamland:item/frostbound_guard",
            "grip": "dreamland:item/frostbound_grip",
            "gem": "dreamland:item/frostbound_gem",
        },
        "elements": [cube3d(o, s, tile) for o, s, tile in SWORD_CUBES],
        "display": {
            "gui": {"rotation": [0, 0, 45], "translation": [0, 0, 0], "scale": [0.8, 0.8, 0.8]},
            "ground": {"rotation": [0, 0, 45], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
            "fixed": {"rotation": [0, 180, 45], "translation": [0, 0, 0], "scale": [0.9, 0.9, 0.9]},
            "head": {"rotation": [0, 180, 45], "translation": [0, 13, 7], "scale": [1, 1, 1]},
            "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4, 0.5], "scale": [0.85, 0.85, 0.85]},
            "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 4, 0.5], "scale": [0.85, 0.85, 0.85]},
            "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
            "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
        },
    }
    save_json(JAVA / "dreamland" / "models" / "item" / "frostbound_sword.json", sword_model)

    equippable = {
        "layers": {
            "humanoid": [{"texture": "dreamland:frostbound"}],
            "humanoid_leggings": [{"texture": "dreamland:frostbound"}],
        }
    }
    save_json(JAVA / "dreamland" / "equippable" / "frostbound.json", equippable)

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
            ("diamond_helmet", 2001, "dreamland:frostbound_helmet", "Frostbound Crown", 3,
             "itemGroup.name.helmet"),
            ("diamond_chestplate", 2002, "dreamland:frostbound_chestplate", "Frostbound Mantle", 8,
             "itemGroup.name.chestplate"),
            ("diamond_leggings", 2003, "dreamland:frostbound_leggings", "Frostbound Legwraps", 6,
             "itemGroup.name.leggings"),
            ("diamond_boots", 2004, "dreamland:frostbound_boots", "Frostbound Treads", 3,
             "itemGroup.name.boots"),
        ]
        for java_item, cmd, ident, name, prot, group in armor:
            entry = {
                "type": "legacy",
                "custom_model_data": cmd,
                "bedrock_identifier": ident,
                "display_name": name,
                "bedrock_options": {
                    "icon": ident,
                    "protection_value": prot,
                    "creative_category": "equipment",
                    "creative_group": group,
                },
            }
            items.pop(java_item, None)
            items[f"minecraft:{java_item}"] = [entry]
        items["minecraft:diamond_sword"] = [{
            "type": "legacy",
            "custom_model_data": 2005,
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


def main():
    mjolnir_atlas()
    sword_atlas()
    write_mjolnir_geo()
    write_sword_geo()
    write_item_attachables()
    write_armor_attachables()
    layer1 = armor_layer(1, "armor.png")
    layer2 = armor_layer(2, "leggings.png")
    save(layer1, BED / "textures" / "models" / "armor" / "frostbound_layer_1.png")
    save(layer2, BED / "textures" / "models" / "armor" / "frostbound_layer_2.png")
    save(layer1, JAVA / "dreamland" / "textures" / "entity" / "equipment" / "humanoid" / "frostbound.png")
    save(layer2, JAVA / "dreamland" / "textures" / "entity" / "equipment" / "humanoid_leggings" / "frostbound.png")
    write_icons()
    patch_java_models()
    patch_bedrock()
    print("Seasonal assets generated.")


if __name__ == "__main__":
    main()
