# DreamLand Textures DEV (DreamLandMC DEV Resource Pack)

DEV-only fork of the live **DreamLand Textures** resource pack. It mirrors the live pack content
(Prime's HD 32x base + Visible Ores + DreamLand custom items, mobs, colored portals, and Spawn
music) and is published separately on GitHub Pages so DEV never changes the live pack.

## Identity

- Java `pack.mcmeta` description: `DreamLand Textures (DEV)`
- Bedrock manifest name: `DreamLand Textures (DEV)`
- Separate Bedrock header/module UUIDs and dev version, so Bedrock clients keep the DEV pack
  separate from the live pack they may have cached.

## Layer order

1. **DreamLand Textures base** - Prime's HD Textures (32x) by Prime (1.21.10 build).
2. **Visible Ores 2.14** layered over the base, upscaled 2x to 32x with a palette-preserving
   Scale2x/EPX pass.
3. **DreamLand custom content** on top:
   - Compass / clock fix for custom Multiverse dimensions (based on
     [ShaneBeee/CompassClockFix](https://github.com/ShaneBeee/CompassClockFix), MIT - see
     `LICENSE-CompassClockFix`). The server-side `DreamLandCompassFix` plugin sends the
     corrected default-spawn packet for custom worlds.
   - Custom items: Charred Rotten Flesh, 3D Mjolnir, Triple Shot Bow (with pulling frames),
     Wild Boss Spawn Egg, Frostbound armor set + Aurora Edge.
   - DreamLand logo banner font (`dreamland:banner`, used by `DreamLandTab`).
   - Phantom eyes overlay, Infected luck icon, custom `en_us` names.
   - Spawn ambient music (`dreamland.music.spawn1`-`spawn3`).
   - Five animated Spawn portal textures (`dreamland:portal_emerald`, `iron`, `diamond`,
     `redstone`, `gold`), palette-swapped from the vanilla nether portal to match their block
     frames.
   - BetterModel custom mob models/textures under `assets/bettermodel/`.

**Re-covered is not included.**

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
- Prime's HD 32x block and item textures mapped to Bedrock texture paths (770 block + 270 item
  overrides), with the upscaled Visible Ores ore textures layered on top.
- DreamLand custom item icons, Frostbound/Mjolnir attachables, and the six custom mob models/animations.
- Five animated custom portal entities (`dreamland:portal_emerald`, etc.) using the same
  160x160 portal frames as live.
- Spawn ambient music definitions (`sound_definitions.json`) and `sounds/music/spawn_music_*.ogg`.

Build it with:

```powershell
python build_bedrock_pack.py
```

This produces `DreamLandMC_Bedrock_DEV.mcpack`, deployed to the DEV Geyser
`plugins/Geyser-Spigot/packs/` folder. Geyser item mappings live in `bedrock-mappings.json`
(deployed as `plugins/Geyser-Spigot/custom_mappings/dreamland_items.json`), and the Geyser
extension `DreamLandGeyserExtension.jar` (built from `tools/DreamLandGeyserExtension`) is deployed
as `plugins/Geyser-Spigot/extensions/dreamland-bedrock.jar`.

Java-only assets (OptiFine configs, Java blockstates/models, GUI sprites, individual particles,
entity textures, and Re-covered) are intentionally not part of the Bedrock port.

## Credits

- **Prime's HD Textures (32x)** - Prime. Base of the DreamLand Textures pack.
- **Visible Ores 2.14** - original Visible Ores pack author; 16x textures upscaled to 32x for this pack.
- **Re-covered** - not included.
- **CompassClockFix** - ShaneBeee (MIT), see `LICENSE-CompassClockFix`.
- DreamLandMC custom items, models, portals, sounds and Bedrock port - DreamLandMC.
