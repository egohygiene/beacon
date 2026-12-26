"""Build, check, or explicitly extract the six-page digital magazine preset."""

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import jsonschema

import build

PRESET = build.ROOT / "manual"
SLUG = r"[a-z][a-z0-9-]{0,48}"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate JSON field")
    return dict(pairs)


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def source_data(path):
    data = read(path)
    require(
        set(data) == {"slug", "edition", "pages", "audience", "prompt"}, "source fields"
    )
    require(re.fullmatch(SLUG, data["slug"]), "unsafe slug")
    require(re.fullmatch("[0-9]{2}", data["edition"]), "edition must be two digits")
    require(data["prompt"] in (None, "restricted", "unavailable"), "unknown provenance")
    pages = data["pages"]
    require(
        len(pages) == 6 and len({p["id"] for p in pages}) == 6, "need six unique pages"
    )
    for p in pages:
        require(
            set(p) == {"id", "title", "body"} and re.fullmatch(SLUG, p["id"]),
            "page fields",
        )
        for name, limit in (("title", 21), ("body", 110)):
            value = p[name]
            require(
                re.fullmatch(r"[A-Za-z][A-Za-z0-9 .,!?\-]*", value)
                and len(value) <= limit
                and max(map(len, value.split())) <= 15,
                f"{p['id']} needs short plain {name} text",
            )
    return data


def render(data, work, destination):
    config, edition, theme, _ = build.load_project(build.ROOT / "scaffold", "neutral")
    config["project"].update(publisher="Beacon", product="Field manual")
    edition.update(
        title=data["pages"][0]["title"],
        description="Illustrated manual",
        edition_number=data["edition"],
        edition_name="",
    )
    style = "beacon-magazine.sty"
    (work / style).write_bytes(
        (build.ROOT / "latex" / style).read_bytes()
        + b"\n"
        + (PRESET / "phone.tex").read_bytes()
    )
    pages = []
    for i, page in enumerate(data["pages"], 1):
        path = work / f"{i}.md"
        path.write_text(page["body"] + "\n", encoding="utf-8")
        pages.append(
            {
                "id": page["id"],
                "title": page["title"],
                "_number": i,
                "layout": "opener",
                "kind": "inside-cover",
                "deck": "",
                "kicker": f"FIELD GUIDE   /   {data['edition']}",
                "_source_path": path,
            }
        )
    pdf = build.build_pdf(
        work,
        work,
        config,
        edition,
        theme,
        pages,
        print_mode=False,
        epoch=int(config["provenance"]["source_date_epoch"]),
    )
    require(
        "Overfull" not in (work / "magazine-digital.log").read_text(errors="replace"),
        "text overflow at phone size",
    )
    shutil.copyfile(pdf, destination)


def artifact(path):
    return {"file": path.name, "sha256": build.sha256(path)}


def rasterize(pdf, work):
    subprocess.run(
        ["pdftoppm", "-png", "-scale-to", "1620", str(pdf.resolve()), str(work / "p")],
        check=True,
    )
    require(len(list(work.glob("p-*.png"))) == 6, "PDF must contain six pages")


