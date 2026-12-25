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

# Icy palette
DARK = (27, 58, 99, 255)
MID = (47, 109, 168, 255)
BLUE = (79, 168, 224, 255)
LIGHT = (159, 227, 255, 255)
WHITE = (234, 255, 255, 255)
STEEL = (190, 208, 226, 255)
GEM = (127, 224, 255, 255)


def ensure(p: Path):
    p.parent.mkdir(parents=True, exist_ok=True)


def save(img: Image.Image, path: Path):
    ensure(path)
    img.save(path)


def armor_layer(seed: int) -> Image.Image:
    """64x32 frost-themed armor layer sheet (fills the whole canvas)."""
    rnd = random.Random(seed)
    img = Image.new("RGBA", (64, 32), MID)
    px = img.load()
    for y in range(32):
        for x in range(64):
            # vertical frost gradient with icy noise
            t = y / 31.0
            base = tuple(int(MID[i] * (1 - t) + BLUE[i] * t) for i in range(3))
            n = rnd.random()
            if n > 0.93:
                c = LIGHT
            elif n > 0.80:
                c = tuple(int(base[i] * 0.8 + DARK[i] * 0.2) for i in range(3))
            else:
                c = base
            px[x, y] = (c[0], c[1], c[2], 255)
    d = ImageDraw.Draw(img)
    # frost chevrons / snow runes
    for y in range(1, 32, 4):
        for x in range(1, 64, 4):
            if (x + y) % 8 == 1:
                d.point((x, y), fill=WHITE)
            elif (x + y) % 8 == 5:
                d.point((x, y), fill=LIGHT)
    for _ in range(28):
        x = rnd.randrange(1, 62)
        y = rnd.randrange(1, 30)
        d.line((x, y, x + 1, y), fill=WHITE)
    return img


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
    atlas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    # blade tile (0,0): icy gradient with bright edge
    blade = Image.new("RGBA", (16, 16), BLUE)
    d = ImageDraw.Draw(blade)
    for y in range(16):
        c = tuple(int(LIGHT[i] * (y / 15) + WHITE[i] * (1 - y / 15)) for i in range(3))
        d.line((0, y, 15, y), fill=(c[0], c[1], c[2], 255))
    d.line((3, 0, 3, 15), fill=(255, 255, 255, 255))
    d.line((11, 0, 11, 15), fill=LIGHT)
    atlas.paste(blade, (0, 0))
    # guard tile (16,0)
    guard = Image.new("RGBA", (16, 16), STEEL)
    d = ImageDraw.Draw(guard)
    d.rectangle((0, 0, 15, 2), fill=WHITE)
    d.rectangle((0, 12, 15, 15), fill=DARK)
    d.line((0, 7, 15, 7), fill=LIGHT)
    atlas.paste(guard, (16, 0))
    # grip tile (0,16)
    grip = Image.new("RGBA", (16, 16), DARK)
    d = ImageDraw.Draw(grip)
    for y in range(0, 16, 4):
        d.line((0, y, 15, y + 2), fill=MID)
    d.line((0, 0, 0, 15), fill=(10, 24, 44, 255))
    atlas.paste(grip, (0, 16))
    # gem tile (16,16)
    gem = Image.new("RGBA", (16, 16), GEM)
    d = ImageDraw.Draw(gem)
    d.polygon([(8, 1), (14, 8), (8, 15), (2, 8)], fill=GEM, outline=WHITE)
    d.polygon([(8, 4), (11, 8), (8, 12), (5, 8)], fill=WHITE)
    atlas.paste(gem, (16, 16))
    save(atlas, BED / "textures" / "items" / "frostbound_sword_atlas.png")
    # also save individual textures for the Java 3D model
    out = JAVA / "dreamland" / "textures" / "item"
    save(blade, out / "frostbound_blade.png")
    save(guard, out / "frostbound_guard.png")
    save(grip, out / "frostbound_grip.png")
    save(gem, out / "frostbound_gem.png")


def face_uv(tile_xy, size=16):
    u, v = tile_xy
    return {"uv": [u, v], "uv_size": [size, size]}


def cube(origin, size, faces):
    return {"origin": origin, "size": size, "uv": faces}


def all_faces(tile_xy):
    f = face_uv(tile_xy)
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


def write_sword_geo():
    cubes = [
        cube([-1, 5.5, -0.5], [2, 10.5, 1], all_faces((0, 0))),
        cube([-4, 4, -1], [8, 1.5, 2], all_faces((16, 0))),
        cube([-0.75, 0, -0.75], [1.5, 4, 1.5], all_faces((0, 16))),
        cube([-1.5, -1.5, -1.5], [3, 1.5, 3], all_faces((16, 16))),
    ]
    geo = bedrock_geo("geometry.dreamland.frostbound_sword", 32, 32,
                      "frostbound_sword", cubes)
    save_json(BED / "models" / "entity" / "frostbound_sword.geo.json", geo)


def save_json(path: Path, data):
    ensure(path)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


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
# Icons (16x16 pixel art upscaled to 32x32)
# ---------------------------------------------------------------------------

def icon_base():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))


def draw_helmet():
    im = icon_base(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 1, 13, 11), radius=4, fill=MID, outline=DARK)
    d.rounded_rectangle((4, 3, 11, 8), radius=2, fill=BLUE)
    d.rectangle((5, 4, 6, 7), fill=LIGHT)
    d.polygon([(8, 0), (10, 4), (8, 3), (6, 4)], fill=WHITE)
    d.rectangle((2, 7, 4, 13), fill=MID, outline=DARK)
    d.rectangle((11, 7, 13, 13), fill=MID, outline=DARK)
    d.line((3, 8, 3, 12), fill=LIGHT)
    d.line((12, 8, 12, 12), fill=LIGHT)
    return im.resize((32, 32), Image.NEAREST)


