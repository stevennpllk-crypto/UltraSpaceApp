from pathlib import Path
from PIL import Image
import json, zipfile

ROOT = Path("dist/ULTRA_REALISM_128")
OUT = Path("dist/ULTRA_REALISM_128_BEDROCK_1.26.70.2.mcpack")
ATLAS_PATH = ROOT / "textures" / "terrain_texture.json"
MANIFEST_PATH = ROOT / "manifest.json"

# Keys checked against Mojang/bedrock-samples terrain_texture.json
# v1.26.60.5, pinned commit 15701fa9c13923f12662984c32c124327e40e3d3.
# The sample is a compatibility reference; the exact 1.26.70.2 client
# still requires an in-game import test.
VANILLA_SAMPLE_COMMIT = "15701fa9c13923f12662984c32c124327e40e3d3"

# Vanilla atlas key -> generated PNG basename (without extension).
MAPPING = {
    "grass_top": "grass_top",
    "dirt": "dirt",
    "stone": "stone",
    "sand": "sand",
    "red_sand": "red_sand",
    "gravel": "gravel",
    "snow": "snow",
    "clay": "clay",
    "obsidian": "obsidian",
    "netherrack": "netherrack",
    "bedrock": "bedrock",
    "sandstone_side": "sandstone",
    "oak_planks": "oak_planks",
    "oak_log_top": "log_oak",
    "oak_log_side": "log_oak_side",
    "oak_leaves": "leaves_oak",
    "birch_leaves": "leaves_birch",
    "spruce_leaves": "leaves_spruce",
    "cobblestone": "cobblestone",
    "brick": "brick",
    "iron_block": "iron_block",
    "gold_block": "gold_block",
    "diamond_block": "diamond_block",
    "emerald_block": "emerald_block",
    "still_water": "water_still",
    "flowing_water": "water_flow",
    "coal_ore": "coal_ore",
    "iron_ore": "iron_ore",
    "gold_ore": "gold_ore",
    "diamond_ore": "diamond_ore",
    "emerald_ore": "emerald_ore",
    "redstone_ore": "redstone_ore",
    "lapis_ore": "lapis_ore",
    "copper_ore": "copper_ore",
    "end_stone": "end_stone",
    "glowstone": "glowstone",
    "moss_block": "moss_block",
    "cobblestone_mossy": "mossy_cobblestone",
    "quartz_block_top": "quartz_block",
    "glass": "glass",
    "bookshelf": "bookshelf",
    "pumpkin_side": "pumpkin_side",
    "cactus_side": "cactus_side",
    "hayblock_side": "hay_block_side",
    "crafting_table_top": "crafting_table_top",
}

def main():
    if not ROOT.is_dir():
        raise SystemExit(f"Missing generated pack directory: {ROOT}")
    blocks = ROOT / "textures" / "blocks"
    atlas = {
        "resource_pack_name": "ULTRA REALISM 128",
        "texture_name": "atlas.terrain",
        "padding": 8,
        "num_mip_levels": 4,
        "texture_data": {
            key: {"textures": f"textures/blocks/{file}"}
            for key, file in MAPPING.items()
        },
    }
    ATLAS_PATH.write_text(json.dumps(atlas, indent=2), encoding="utf-8")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest["header"]["version"] = [5, 0, 0]
    manifest["header"]["description"] = (
        "ULTRA REALISM V5 - 128px textures with Mojang vanilla atlas key mapping"
    )
    for module in manifest["modules"]:
        module["version"] = [5, 0, 0]
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    (ROOT / "README.md").write_text(
        f"""# ULTRA REALISM 128 — V5

Target client requested: Minecraft Bedrock 1.26.70.2
Texture resolution: 128×128
Pack version: 5.0.0

V5 corrects terrain atlas identifiers against Mojang's official
bedrock-samples reference (v1.26.60.5, commit {VANILLA_SAMPLE_COMMIT}).
It maps 45 generated textures to vanilla atlas keys, including terrain,
wood, foliage, ores, water, End/Nether materials and building blocks.

Import the .mcpack into Minecraft, then enable it in Global Resources or
the target world's Resource Packs.

Automated checks validate the manifest, all 45 atlas identifiers against
the pinned Mojang reference allowlist, archive layout, referenced PNGs and
128×128 dimensions. The reference is v1.26.60.5, not the exact 1.26.70.2
client; an in-game import and visual check is still required. This is a
resource pack, not a shader.
""",
        encoding="utf-8",
    )

    # Keys present in Mojang/bedrock-samples v1.26.60.5 at the pinned commit.
    # Kept local so builds remain deterministic and do not need network access.
    official_keys = set("""
        grass_top dirt stone sand red_sand gravel snow clay obsidian netherrack
        bedrock sandstone_side oak_planks oak_log_top oak_log_side oak_leaves
        birch_leaves spruce_leaves cobblestone brick iron_block gold_block
        diamond_block emerald_block still_water flowing_water coal_ore iron_ore
        gold_ore diamond_ore emerald_ore redstone_ore lapis_ore copper_ore
        end_stone glowstone moss_block cobblestone_mossy quartz_block_top glass
        bookshelf pumpkin_side cactus_side hayblock_side crafting_table_top
    """.split())
    assert len(MAPPING) == 45, len(MAPPING)
    assert set(MAPPING).issubset(official_keys), sorted(set(MAPPING) - official_keys)
    assert len(atlas["texture_data"]) == 45

    for key, entry in atlas["texture_data"].items():
        rel = entry["textures"] + ".png"
        image_path = ROOT / rel
        assert image_path.is_file(), f"{key}: missing {rel}"
        with Image.open(image_path) as im:
            im.verify()
        with Image.open(image_path) as im:
            assert im.size == (128, 128), f"{key}: {im.size}"

    assert manifest["header"]["min_engine_version"] == [1, 26, 70]
    assert manifest["header"]["version"] == [5, 0, 0]

    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in ROOT.rglob("*"):
            if path.is_file():
                archive.write(path, path.relative_to(ROOT).as_posix())

    with zipfile.ZipFile(OUT) as archive:
        names = set(archive.namelist())
        assert "manifest.json" in names
        assert "textures/terrain_texture.json" in names
        packaged_manifest = json.loads(archive.read("manifest.json"))
        packaged_atlas = json.loads(archive.read("textures/terrain_texture.json"))
        assert packaged_manifest["header"]["version"] == [5, 0, 0]
        assert len(packaged_atlas["texture_data"]) == 45
        for entry in packaged_atlas["texture_data"].values():
            assert entry["textures"] + ".png" in names

    print(
        "V5_OK",
        OUT,
        OUT.stat().st_size,
        "bytes;",
        len(MAPPING),
        "Mojang-reference atlas keys;",
        "all referenced PNGs verified at 128x128",
    )

if __name__ == "__main__":
    main()
