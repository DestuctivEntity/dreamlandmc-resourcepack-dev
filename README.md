# DreamLand Textures DEV (DreamLandMC DEV Resource Pack)

DEV-only fork of the live **DreamLand Textures** resource pack. It mirrors the live pack content
(Visible Ores 2.14 + DreamLand custom items, mobs, colored portals, and a 7-track Spawn music
playlist) on top of vanilla textures, and is published separately on GitHub Pages so DEV never
changes the live pack.

## Identity

- Java `pack.mcmeta` description: `DreamLand Textures (DEV)`
- Bedrock manifest name: `DreamLand Textures (DEV)`
- Separate Bedrock header/module UUIDs and dev version, so Bedrock clients keep the DEV pack
  separate from the live pack they may have cached.

## Layer order

1. **Vanilla textures** - not included in the pack (clients use their own vanilla 16x textures).
2. **Visible Ores 2.14** - 16x textures (base ores, emissive masks and CTM frames) edge-aware 2x
   upscaled to 32x with a palette-preserving Scale2x/EPX pass. Includes the upscaled ore textures
   plus the blockstate/model/OptiFine (CTM + emissive) files for the 18 vanilla ore block types.
3. **DreamLand custom content** on top:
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
   - BetterModel custom mob models/textures under `assets/bettermodel/`.

**Removed from the pack:** Prime's HD Textures 32x base (reverted to vanilla textures; the
2026-12-27 trim removed 3,415 Java files: block/item/entity/GUI textures, the title-screen
panorama, OptiFine glass/grass/dirt CTM, Prime blockstates/models, LambdaBetterGrass assets and
splash texts; and 1,013 Bedrock block/item texture overrides), plus The Offspring ("The Kids
Aren't Alright") and Lady GaGa ("Just Dance") music tracks. **Re-covered is not included.**

## Java forced pack (DEV)

DEV Java clients are forced to download the DEV pack:

```properties
resource-pack=https://destuctiventity.github.io/dreamlandmc-resourcepack-dev/pack.zip
resource-pack-prompt=DreamLand Textures (DEV)
resource-pack-sha1=<sha1>
require-resource-pack=true
```

## Build

```powershell
python build_pack.py
```

This creates `pack.zip` in the repository root and prints its SHA-1 for DEV
`server.properties` (and `server.properties.example`). Publish `pack.zip` to this repository's
GitHub Pages `main` branch before updating the SHA on DEV. Do not copy the DEV URL or SHA to LIVE.

## Bedrock pack (DEV)

`bedrock/` is the Bedrock Edition resource pack source:
- Visible Ores 2.14 upscaled 32x ore textures mapped to Bedrock block paths (21 ore textures
  overlaid on vanilla blocks).
- DreamLand custom item icons, Frostbound/Mjolnir attachables, and the six custom mob models/animations.
- Five animated custom portal entities (`dreamland:portal_emerald`, etc.) using the same
  160x160 portal frames as live.
- Spawn ambient music definitions (`sound_definitions.json`) and `sounds/music/spawn_music_*.ogg`
  (7 tracks: `dreamland.music.spawn1`-`spawn7`).

Build it with:

```powershell
python build_bedrock_pack.py
```

This produces `DreamLandMC_Bedrock_DEV.mcpack`. Geyser serves the DEV pack from the committed
`DreamLandMC_Bedrock_DEV.zip` via `plugins/Geyser-Spigot/config.yml` `resource-pack-urls` (a
commit-pinned raw.githubusercontent.com URL; update the commit hash there after pushing). Geyser
item mappings live in `bedrock-mappings.json` (deployed as
`plugins/Geyser-Spigot/custom_mappings/dreamland_items.json`), and the Geyser extension
`DreamLandGeyserExtension.jar` (built from `tools/DreamLandGeyserExtension`) is deployed as
`plugins/Geyser-Spigot/extensions/dreamland-bedrock.jar`.

Java-only assets (OptiFine configs, Java blockstates/models, GUI sprites, individual particles,
entity textures, and Re-covered) are intentionally not part of the Bedrock port.

## Credits

- **Visible Ores 2.14** - original Visible Ores pack author; 16x textures upscaled to 32x for this pack.
- **CompassClockFix** - ShaneBeee (MIT), see `LICENSE-CompassClockFix`.
- DreamLandMC custom items, models, portals, sounds and Bedrock port - DreamLandMC.
- Spawn music - 8 Bit Universe covers.
