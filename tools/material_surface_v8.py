from pathlib import Path
from PIL import Image, ImageDraw
import json, random

ROOT = Path("dist/ULTRA_REALISM_128")
BLOCKS = ROOT / "textures" / "blocks"
SIZE = 128
SAFE = 14
SEED = 126708

STONE = {"stone","cobblestone","mossy_cobblestone","sandstone","end_stone",
         "netherrack","obsidian","bedrock","gravel","coal_ore","iron_ore",
         "gold_ore","diamond_ore","emerald_ore","redstone_ore","lapis_ore",
         "copper_ore","quartz_block","glowstone","moss_block","clay"}
WOOD = {"oak_planks","log_oak","log_oak_side","bookshelf","crafting_table_top"}
FOLIAGE = {"leaves_oak","leaves_birch","leaves_spruce","grass_top"}
GRANULAR = {"sand","red_sand","gravel","snow"}
TRANSLUCENT = {"glass","water_still","water_flow"}

def main():
    atlas_path = ROOT / "textures" / "terrain_texture.json"
    atlas = json.loads(atlas_path.read_text(encoding="utf-8"))
    entries = atlas["texture_data"]
    names = sorted({Path(v["textures"]).name for v in entries.values()})
    if len(names) != 45:
        raise SystemExit(f"V8 expected 45 unique atlas textures, got {len(names)}")

    changed = 0
    for filename in names:
        path = ROOT / "textures" / (next(v["textures"] for v in entries.values()
                                            if Path(v["textures"]).name == filename) + ".png")
        if not path.is_file():
            raise SystemExit(f"V8 missing {path}")
        name = path.stem
        with Image.open(path) as src:
            im = src.convert("RGBA")
        if im.size != (SIZE, SIZE):
            raise SystemExit(f"V8 wrong dimensions for {path}: {im.size}")
        px = im.load()
        rng = random.Random(SEED + sum(ord(c) for c in name))
        draw = ImageDraw.Draw(im, "RGBA")

        # Restrict new marks to the interior; V7 subsequently reconciles all edges.
        lo, hi = SAFE, SIZE - SAFE - 1
        if name in STONE:
            for _ in range(115):
                x, y = rng.randint(lo, hi), rng.randint(lo, hi)
                if px[x, y][3] == 0: continue
                v = rng.choice((12, 18, 232, 240))
                a = rng.randint(12, 30)
                r = rng.choice((0, 1))
                draw.ellipse((x-r, y-r, x+r, y+r), fill=(v, v, v, a))
        elif name in WOOD:
            for _ in range(26):
                y = rng.randint(lo, hi)
                x = rng.randint(lo, hi - 20)
                length = rng.randint(8, min(38, hi-x))
                color = rng.choice(((245,196,132,22),(48,29,17,24)))
                draw.line((x,y,x+length,y+rng.choice((-1,0,1))), fill=color, width=1)
            if name in {"oak_planks","crafting_table_top"}:
                for _ in range(2):
                    x,y=rng.randint(lo+5,hi-5),rng.randint(lo+5,hi-5)
                    draw.arc((x-3,y-2,x+3,y+2),0,300,fill=(65,39,22,38),width=1)
        elif name in FOLIAGE:
            for _ in range(95):
                x,y=rng.randint(lo,hi),rng.randint(lo,hi)
                if px[x,y][3] == 0: continue
                col=rng.choice(((183,207,112,34),(18,58,27,36),(115,157,72,28)))
                draw.rectangle((x,y,x+1,y+1),fill=col)
        elif name in GRANULAR:
            for _ in range(170):
                x,y=rng.randint(lo,hi),rng.randint(lo,hi)
                if px[x,y][3] == 0: continue
                v=rng.choice((20,235))
                draw.point((x,y),fill=(v,v,v,rng.randint(12,28)))
        elif name in TRANSLUCENT:
            for _ in range(7):
                y=rng.randint(lo,hi)
                x=rng.randint(lo,hi-12)
                draw.line((x,y,x+rng.randint(3,12),y),fill=(225,245,249,24),width=1)
        elif name in {"iron_block","gold_block","diamond_block","emerald_block"}:
            y=rng.randint(lo,hi)
            draw.line((lo,y,hi,y),fill=(255,255,255,18),width=1)

        im.save(path, optimize=True)
        changed += 1

    manifest_path = ROOT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["header"]["version"] = [8,0,0]
    manifest["header"]["description"] = "ULTRA REALISM V8 - layered material surface detail, 128px"
    for module in manifest["modules"]:
        module["version"] = [8,0,0]
    manifest_path.write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    (ROOT / "README.md").write_text("""# ULTRA REALISM 128 — V8

Requested Minecraft Bedrock client: 1.26.70.2
Resolution: 128×128; resource pack version: 8.0.0.
Contains 45 atlas textures mapped to the pinned Mojang bedrock-samples
v1.26.60.5 reference identifiers.

V8 adds restrained, deterministic surface variation by material family:
stone/mineral pitting, wood grain, foliage variation, granular highlights,
and subtle translucent-surface highlights. New marks are kept away from
the outer 14-pixel border; the following V7 edge pass reconciles repeating
edges. This is texture artwork only, not a shader, dynamic lighting or PBR.

CI checks the manifest, atlas references, PNG decoding, dimensions and
edge continuity. The vanilla identifier reference is v1.26.60.5 rather
than the exact 1.26.70.2 client. Import and visual testing in Minecraft
1.26.70.2 is still required.
""",encoding="utf-8")
    print("V8_SURFACE_OK",changed,"unique atlas textures enhanced; 128x128 and alpha retained")

if __name__ == "__main__":
    main()
