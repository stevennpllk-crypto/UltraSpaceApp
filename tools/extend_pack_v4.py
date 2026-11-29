from pathlib import Path
from PIL import Image, ImageDraw
import json, random, zipfile

ROOT=Path("dist/ULTRA_REALISM_128")
OUT=Path("dist/ULTRA_REALISM_128_BEDROCK_1.26.70.2.mcpack")
BLOCKS=ROOT/"textures"/"blocks"
S=128
rng=random.Random(126704)

def noise_texture(base, spread, seed, count=250, palette=()):
    r=random.Random(seed)
    im=Image.new("RGBA",(S,S),(*base,255))
    px=im.load()
    for y in range(S):
        for x in range(S):
            n=r.randint(-spread,spread)
            px[x,y]=tuple(max(0,min(255,c+n)) for c in base)+(255,)
    if palette:
        d=ImageDraw.Draw(im)
        for _ in range(count):
            x,y=r.randrange(S),r.randrange(S)
            c=(*r.choice(palette),255)
            d.rectangle((x,y,x+r.randint(1,2),y+r.randint(1,2)),fill=c)
    return im

def save(name,im):
    im.save(BLOCKS/(name+".png"),optimize=True)

# Ores: mineral flecks embedded in a consistent stone matrix.
ore_specs={
 "coal_ore":((42,43,43),[(28,28,29),(17,18,19)]),
 "iron_ore":((177,133,91),[(223,177,123),(120,91,68)]),
 "gold_ore":((190,158,64),[(244,207,71),(131,102,36)]),
 "diamond_ore":((73,157,157),[(115,232,220),(37,105,119)]),
 "emerald_ore":((65,137,79),[(108,205,111),(28,91,52)]),
 "redstone_ore":((133,59,54),[(210,76,62),(81,31,36)]),
 "lapis_ore":((59,92,153),[(91,136,219),(34,57,111)]),
 "copper_ore":((151,103,72),[(204,132,83),(88,70,57)])
}
for i,(name,(base,colors)) in enumerate(ore_specs.items()):
    im=noise_texture((112,113,108),15,200+i,500,[(91,93,91),(145,146,139)])
    d=ImageDraw.Draw(im)
    r=random.Random(400+i)
    for _ in range(16):
        x,y=r.randrange(5,119),r.randrange(5,119)
        color=(*r.choice(colors),255)
        d.polygon([(x-4,y-2),(x-1,y-5),(x+4,y-3),(x+5,y+2),(x+1,y+5),(x-4,y+3)],fill=color)
        d.point((x,y),fill=(245,226,178,255))
    save(name,im)

# Additional construction, cave and decorative surfaces.
for name,base,colors in [
 ("end_stone",(207,204,153),[(230,225,178),(173,170,126)]),
 ("glowstone",(177,133,69),[(245,210,120),(116,78,39),(220,168,83)]),
 ("moss_block",(77,104,54),[(108,137,69),(48,79,41)]),
 ("mossy_cobblestone",(91,111,70),[(126,137,83),(62,81,56)]),
 ("quartz_block",(225,221,211),[(245,241,231),(194,188,178)]),
 ("glass",(169,207,215),[(216,238,239),(127,179,192)]),
 ("bookshelf",(125,82,49),[(159,111,66),(85,55,36)]),
 ("pumpkin_side",(194,112,36),[(225,153,54),(133,70,25)]),
 ("cactus_side",(49,111,48),[(87,151,68),(29,82,39)]),
 ("hay_block_side",(190,157,66),[(220,190,93),(147,116,43)])
]:
    im=noise_texture(base,9,500+len(name),450,colors)
    d=ImageDraw.Draw(im)
    if name=="glass":
        d.rectangle((5,5,122,122),outline=(224,244,245,230),width=3)
        d.line((12,15,46,15),fill=(245,252,252,230),width=3)
    elif name in ("pumpkin_side","cactus_side"):
        for x in (30,64,98):
            d.line((x,0,x,127),fill=(*colors[0],255),width=2)
    elif name=="bookshelf":
        for y in (0,42,85):
            d.line((0,y,127,y),fill=(69,43,29,255),width=4)
        for x in (17,42,72,103):
            d.rectangle((x,5,x+9,38),fill=(112,45,36,255))
    elif name=="hay_block_side":
        for y in range(8,128,14):
            d.line((0,y,127,y+3),fill=(125,94,39,255),width=2)
    save(name,im)