def draw_chestplate():
    im = icon_base(); d = ImageDraw.Draw(im)
    d.polygon([(1, 2), (5, 1), (10, 1), (14, 2), (14, 6), (11, 6), (11, 15), (4, 15), (4, 6), (1, 6)],
              fill=MID, outline=DARK)
    d.polygon([(4, 3), (11, 3), (10, 12), (5, 12)], fill=BLUE)
    d.polygon([(8, 3), (10, 6), (8, 11), (6, 6)], fill=LIGHT)
    d.line((8, 4, 8, 11), fill=WHITE)
    d.line((2, 3, 2, 5), fill=LIGHT)
    d.line((13, 3, 13, 5), fill=LIGHT)
    return im.resize((32, 32), Image.NEAREST)


def draw_leggings():
    im = icon_base(); d = ImageDraw.Draw(im)
    d.rectangle((3, 1, 12, 5), fill=MID, outline=DARK)
    d.rectangle((3, 5, 7, 15), fill=MID, outline=DARK)
    d.rectangle((8, 5, 12, 15), fill=MID, outline=DARK)
    d.line((4, 3, 11, 3), fill=LIGHT)
    d.line((5, 6, 5, 14), fill=BLUE)
    d.line((10, 6, 10, 14), fill=BLUE)
    d.polygon([(6, 1), (8, 4), (10, 1)], fill=WHITE)
    return im.resize((32, 32), Image.NEAREST)


def draw_boots():
    im = icon_base(); d = ImageDraw.Draw(im)
    for x0 in (1, 9):
        d.rectangle((x0, 3, x0 + 4, 13), fill=MID, outline=DARK)
        d.rectangle((x0, 11, x0 + 5, 15), fill=MID, outline=DARK)
        d.line((x0 + 1, 2, x0 + 3, 2), fill=WHITE)
        d.line((x0 + 1, 4, x0 + 1, 11), fill=BLUE)
        d.line((x0, 12, x0 + 4, 12), fill=LIGHT)
    return im.resize((32, 32), Image.NEAREST)


def draw_sword_icon():
    im = icon_base(); d = ImageDraw.Draw(im)
    # blade diagonal from bottom-left guard to top-right tip
    d.polygon([(4, 10), (11, 1), (14, 1), (14, 4), (5, 13)], fill=LIGHT, outline=DARK)
    d.line((5, 10, 12, 2), fill=WHITE)
    d.line((4, 11, 13, 2), fill=BLUE)
    # guard
    d.polygon([(1, 9), (4, 8), (8, 12), (7, 15)], fill=STEEL, outline=DARK)
    # grip + pommel
    d.line((3, 12, 1, 14), fill=DARK)
    d.point((1, 14), fill=GEM)
    return im.resize((32, 32), Image.NEAREST)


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
# JSON patching: Bedrock item atlas/lang/manifest/mappings + Java item models
# ---------------------------------------------------------------------------

def patch_json(path: Path, fn):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    fn(data)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def patch_java_models():
    # 2D generated models for armor icons
    for piece in ("helmet", "chestplate", "leggings", "boots"):
        model = {
            "parent": "minecraft:item/generated",
            "textures": {"layer0": f"dreamland:item/frostbound_{piece}"},
        }
        save_json(JAVA / "dreamland" / "models" / "item" / f"frostbound_{piece}.json", model)

    # 3D Aurora Edge sword model (same cubes as the Bedrock geo, in Java model space)
    def cube3d(frm, to, tex):
        f = {"uv": [0, 0, 16, 16], "texture": f"#{tex}"}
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
        "elements": [
            cube3d([7.0, 7.0, 7.5], [9.0, 17.5, 8.5], "blade"),
            cube3d([4.0, 5.5, 7.0], [12.0, 7.0, 9.0], "guard"),
            cube3d([7.25, 1.5, 7.25], [8.75, 5.5, 8.75], "grip"),
            cube3d([6.5, 0.0, 6.5], [9.5, 1.5, 9.5], "gem"),
        ],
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

    # Java 1.21.4+ equipment asset: worn custom armor layers (same 64x32 sheets as Bedrock)
    equippable = {
        "layers": {
            "humanoid": [{"texture": "dreamland:frostbound"}],
            "humanoid_leggings": [{"texture": "dreamland:frostbound"}],
        }
    }
    save_json(JAVA / "dreamland" / "equippable" / "frostbound.json", equippable)

    # Wire CMD dispatch into vanilla diamond gear item definitions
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
    # item atlas
    atlas_path = BED / "textures" / "item_texture.json"

    def add_atlas(data):
        td = data.setdefault("texture_data", {})
        for name in ("frostbound_helmet", "frostbound_chestplate",
                     "frostbound_leggings", "frostbound_boots",
                     "frostbound_sword"):
            td[f"dreamland:{name}"] = {"textures": [f"textures/items/{name}"]}

    patch_json(atlas_path, add_atlas)

    # lang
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

    # Geyser mappings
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
    save(armor_layer(1), BED / "textures" / "models" / "armor" / "frostbound_layer_1.png")
    save(armor_layer(2), BED / "textures" / "models" / "armor" / "frostbound_layer_2.png")
    save(armor_layer(1), JAVA / "dreamland" / "textures" / "entity" / "equipment" / "humanoid" / "frostbound.png")
    save(armor_layer(2), JAVA / "dreamland" / "textures" / "entity" / "equipment" / "humanoid_leggings" / "frostbound.png")
    write_icons()
    patch_java_models()
    patch_bedrock()
    print("Seasonal assets generated.")


if __name__ == "__main__":
    main()