def manifest(source, data, folder, work, *, creating=False):
    slug = data["slug"]
    pdf = folder / f"{slug}.pdf"
    rasterize(pdf, work)
    text = subprocess.check_output(
        ["pdftotext", "-layout", str(pdf.resolve()), "-"]
    ).decode()
    parts = text.strip().split("\f")
    require(len(parts) == 6, "missing PDF page text")
    records = []
    for i, (page, part) in enumerate(zip(data["pages"], parts), 1):
        words = " ".join(part.replace("-\n", "").split())
        require(
            f"{i}/6" in words and page["title"] in words and page["body"] in words,
            f"PDF content mismatch on page {i}",
        )
        path = folder / f"{slug}-page-{i:02}.png"
        raster = work / f"p-{i}.png"
        with raster.open("rb") as image:
            require(
                image.read(24)[16:]
                == (1080).to_bytes(4, "big") + (1620).to_bytes(4, "big"),
                "expected a 1080 x 1620 raster",
            )
        if creating:
            shutil.copyfile(raster, path)
        require(
            build.sha256(raster) == build.sha256(path), f"image mismatch on page {i}"
        )
        records.append(
            dict(id=page["id"], number=i, width=1080, height=1620, **artifact(path))
        )
    prompt = {"state": data["prompt"] or "not-generated"}
    if data["prompt"] == "restricted":
        prompt.update(artifact(folder / f"{slug}__prompt.md"))
    return {
        "schema": "beacon.manual/v1",
        "slug": slug,
        "edition": data["edition"],
        "audience": data["audience"],
        "privacy": "private",
        "review": "draft",
        "source_sha256": build.sha256(source),
        "prompt": prompt,
        "pdf": artifact(pdf),
        "pages": records,
    }


def check_schema(value):
    jsonschema.Draft202012Validator(read(PRESET / "metadata.schema.json")).validate(
        value
    )


def create(source, folder, prompt=None):
    data = source_data(source)
    require(
        (prompt is not None) == (data["prompt"] == "restricted"),
        "prompt state mismatch",
    )
    require(not folder.exists(), "choose a new private bundle")
    slug = data["slug"]
    with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
        work = Path(tmp)
        private = work / "bundle"
        private.mkdir(mode=0o700)
        if prompt is not None:
            require(prompt.is_file() and prompt.stat().st_size > 0, "empty prompt")
            dest = private / f"{slug}__prompt.md"
            shutil.copyfile(prompt, dest)
            dest.chmod(0o600)
        render(data, work, private / f"{slug}.pdf")
        record = manifest(source, data, private, work, creating=True)
        check_schema(record)
        (private / f"{slug}__metadata.json").write_text(
            json.dumps(record, indent=2) + "\n"
        )
        private.rename(folder)


def validate(source, folder):
    data = source_data(source)
    require(
        not folder.is_symlink() and folder.is_dir(), "expected local bundle directory"
    )
    files = list(folder.iterdir())
    require(
        all(f.is_file() and not f.is_symlink() for f in files), "unexpected non-file"
    )
    meta = folder / f"{data['slug']}__metadata.json"
    record = read(meta)
    check_schema(record)
    with tempfile.TemporaryDirectory() as tmp:
        expected = manifest(source, data, folder, Path(tmp))
    expected["review"] = record["review"]
    require(
        record == expected, "bundle differs from ordered source or artifact checksums"
    )
    public = [folder / item["file"] for item in [expected["pdf"], *expected["pages"]]]
    allowed = {meta, *public}
    if data["prompt"] == "restricted":
        allowed.add(folder / expected["prompt"]["file"])
    require(set(files) == allowed, "unexpected file in bundle")
    return public


def export(source, folder, destination, *, allow_distribution=False):
    require(allow_distribution, "explicit --allow-distribution required")
    paths = validate(source, folder)
    require(
        not destination.resolve().is_relative_to(folder.resolve()),
        "separate export required",
    )
    destination.mkdir(mode=0o700)
    for path in paths:
        shutil.copyfile(path, destination / path.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("build", "validate", "export"):
        sub = commands.add_parser(name)
        sub.add_argument("source", type=Path)
        sub.add_argument("bundle", type=Path)
        if name == "build":
            sub.add_argument("--prompt", type=Path)
        if name == "export":
            sub.add_argument("destination", type=Path)
            sub.add_argument("--allow-distribution", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "build":
            create(args.source, args.bundle, args.prompt)
        elif args.command == "validate":
            validate(args.source, args.bundle)
        else:
            export(
                args.source,
                args.bundle,
                args.destination,
                allow_distribution=args.allow_distribution,
            )
    except (
        ValueError,
        OSError,
        KeyError,
        TypeError,
        RuntimeError,
        subprocess.CalledProcessError,
        jsonschema.ValidationError,
    ) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
