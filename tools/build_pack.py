from pathlib import Path
from PIL import Image, ImageDraw
import random, math, json, uuid, zipfile, shutil

root = Path("dist/ULTRA_REALISM_128")
if root.exists(): shutil.rmtree(root)
(root / "textures/blocks").mkdir(parents=True)
S=128
rng=random.Random(126702)

def make(base, spread, seed, specks=500, colors=None):
    r=random.Random(seed)
    im=Image.new("RGB",(S,S),base); px=im.load()
    for y in range(S):
        for x in range(S):
            n=r.randint(-spread,spread)+int(4*math.sin(x*.3)+3*math.sin(y*.17))
            px[x,y]=tuple(max(0,min(255,c+n)) for c in base)
    d=ImageDraw.Draw(im)
    palette=colors or [base]
    for _ in range(specks):
        x,y=r.randrange(S),r.randrange(S); c=r.choice(palette)
        d.rectangle((x,y,x+r.randint(1,2),y+r.randint(1,2)),fill=c)
    return im

def save(name, im): im.save(root/"textures/blocks"/(name+".png"),optimize=True)

save("grass_top",make((79,116,49),18,1,1000,[(49,83,34),(106,139,60),(135,153,76)]))
save("dirt",make((112,79,51),22,2,700,[(76,54,38),(143,105,69),(160,121,80)]))
save("stone",make((113,114,109),17,3,450,[(145,146,139),(91,93,91)]))
save("sand",make((205,190,137),13,4,700,[(225,210,159),(181,163,113)]))
save("gravel",make((126,121,109),20,5,1100,[(83,84,80),(158,151,134)]))
save("oak_planks",make((126,84,48),18,6,120,[(82,52,31),(159,112,68)]))
save("leaves_oak",make((48,102,43),22,7,1300,[(27,78,33),(68,131,51),(93,148,65)]))
save("snow",make((225,235,239),9,8,350,[(245,249,249),(204,222,229)]))
log=Image.new("RGB",(S,S),(115,76,43)); d=ImageDraw.Draw(log)
d.ellipse((7,7,121,121),fill=(157,112,68),outline=(79,49,29),width=5)
d.ellipse((20,20,108,108),outline=(108,69,39),width=4)
d.ellipse((37,37,91,91),outline=(188,142,88),width=4); save("log_oak",log)
cob=make((104,105,99),12,9,0); d=ImageDraw.Draw(cob)
for y in range(-8,S,32):
    off=0 if (y//32)%2==0 else 16
    for x in range(-16+off,S,32):
        c=rng.randrange(-7,8)
        d.rounded_rectangle((x+2,y+2,x+29,y+29),radius=4,outline=(62,64,61),width=3,fill=(119+c,120+c,112+c))
save("cobblestone",cob)
brick=make((142,82,62),10,10,0); d=ImageDraw.Draw(brick)
for y in range(0,S,26):
    off=0 if (y//26)%2==0 else 32
    for x in range(-32+off,S,64): d.rectangle((x+1,y+1,x+62,y+24),outline=(83,66,57),width=3)
save("brick",brick)
for name,phase in [("water_still",0),("water_flow",1)]:
    w=Image.new("RGBA",(S,S),(39,111,151,190)); d=ImageDraw.Draw(w)
    for y in range(phase*3,S,8):
        for x in range((y//8%2)*5,S,18):
            d.line((x,y,x+8,y+1),fill=(113,177,192,150),width=1)
    w.save(root/"textures/blocks"/(name+".png"),optimize=True)

manifest={"format_version":2,"header":{"name":"ULTRA REALISM 128","description":"Detailed 128x128 natural textures for Minecraft Bedrock 1.26.70.x","uuid":str(uuid.uuid4()),"version":[2,0,0],"min_engine_version":[1,26,70]},"modules":[{"type":"resources","uuid":str(uuid.uuid4()),"version":[2,0,0]}]}
(root/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
atlas={"resource_pack_name":"ULTRA REALISM 128","texture_name":"atlas.terrain","padding":8,"num_mip_levels":4,"texture_data":{k:{"textures":"textures/blocks/"+v} for k,v in {"grass_top":"grass_top","dirt":"dirt","stone":"stone","sand":"sand","planks_oak":"oak_planks","log_oak":"log_oak","leaves_oak":"leaves_oak","cobblestone":"cobblestone","brick":"brick","snow":"snow","gravel":"gravel","water_still":"water_still","water_flow":"water_flow"}.items()}}
(root/"textures/terrain_texture.json").write_text(json.dumps(atlas,indent=2),encoding="utf-8")
icon=Image.new("RGBA",(128,128),(22,34,42,255)); d=ImageDraw.Draw(icon)
d.ellipse((8,8,120,120),fill=(58,105,67),outline=(195,211,181),width=4)
d.polygon([(14,91),(47,35),(70,75),(91,25),(115,91)],fill=(130,151,155))
icon.save(root/"pack_icon.png")
(root/"README.md").write_text("ULTRA REALISM 128 v2.0.0\\nTarget: Bedrock 1.26.70.x\\nTexture source resolution: 128x128\\n\\nImport the MCpack into Minecraft, then activate it under Global Resources or the target world's Resource Packs.\\n\\nThis is a resource pack, not a shader. It replaces selected textures only; in-game visual validation on the exact Android build is still required.\\n",encoding="utf-8")
out=Path("dist/ULTRA_REALISM_128_BEDROCK_1.26.70.2.mcpack")
with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
    for p in root.rglob("*"):
        if p.is_file(): z.write(p,p.relative_to(root).as_posix())
with zipfile.ZipFile(out) as z:
    names=set(z.namelist()); m=json.loads(z.read("manifest.json")); a=json.loads(z.read("textures/terrain_texture.json"))
    assert m["header"]["min_engine_version"]==[1,26,70]
    assert "manifest.json" in names and "textures/terrain_texture.json" in names
    for e in a["texture_data"].values(): assert e["textures"]+".png" in names
print("Built",out,"bytes",out.stat().st_size,"atlas_entries",len(a["texture_data"]))
