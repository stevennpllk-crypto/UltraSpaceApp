from pathlib import Path
from PIL import Image, ImageDraw
import random, math, json, uuid, zipfile, shutil

ROOT=Path("dist/ULTRA_REALISM_128")
OUT=Path("dist/ULTRA_REALISM_128_BEDROCK_1.26.70.2.mcpack")
S=128
rng=random.Random(126703)
if ROOT.exists(): shutil.rmtree(ROOT)
(ROOT/"textures"/"blocks").mkdir(parents=True)

def make(base,spread,seed,count=400,colors=()):
    r=random.Random(seed); im=Image.new("RGBA",(S,S),(*base,255)); px=im.load()
    for y in range(S):
        for x in range(S):
            wave=4*(math.sin(2*math.pi*x/S*3)+math.sin(2*math.pi*y/S*4))/2
            n=r.randint(-spread,spread)+int(wave)
            px[x,y]=tuple(max(0,min(255,c+n)) for c in base)+(255,)
    if colors:
        d=ImageDraw.Draw(im)
        for _ in range(count):
            x,y=r.randrange(S),r.randrange(S)
            d.rectangle((x,y,x+r.randint(0,2),y+r.randint(0,2)),fill=(*r.choice(colors),255))
    return im

def save(name,im):
    im.save(ROOT/"textures"/"blocks"/(name+".png"),optimize=True)

materials={
"grass_top":((78,116,48),18,1,1000,[(48,82,32),(105,139,58),(135,153,76)]),
"dirt":((111,78,50),22,2,700,[(76,54,38),(143,105,69),(160,121,80)]),
"stone":((112,113,108),16,3,450,[(145,146,139),(91,93,91),(126,127,121)]),
"sand":((205,190,137),12,4,700,[(225,210,159),(181,163,113),(237,222,174)]),
"red_sand":((174,104,61),14,5,650,[(198,128,77),(143,77,49)]),
"gravel":((126,121,109),20,6,1100,[(83,84,80),(158,151,134),(183,175,155)]),
"snow":((225,235,239),9,7,350,[(245,249,249),(204,222,229)]),
"clay":((151,158,157),10,8,400,[(171,178,176),(127,137,139)]),
"obsidian":((38,31,57),12,9,220,[(71,57,93),(23,20,38),(91,74,112)]),
"netherrack":((111,48,45),18,10,650,[(142,62,54),(79,34,38),(163,76,60)]),
"bedrock":((58,59,61),25,11,500,[(92,91,88),(35,37,40)]),
"sandstone":((190,166,113),10,12,260,[(218,194,139),(160,137,94)]),
"iron_block":((177,181,180),8,13,180,[(207,210,207),(145,151,151)]),
"gold_block":((214,174,42),9,14,180,[(242,209,77),(168,128,24)]),
"diamond_block":((53,185,180),10,15,200,[(103,226,213),(29,136,145)]),
"emerald_block":((43,150,85),10,16,200,[(83,194,112),(24,111,62)])
}
for name,(base,spread,seed,count,colors) in materials.items():
    save(name,make(base,spread,seed,count,colors))

# Plank boards with grain and knots.
wood=Image.new("RGBA",(S,S),(126,84,48,255)); d=ImageDraw.Draw(wood)
for y in range(0,S,32):
    d.rectangle((0,y,127,y+31),fill=(130,88,51,255),outline=(77,52,34,255),width=2)
    for j in range(5):
        yy=y+5+j*5
        d.line((0,yy,127,yy),fill=(157,111,68,255),width=1)
    d.ellipse((40,y+8,52,y+20),outline=(91,59,36,255),width=2)
save("oak_planks",wood)

log=Image.new("RGBA",(S,S),(115,76,43,255)); d=ImageDraw.Draw(log)
for box,color,width in [((6,6,122,122),(79,49,29,255),5),((18,18,110,110),(108,69,39,255),4),((34,34,94,94),(188,142,88,255),3),((49,49,79,79),(99,61,35,255),3)]:
    d.ellipse(box,outline=color,width=width)
save("log_oak",log)
bark=make((104,68,39),12,44,300,[(73,46,29),(143,96,53),(88,57,35)])
d=ImageDraw.Draw(bark)
for x in (15,38,67,93,116): d.line((x,0,x+2,127),fill=(64,43,29,255),width=2)
save("log_oak_side",bark)

for name,base,seed in [("leaves_oak",(48,102,43),51),("leaves_birch",(83,125,54),52),("leaves_spruce",(35,83,48),53)]:
    im=make(base,20,seed,900,[(24,70,32),(75,135,57),(112,151,72)])
    p=im.load(); rr=random.Random(seed)
    for y in range(S):
        for x in range(S):
            if rr.random()<0.17: p[x,y]=(0,0,0,0)
    save(name,im)

