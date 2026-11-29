from pathlib import Path
from PIL import Image
import json
import zipfile

ROOT = Path("dist/ULTRA_REALISM_128")
BLOCKS = ROOT / "textures" / "blocks"
OUT = Path("dist/ULTRA_REALISM_128_BEDROCK_1.26.70.2.mcpack")
SIZE = 128
BAND = 12

def mean_edge_gap(im):
    px = im.convert("RGBA").load()
    total = 0
    count = 0
    for y in range(SIZE):
        a, b = px[0, y], px[SIZE - 1, y]
        total += sum(abs(a[c] - b[c]) for c in range(4))
        count += 4
    for x in range(SIZE):
        a, b = px[x, 0], px[x, SIZE - 1]
        total += sum(abs(a[c] - b[c]) for c in range(4))
        count += 4
    return total / count

def blend_pair(a, b, inward_weight):
    # At the outermost edge both sides become identical; the blend fades
    # smoothly to the untouched source pixels inside the 12px transition.
    t = inward_weight
    return tuple(round((1 - t) * ((a[c] + b[c]) / 2) + t * a[c])
                 for c in range(4)), tuple(
        round((1 - t) * ((a[c] + b[c]) / 2) + t * b[c])
        for c in range(4)
    )

def make_tileable(path):
    with Image.open(path) as src:
        im = src.convert("RGBA")
    px = im.load()

    # Match opposite vertical edges with a gradual transition.
    for y in range(SIZE):
        for i in range(BAND):
            left, right = px[i, y], px[SIZE - 1 - i, y]
            t = i / (BAND - 1)
            px[i, y], px[SIZE - 1 - i, y] = blend_pair(left, right, t)

    # Then match opposite horizontal edges. This also reconciles corners.
    for x in range(SIZE):
        for i in range(BAND):
            top, bottom = px[x, i], px[x, SIZE - 1 - i]
            t = i / (BAND - 1)
            px[x, i], px[x, SIZE - 1 - i] = blend_pair(top, bottom, t)

    im.save(path, optimize=True)
    return mean_edge_gap(im)

def main():
    if not BLOCKS.is_dir():
        raise SystemExit("V7: texture directory missing.")
    atlas_path = ROOT / "textures" / "terrain_texture.json"
    atlas = json.loads(atlas_path.read_text(encoding="utf-8"))
    entries = atlas["texture_data"]
    if len(entries) != 45:
        raise SystemExit(f"V7 expected 45 atlas entries, found {len(entries)}")

    referenced = sorted({(ROOT / (item["textures"] + ".png")).resolve()
                         for item in entries.values()})
    if len(referenced) != 45:
        raise SystemExit(f"V7 expected 45 unique texture files, found {len(referenced)}")

    worst_gap = 0.0
    for path in referenced:
        if not path.is_file():
            raise SystemExit(f"V7 missing texture: {path}")
        with Image.open(path) as im:
            if im.size != (SIZE, SIZE):
                raise SystemExit(f"V7 wrong dimensions: {path.name}: {im.size}")
        gap = make_tileable(path)
        worst_gap = max(worst_gap, gap)
        if gap > 1.0:
            raise SystemExit(f"V7 edge mismatch remains in {path.name}: {gap:.3f}")

    manifest_path = ROOT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["header"]["version"] = [8, 0, 0]
    manifest["header"]["description"] = (
        "ULTRA REALISM V8 - 128px material detail with seamless edge transitions"
    )
    for module in manifest["modules"]:
        module["version"] = [7, 0, 0]
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    (ROOT / "README.md").write_text(
        """# ULTRA REALISM 128 — V8

Requested Minecraft Bedrock client: 1.26.70.2
Texture resolution: 128×128; resource-pack version: 8.0.0.
Contains 45 terrain atlas entries mapped to the pinned Mojang sample keys.
V8 adds material-family surface detail, followed by a 12-pixel edge transition pass to reduce visible seams when
textures repeat across block faces. Alpha is retained and all images
remain 128×128.

CI validates archive structure, manifest, atlas references, PNG decoding,
dimensions and opposite-edge pixel continuity. The vanilla identifier
reference remains Mojang bedrock-samples v1.26.60.5, not the exact
1.26.70.2 client. An in-game import and visual test is still required.
This is a resource pack, not a shader or PBR renderer.
""",
        encoding="utf-8",
    )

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
        packed_manifest = json.loads(archive.read("manifest.json"))
        packed_atlas = json.loads(archive.read("textures/terrain_texture.json"))
        assert packed_manifest["header"]["version"] == [7, 0, 0]
        assert packed_manifest["header"]["min_engine_version"] == [1, 26, 70]
        assert len(packed_atlas["texture_data"]) == 45
        for entry in packed_atlas["texture_data"].values():
            rel = entry["textures"] + ".png"
            assert rel in names, f"Archive missing {rel}"
            with Image.open(archive.open(rel)) as im:
                assert im.size == (SIZE, SIZE), (rel, im.size)
                im.verify()

    print("V8_OK", OUT, OUT.stat().st_size, "bytes;",
          len(referenced), "unique 128x128 textures;",
          "worst opposite-edge channel gap", f"{worst_gap:.3f}")

if __name__ == "__main__":
    main()
