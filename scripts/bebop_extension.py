"""Verify the pinned Bebop Chrome package and read only its vocabulary data."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile

try:
    from .collect_bebop import LEVELS, ROOT, USER_AGENT, cache_write
except ImportError:
    from collect_bebop import LEVELS, ROOT, USER_AGENT, cache_write


EXTENSION_ID = "glamllcbkkgkcakmokkjhieodfgmbgic"
DOWNLOAD_URL = "https://clients2.google.com/service/update2/crx?" + urlencode({
    "response": "redirect", "prodversion": "142.0.0.0", "acceptformat": "crx3",
    "x": f"id={EXTENSION_ID}&uc",
})
MAX_BYTES = 50_000_000


def verified_json(package: ZipFile, path: str, sha256: str, bytes_expected: int | None = None):
    raw = package.read(path)
    if bytes_expected is not None and len(raw) != bytes_expected:
        raise ValueError(f"{path}: size differs from metadata")
    if hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError(f"{path}: SHA-256 differs from metadata")
    return json.loads(raw)


def read_extension(path: Path, pin: dict) -> tuple[dict[str, list[dict]], dict[str, dict]]:
    with path.open("rb") as stream:
        if stream.read(4) != b"Cr24" or path.stat().st_size != pin["bytes"]:
            raise ValueError(f"{path.name}: expected CRX header and pinned size")
        stream.seek(0)
        if hashlib.file_digest(stream, "sha256").hexdigest() != pin["sha256"]:
            raise ValueError(f"{path.name}: SHA-256 differs from the pinned store release")
    with ZipFile(path) as package:
        if (damaged := package.testzip()) is not None:
            raise ValueError(f"{path.name}: corrupt archive member {damaged}")
        manifest = json.loads(package.read("manifest.json"))
        if manifest["version"] != pin["version"]:
            raise ValueError(f"{path.name}: unexpected extension version")
        collections = verified_json(package, "content/collections.json", pin["collections_sha256"])
        if collections["schemaVersion"] != 1 or collections["version"] != pin["collections_version"]:
            raise ValueError("Bebop collections schema or version differs from the manifest")
        packs = {pack["level"]: pack for pack in collections["packs"]}
        if len(packs) != len(collections["packs"]) or packs != pin["packs"]:
            raise ValueError("Bebop pack index differs from the manifest")
        notices_pin = collections["notices"]
        if notices_pin != pin["notices"]:
            raise ValueError("Bebop notices index differs from the manifest")
        notices = verified_json(package, "content/" + notices_pin["path"], notices_pin["sha256"],
                                notices_pin["bytes"])["sources"]
        notices_by_id = {notice["id"]: notice for notice in notices}
        if len(notices_by_id) != len(notices):
            raise ValueError("Duplicate attribution ID in Bebop notices")
        rows_by_level = {}
        for level in LEVELS:
            pack = packs[level]
            data = verified_json(package, "content/" + pack["path"], pack["sha256"], pack["bytes"])
            rows = data["entries"]
            if (data["level"] != level or data["version"] != pack["version"]
                    or data["schemaVersion"] != 1 or not isinstance(rows, list)
                    or len(rows) != pack["count"]):
                raise ValueError(f"{level}: pack structure, count, level or version mismatch")
            rows_by_level[level] = rows
    return rows_by_level, notices_by_id


def download_extension(path: Path, pin: dict) -> None:
    if path.exists():
        return
    request = Request(DOWNLOAD_URL, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=30) as response:
        url = urlsplit(response.geturl())
        if (response.status != 200 or url.scheme != "https"
                or url.hostname != "clients2.googleusercontent.com"
                or response.headers.get_content_type() != "application/x-chrome-extension"):
            raise ValueError("Unexpected Chrome Web Store download response")
        contents = response.read(MAX_BYTES + 1)
    if (contents[:4] != b"Cr24" or len(contents) != pin["bytes"]
            or hashlib.sha256(contents).hexdigest() != pin["sha256"]):
        raise ValueError("Current Chrome Web Store package differs from the pinned snapshot")
    path.parent.mkdir(parents=True, exist_ok=True)
    cache_write(path, contents)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path)
    parser.add_argument("--download", action="store_true", help="fetch the pinned store package if absent")
    args = parser.parse_args()
    pin = json.loads((ROOT / "sources" / "manifest.json").read_text(encoding="utf-8"))["bebop_extension"]
    path = args.package or ROOT / "data" / "raw" / pin["archive"]
    try:
        if args.download:
            download_extension(path, pin)
        rows, _ = read_extension(path, pin)
    except (BadZipFile, OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Bebop extension audit failed: {error}\n")
    print(json.dumps({"version": pin["version"], "sha256": pin["sha256"],
                      "counts": {level: len(entries) for level, entries in rows.items()}}, indent=2))


if __name__ == "__main__":
    main()