for name,base,mortar,hi in [("cobblestone",(119,120,112),(62,64,61),(158,158,146)),("brick",(150,83,62),(83,66,57),(184,116,85))]:
    im=make(base,7,60 if name=="cobblestone" else 61,0,[])
    d=ImageDraw.Draw(im); step=32 if name=="cobblestone" else 26
    for y in range(-step,S,step):
        off=0 if (y//step)%2==0 else step//2
        for x in range(-step+off,S,step):
            if name=="brick":
                d.rectangle((x+1,y+1,x+step-2,y+step-3),outline=(*mortar,255),width=3)
                d.line((x+4,y+4,x+step-5,y+4),fill=(*hi,255),width=1)
            else:
                d.rounded_rectangle((x+2,y+2,x+step-3,y+step-3),radius=4,outline=(*mortar,255),width=3,fill=(*base,255))
                d.line((x+5,y+6,x+step-8,y+5),fill=(*hi,255),width=2)
    save(name,im)

for name,phase in [("water_still",0),("water_flow",1)]:
    im=Image.new("RGBA",(S,S),(39,111,151,190)); d=ImageDraw.Draw(im)
    for y in range(phase*3,S,8):
        for x in range((y//8%2)*5,S,18):
            d.line((x,y,x+9,y+1),fill=(113,177,192,145),width=1)
            d.line((x+3,y+3,x+12,y+4),fill=(20,83,126,120),width=1)
    save(name,im)

manifest={"format_version":2,"header":{"name":"ULTRA REALISM 128","description":"ULTRA REALISM V3 - expanded 128x128 textures for Bedrock 1.26.70.x","uuid":str(uuid.uuid4()),"version":[3,0,0],"min_engine_version":[1,26,70]},"modules":[{"type":"resources","uuid":str(uuid.uuid4()),"version":[3,0,0]}]}
(ROOT/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
keys={"grass_top":"grass_top","dirt":"dirt","stone":"stone","sand":"sand","red_sand":"red_sand","gravel":"gravel","snow":"snow","clay":"clay","obsidian":"obsidian","netherrack":"netherrack","bedrock":"bedrock","sandstone":"sandstone","planks_oak":"oak_planks","log_oak":"log_oak","log_oak_side":"log_oak_side","leaves_oak":"leaves_oak","leaves_birch":"leaves_birch","leaves_spruce":"leaves_spruce","cobblestone":"cobblestone","brick":"brick","iron_block":"iron_block","gold_block":"gold_block","diamond_block":"diamond_block","emerald_block":"emerald_block","water_still":"water_still","water_flow":"water_flow"}
atlas={"resource_pack_name":"ULTRA REALISM 128","texture_name":"atlas.terrain","padding":8,"num_mip_levels":4,"texture_data":{k:{"textures":"textures/blocks/"+v} for k,v in keys.items()}}
(ROOT/"textures"/"terrain_texture.json").write_text(json.dumps(atlas,indent=2),encoding="utf-8")
icon=Image.new("RGBA",(128,128),(22,34,42,255)); d=ImageDraw.Draw(icon)
d.ellipse((8,8,120,120),fill=(58,105,67),outline=(195,211,181),width=4)
d.polygon([(14,91),(47,35),(70,75),(91,25),(115,91)],fill=(130,151,155))
d.polygon([(37,48),(47,35),(58,53)],fill=(239,242,235))
d.polygon([(81,41),(91,25),(103,48)],fill=(239,242,235))
icon.save(ROOT/"pack_icon.png")
(ROOT/"README.md").write_text("""# ULTRA REALISM 128 — V3

Target family: Minecraft Bedrock 1.26.70.x (requested client 1.26.70.2)
Texture source resolution: 128×128
Pack version: 3.0.0

## Import
Open the generated MCpack with Minecraft, then activate it under Settings → Global Resources or the target world's Resource Packs.

## Expanded texture set
Natural: grass, dirt, stone, sand, red sand, gravel, snow, clay and water.
Building/materials: oak planks/log, oak/birch/spruce leaves, cobblestone, brick, sandstone, obsidian, netherrack, bedrock, iron, gold, diamond and emerald blocks.

## Validation limits
CI validates manifest and atlas JSON, archive layout, texture references, PNG decoding and 128×128 dimensions. It does not launch Minecraft or prove every atlas key overrides the exact vanilla texture in 1.26.70.2. This is a resource pack, not a shader.
""",encoding="utf-8")
OUT.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as z:
    for p in ROOT.rglob("*"):
        if p.is_file(): z.write(p,p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT) as z:
    names=set(z.namelist()); m=json.loads(z.read("manifest.json")); a=json.loads(z.read("textures/terrain_texture.json"))
    assert m["format_version"]==2 and m["header"]["min_engine_version"]==[1,26,70]
    assert m["header"]["version"]==[3,0,0] and len(a["texture_data"])==len(keys)
    for entry in a["texture_data"].values():
        file=entry["textures"]+".png"; assert file in names
        with Image.open(ROOT/file) as im: im.verify()
        with Image.open(ROOT/file) as im: assert im.size==(128,128),(file,im.size)
print("V3_OK",OUT,OUT.stat().st_size,"bytes",len(keys),"atlas entries",len(list((ROOT/"textures"/"blocks").glob("*.png"))),"PNGs")
