"""Read-only data check. Optional allowlisted ZIP for a reviewed character."""
import argparse
import json
import re
import sys
import zipfile
from pathlib import Path, PurePosixPath

from PIL import Image
from psd_tools import PSDImage


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(root):
    def file(path):
        require(path.resolve().is_relative_to(root) and path.is_file()
                and path.stat().st_size > 0, f"缺失、空文件或越界路径 {path}")
        return path

    paths = [file(root / name) for name in
             ("layers.json", "Composite.png", "Preview.html", "Compare.png", "Parts.png")]
    meta = json.loads(paths[0].read_text(encoding="utf-8-sig"))
    psds = [p for p in root.glob("*.psd") if not p.stem.lower().endswith("_depth")]
    require(len(psds) == 1, "交付目录应有唯一的分层 PSD")
    psd = PSDImage.open(file(psds[0]))
    source = file(root / psds[0].stem / "src_img.png")
    paths.extend([psds[0], source])
    with Image.open(source) as img:
        require(img.size == psd.size, "对齐参考图尺寸错误")
    layers = meta["layers"]
    require(list(psd.size) == meta["canvas"] and len(psd) == len(layers) > 1,
            "PSD 和清单的画布或层数不符")
    names, files = set(), set()
    result = Image.new("RGBA", psd.size)
    for i, (layer, entry) in enumerate(zip(psd, layers)):
        name, rel = entry["name"], entry["file"]
        require(name.strip() and name.casefold() not in names
                and name == layer.name and entry["order"] == i, f"层名或顺序错误 {i} {name}")
        names.add(name.casefold())
        require(re.fullmatch(r'parts/[^/\\:*?"<>|\x00-\x1f]+\.png', rel)
                and rel.casefold() not in files, f"无效或重复 PNG 路径 {rel}")
        files.add(rel.casefold())
        require(not layer.is_group() and layer.kind == "pixel" and layer.visible
                and layer.opacity == 255 and layer.blend_mode.value == b"norm",
                f"请先烘焙图层样式并导出普通可见像素层 {name}")
        x, y, r, b = entry["bounds"]
        require((x, y, r, b) == tuple(layer.bbox)
                and 0 <= x < r <= psd.width and 0 <= y < b <= psd.height, f"错误边界 {name}")
        path = file(root / PurePosixPath(rel))
        paths.append(path)
        with Image.open(path) as part:
            require(part.format == "PNG" and part.mode == "RGBA" and part.size == psd.size
                    and part.getchannel("A").getbbox(), f"空层或规格错误 {rel}")
            expected = Image.new("RGBA", psd.size)
            expected.alpha_composite(layer.topil().convert("RGBA"), (x, y))
            require(expected.tobytes() == part.tobytes(), f"PNG 与 PSD 像素不一致 {rel}")
            result.alpha_composite(part)
    with Image.open(root / "Composite.png") as composite:
        require(composite.size == psd.size and result.tobytes() == composite.convert("RGBA").tobytes(),
                "重组图和清单不一致")
    print(f"PASS {root.name}  {psd.width}x{psd.height}  {len(psd)} 层。仍需人工目检。")
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--pack", type=Path, metavar="NEW.zip")
    args = parser.parse_args()
    root = args.folder.resolve()
    paths = validate(root)
    if not args.pack:
        return
    report = root / "Delivery.md"
    require(report.is_file() and report.resolve().is_relative_to(root)
            and report.read_text(encoding="utf-8-sig").strip()
            != (Path(__file__).parent / "templates/Delivery.md").read_text(encoding="utf8").strip()
            and report.read_text(encoding="utf-8-sig").strip(), "请填写 Delivery.md")
    evidence = [p for p in (root / "evidence").rglob("*") if p.is_file()
                and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}]
    require(evidence and all(p.resolve().is_relative_to(root) and p.stat().st_size
                             for p in evidence), "请提供 evidence 下的目检截图")
    require(args.pack.suffix.lower() == ".zip", "需要 .zip 路径")
    with zipfile.ZipFile(args.pack, "x", zipfile.ZIP_DEFLATED, compresslevel=3) as archive:
        for path in paths + [report] + sorted(evidence):
            archive.write(path, path.relative_to(root).as_posix())
    with zipfile.ZipFile(args.pack) as archive:
        require(archive.testzip() is None, "压缩包校验失败")
    print(f"PACK {args.pack}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as err:
        sys.exit(f"FAIL {err}")
