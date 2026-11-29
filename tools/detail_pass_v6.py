from pathlib import Path
from PIL import Image, ImageDraw
import json, math, random, zipfile

ROOT = Path("dist/ULTRA_REALISM_128")
OUT = Path("dist/ULTRA_REALISM_128_BEDROCK_1.26.70.2.mcpack")
BLOCKS = ROOT / "textures" / "blocks"
SEED = 126706

STONE = {
    "stone", "cobblestone", "mossy_cobblestone", "sandstone",
    "end_stone", "netherrack", "obsidian", "bedrock", "gravel",
    "coal_ore", "iron_ore", "gold_ore", "diamond_ore", "emerald_ore",
    "redstone_ore", "lapis_ore", "copper_ore", "quartz_block",
    "glowstone", "moss_block", "clay"
}
WOOD = {"oak_planks", "log_oak", "log_oak_side", "bookshelf", "crafting_table_top"}
LEAVES = {"leaves_oak", "leaves_birch", "leaves_spruce"}
WATER = {"water_still", "water_flow", "glass"}

def clamp(v):
    return max(0, min(255, int(v)))

def add_microtexture(path, name):
    with Image.open(path) as src:
        im = src.convert("RGBA")
    px = im.load()
    rng = random.Random(SEED + sum(ord(c) for c in name))

    # Fine, low-amplitude grain. Alpha is preserved for foliage and glass.
    for y in range(128):
        for x in range(128):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            wave = 0
            if name in WOOD:
                wave = int(2.0 * math.sin((y if name != "log_oak" else x) * 0.55))
            n = rng.randint(-4, 4) + wave
            px[x, y] = (clamp(r+n), clamp(g+n), clamp(b+n), a)

    d = ImageDraw.Draw(im, "RGBA")

    if name in STONE:
        # Small mineral inclusions, restrained so the texture remains tileable.
        for _ in range(90):
            x, y = rng.randrange(128), rng.randrange(128)
            radius = rng.choice((0, 1, 1, 2))
            shade = rng.choice((18, 24, 238))
            alpha = rng.randrange(18, 46)
            d.ellipse((x-radius, y-radius, x+radius, y+radius),
                      fill=(shade, shade, shade, alpha))
        if "ore" in name:
            for _ in range(20):
                x, y = rng.randrange(4, 124), rng.randrange(4, 124)
                d.point((x, y), fill=(245, 236, 190, 100))

    if name in WOOD:
        for _ in range(18):
            y = rng.randrange(128)
            x0 = rng.randrange(0, 28)
            length = rng.randrange(28, 115)
            d.line((x0, y, min(127, x0+length), y+rng.choice((-1, 0, 1))),
                   fill=(230, 184, 124, 24), width=1)
        if name in {"oak_planks", "bookshelf", "crafting_table_top"}:
            for _ in range(3):
                x, y = rng.randrange(12, 116), rng.randrange(12, 116)
                d.ellipse((x-3, y-2, x+3, y+2),
                          outline=(55, 34, 20, 55), width=1)

    if name in LEAVES:
        for _ in range(130):
            x, y = rng.randrange(128), rng.randrange(128)
            if px[x, y][3] == 0:
                continue
            color = rng.choice(((170, 195, 105, 38), (20, 55, 24, 42)))
            d.rectangle((x, y, x+1, y+1), fill=color)

    if name in WATER:
        for y in range(5, 128, 12):
            offset = rng.randrange(0, 10)
            for x in range(offset, 128, 24):
                d.line((x, y, min(127, x+7), y),
                       fill=(205, 236, 245, 28), width=1)

    im.save(path, optimize=True)

def main():
    if not BLOCKS.is_dir():
        raise SystemExit("V6: texture directory missing; run base and V4 generators first.")
    files = sorted(BLOCKS.glob("*.png"))
    if len(files) < 40:
        raise SystemExit(f"V6 expected expanded texture set, found only {len(files)} PNGs.")
    for path in files:
        add_microtexture(path, path.stem)

    manifest_path = ROOT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["header"]["version"] = [6, 0, 0]
    manifest["header"]["description"] = (
        "ULTRA REALISM V6 - 128px textures with subtle deterministic microdetail"
    )
    for module in manifest["modules"]:
        module["version"] = [6, 0, 0]
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    atlas_path = ROOT / "textures" / "terrain_texture.json"
    atlas = json.loads(atlas_path.read_text(encoding="utf-8"))
    assert len(atlas["texture_data"]) == 45, "Expected 45 vanilla atlas entries"

    for key, entry in atlas["texture_data"].items():
        image_path = ROOT / (entry["textures"] + ".png")
        assert image_path.is_file(), f"{key}: missing {image_path}"
        with Image.open(image_path) as im:
            im.verify()
        with Image.open(image_path) as im:
            assert im.size == (128, 128), f"{key}: {im.size}"

    (ROOT / "README.md").write_text(
        """# ULTRA REALISM 128 — V6

Minecraft Bedrock target requested: 1.26.70.2
Texture resolution: 128×128; resource pack version: 6.0.0.
Includes 45 terrain atlas entries mapped to Mojang sample identifiers.
V6 adds a deterministic, subtle microdetail pass for mineral, wood,
foliage and water textures while preserving transparency and dimensions.

CI validates the pack structure, manifest, atlas references and PNGs.
The official atlas reference is Mojang bedrock-samples v1.26.60.5;
the exact 1.26.70.2 client still needs an in-game import/visual test.
This is a resource pack, not a shader or a PBR renderer.
""",
        encoding="utf-8",
    )

    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for p in ROOT.rglob("*"):
            if p.is_file():
                z.write(p, p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(OUT) as z:
        names = set(z.namelist())
        assert "manifest.json" in names and "textures/terrain_texture.json" in names
        packed_manifest = json.loads(z.read("manifest.json"))
        packed_atlas = json.loads(z.read("textures/terrain_texture.json"))
        assert packed_manifest["header"]["version"] == [6, 0, 0]
        assert len(packed_atlas["texture_data"]) == 45
        for entry in packed_atlas["texture_data"].values():
            assert entry["textures"] + ".png" in names
    print("V6_OK", OUT, OUT.stat().st_size, "bytes;", len(files),
          "textures micro-detailed; 45 atlas entries; 128x128 verified")

if __name__ == "__main__":
    main()