# A clean, high-contrast crafting table top.
top=noise_texture((139,94,54),8,710,100,[(160,113,68),(111,71,42)])
d=ImageDraw.Draw(top)
d.rectangle((5,5,122,122),outline=(76,49,31,255),width=5)
d.rectangle((16,16,111,111),outline=(190,145,91,255),width=3)
d.line((16,16,111,111),fill=(105,67,39,255),width=2)
d.line((111,16,16,111),fill=(105,67,39,255),width=2)
save("crafting_table_top",top)

# Extend atlas using the same paths as the original V3 pack.
atlas_path=ROOT/"textures"/"terrain_texture.json"
atlas=json.loads(atlas_path.read_text(encoding="utf-8"))
new_keys={
 "coal_ore":"coal_ore","iron_ore":"iron_ore","gold_ore":"gold_ore",
 "diamond_ore":"diamond_ore","emerald_ore":"emerald_ore","redstone_ore":"redstone_ore",
 "lapis_ore":"lapis_ore","copper_ore":"copper_ore","end_stone":"end_stone",
 "glowstone":"glowstone","moss_block":"moss_block","mossy_cobblestone":"mossy_cobblestone",
 "quartz_block":"quartz_block","glass":"glass","bookshelf":"bookshelf",
 "pumpkin_side":"pumpkin_side","cactus_side":"cactus_side","hay_block_side":"hay_block_side",
 "crafting_table_top":"crafting_table_top"
}
for key,file in new_keys.items():
    atlas["texture_data"][key]={"textures":"textures/blocks/"+file}
atlas_path.write_text(json.dumps(atlas,indent=2),encoding="utf-8")

# Update pack documentation and version metadata.
manifest_path=ROOT/"manifest.json"
manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
manifest["header"]["version"]=[4,0,0]
manifest["header"]["description"]="ULTRA REALISM V4 - expanded nature, ores, caves and building textures"
for module in manifest["modules"]:
    module["version"]=[4,0,0]
manifest_path.write_text(json.dumps(manifest,indent=2),encoding="utf-8")
(ROOT/"README.md").write_text("""# ULTRA REALISM 128 — V4

Target family: Minecraft Bedrock 1.26.70.x (requested client 1.26.70.2)
Texture source resolution: 128×128
Pack version: 4.0.0

V4 adds ore textures, End and Nether materials, glass, glowstone, mossy blocks, bookshelf, pumpkin, cactus, hay and crafting-table detail to the V3 set.

Import the generated MCpack into Minecraft, then activate it under Global Resources or the target world's Resource Packs.

Automated validation checks manifest and atlas JSON, archive layout, texture references, PNG decoding and 128×128 dimensions. It does not launch Minecraft or guarantee that every atlas key overrides the exact vanilla texture in the requested client. This is a resource pack, not a shader.
""",encoding="utf-8")

# Rebuild archive with the manifest at archive root.
if OUT.exists(): OUT.unlink()
with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as z:
    for p in ROOT.rglob("*"):
        if p.is_file(): z.write(p,p.relative_to(ROOT).as_posix())

with zipfile.ZipFile(OUT) as z:
    names=set(z.namelist())
    m=json.loads(z.read("manifest.json"))
    a=json.loads(z.read("textures/terrain_texture.json"))
    assert m["header"]["version"]==[4,0,0]
    assert m["header"]["min_engine_version"]==[1,26,70]
    assert len(a["texture_data"])==45, len(a["texture_data"])
    for entry in a["texture_data"].values():
        file=entry["textures"]+".png"
        assert file in names, file
        with Image.open(ROOT/file) as im:
            im.verify()
        with Image.open(ROOT/file) as im:
            assert im.size==(128,128),(file,im.size)
print("V4_OK",OUT,OUT.stat().st_size,"bytes",len(a["texture_data"]),"atlas entries; all referenced PNGs decode at 128x128")
