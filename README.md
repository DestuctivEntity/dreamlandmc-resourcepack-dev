# DreamLand Textures DEV (DreamLandMC DEV Resource Pack)

DEV-only fork of the live **DreamLand Textures** resource pack. It carries DreamLand custom items,
mobs, colored portals, and a 7-track Spawn music playlist on top of vanilla textures, and is
published separately on GitHub Pages so DEV never changes the live pack. Visible Ores was removed
in 0.6 (2026-12-28) and the pack now rides on completely vanilla base textures.

## Identity

- Java `pack.mcmeta` description: `DreamLand Textures (DEV)`
- Bedrock manifest name: `DreamLand Textures (DEV)`
- Separate Bedrock header/module UUIDs and dev version, so Bedrock clients keep the DEV pack
  separate from the live pack they may have cached.

## Layer order

1. **Vanilla textures** - not included in the pack (clients use their own vanilla 16x textures).
2. **DreamLand custom content** on top:
   - Compass / clock fix for custom Multiverse dimensions (based on
     [ShaneBeee/CompassClockFix](https://github.com/ShaneBeee/CompassClockFix), MIT - see
     `LICENSE-CompassClockFix`). The server-side `DreamLandCompassFix` plugin sends the
     corrected default-spawn packet for custom worlds.
   - Custom items: Charred Rotten Flesh, 3D Mjolnir, Triple Shot Bow (with pulling frames),
     Wild Boss Spawn Egg, Frostbound armor set + Aurora Edge.
   - DreamLand logo banner font (`dreamland:banner`, used by `DreamLandTab`).
   - Phantom eyes overlay, Infected luck icon, custom `en_us` names.
   - Spawn ambient music (`dreamland.music.spawn1`-`spawn7`, 8 Bit Universe tracks, Ogg Vorbis
     stereo 44.1 kHz re-encoded at quality 1 / ~75 kbps on 2026-12-27 to shrink the pack):
     1. Smells Like Teen Spirit (293s), 2. Chop Suey (206s), 3. Say Something (224s),
     4. Counting Stars (256s), 5. XO Tour Llif3 (188s), 6. Evil Morty's Theme (147s),
     7. Pumped Up Kicks (233s).
   - Five animated Spawn portal textures (`dreamland:portal_emerald`, `iron`, `diamond`,
     `redstone`, `gold`), palette-swapped from the vanilla nether portal to match their block
     frames.

The Spawn music events live in `assets/dreamland/sounds.json` (not `assets/minecraft/sounds.json`)
so ResourcePackManager converts them to Bedrock. Nexo-generated content is no longer duplicated in
this pack: ResourcePackManager merges Nexo's own `plugins/Nexo/pack/pack.zip`. Custom mob models
now live in FreeMinecraftModels (`plugins/FreeMinecraftModels/models/dreamland/`), not in this pack.

**Removed from the pack:** Visible Ores 2.14 (removed 2026-12-28: 18 ore blockstates, 18 ore
models + `base_ore.json`, 238 OptiFine emissive/CTM files, 46 ore/emissive textures, and 21
Bedrock ore texture overrides; the pack now uses completely vanilla base textures), plus Prime's
HD Textures 32x base (reverted to vanilla textures; the
2026-12-27 trim removed 3,415 Java files: block/item/entity/GUI textures, the title-screen
panorama, OptiFine glass/grass/dirt CTM, Prime blockstates/models, LambdaBetterGrass assets and
splash texts; and 1,013 Bedrock block/item texture overrides), plus The Offspring ("The Kids
Aren't Alright") and Lady GaGa ("Just Dance") music tracks. **Re-covered is not included.**

## Delivery (DEV, 0.6)

DEV uses **ResourcePackManager (RSPM)** as the single Java + Bedrock pack source. This repository's
`pack.zip` is copied to `plugins/ResourcePackManager/mixer/DreamLand.zip`; RSPM merges it with
Nexo, EliteMobs, FreeMinecraftModels and BetterStructures packs, rebuilds automatically, serves
the Java pack, and converts the merged Java pack into the Bedrock pack (`bedrockConvertSounds:
true`). DEV `server.properties` no longer forces the GitHub Pages pack, and DEV Geyser's
`resource-pack-urls` is empty; the old `dreamland_items.json`, `dreamland-bedrock.jar` and
CDN-served `DreamLandMC_Bedrock_DEV.zip` are disabled/retired on DEV.

## Build

```powershell
python build_pack.py
```

This creates `pack.zip` in the repository root (SHA-1 printed). Copy it over
`plugins/ResourcePackManager/mixer/DreamLand.zip` on DEV and run `/rspm reload` (restart once
after item/entity/sound changes so Geyser refreshes mappings/entities/locales). GitHub Pages is
no longer in the DEV delivery path.

## Legacy Bedrock pack source (retired on DEV)

`bedrock/` is the old hand-built Bedrock pack source, kept for reference/backup only. It is no
longer served on DEV: RSPM converts the merged Java pack instead. Visible Ores and the animated
portal entity overrides were dropped; custom mob models moved to FreeMinecraftModels, which
exports them for Java and Bedrock through RSPM's Geyser extension. `build_bedrock_pack.py` still
builds `DreamLandMC_Bedrock_DEV.mcpack` if the legacy source is ever needed.

## Credits

- **CompassClockFix** - ShaneBeee (MIT), see `LICENSE-CompassClockFix`.
- DreamLandMC custom items, models, portals, sounds and Bedrock port - DreamLandMC.
- Spawn music - 8 Bit Universe covers.
