"""Cache the licensed Bebop vocabulary lists and audit their published counts."""

import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser


ROOT = Path(__file__).resolve().parents[1]
ACTIVE_LEVELS = ("N3", "N4", "N5", "N2")
LEVELS = (*ACTIVE_LEVELS, "N1")
ORIGIN = "https://bebopjapanese.com"
USER_AGENT = "JLPT-Vocabulary-Audit/1.0"
ROBOTS = "robots.txt"
METHOD = "jlpt-word-list.html"
PAGE_PATHS = {f"{level.lower()}.html": f"/words/{level.lower()}" for level in LEVELS}
PATHS = {ROBOTS: "/robots.txt", METHOD: "/jlpt-word-list", **PAGE_PATHS}
MAX_BYTES = 2_000_000


class WordPage(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows: list[dict] = []
        self.metadata: list[dict] = []
        self.in_list = False
        self.row: dict | None = None
        self.field: str | None = None
        self.structured_text: list[str] | None = None

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        classes = (attrs.get("class") or "").split()
        if tag == "ul" and "list" in classes:
            self.in_list = True
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.structured_text = []
        if not self.in_list:
            return
        if tag == "li":
            if self.row is not None:
                raise ValueError("Unexpected nested vocabulary row")
            self.row = {}
        if self.row is None:
            return
        if tag == "a":
            self.row["href"] = attrs.get("href")
        if tag == "span":
            for css_class, field in (("l-word", "word"), ("l-reading", "reading"),
                                     ("l-meaning", "meaning")):
                if css_class in classes:
                    if field in self.row:
                        raise ValueError(f"Repeated Bebop list field: {field}")
                    self.field = field
                    self.row[field] = ""
                    break

    def handle_endtag(self, tag):
        if tag == "script" and self.structured_text is not None:
            metadata = json.loads("".join(self.structured_text))
            if isinstance(metadata, dict) and metadata.get("@type") == "DefinedTermSet":
                self.metadata.append(metadata)
            self.structured_text = None
        if tag == "span":
            self.field = None
        if tag == "li" and self.row is not None:
            self.rows.append(self.row)
            self.row = None
        if tag == "ul" and self.in_list:
            self.in_list = False

    def handle_data(self, data):
        if self.structured_text is not None:
            self.structured_text.append(data)
        if self.row is not None and self.field is not None:
            self.row[self.field] += data


def parse_word_page(contents: bytes, level: str) -> list[dict]:
    html = contents.decode("utf-8")
    if 'https://creativecommons.org/licenses/by-sa/4.0/" rel="license"' not in html:
        raise ValueError(f"{level}: expected Bebop word-page license notice")
    page = WordPage()
    page.feed(html)
    page.close()
    url = f"{ORIGIN}/words/{level.lower()}"
    if len(page.metadata) != 1 or page.metadata[0].get("url") != url:
        raise ValueError(f"{level}: missing or unexpected Bebop list metadata")
    number_of_items = page.metadata[0].get("numberOfItems")
    if not page.rows or len(page.rows) != number_of_items:
        raise ValueError(f"{level}: parsed {len(page.rows)}, expected {number_of_items}")
    return page.rows


def verify_robots(contents: bytes) -> None:
    lines = contents.decode("utf-8").splitlines()
    if not any(line.lstrip().lower().startswith("user-agent:") for line in lines):
        raise ValueError("Bebop robots.txt is missing a user-agent policy")
    robots = RobotFileParser()
    robots.parse(lines)
    for filename, route in PATHS.items():
        if filename != ROBOTS and not robots.can_fetch(USER_AGENT, ORIGIN + route):
            raise ValueError(f"Bebop robots.txt disallows {route}")


def fetch(route: str) -> bytes:
    url = ORIGIN + route
    for attempt in range(3):
        time.sleep(1 if attempt == 0 else 2**attempt)
        try:
            with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=15) as response:
                if response.status != 200 or urlsplit(response.geturl()) != urlsplit(url):
                    raise ValueError(f"Unexpected response for {url}")
                contents = response.read(MAX_BYTES + 1)
                if not contents or len(contents) > MAX_BYTES:
                    raise ValueError(f"Unexpected response size for {url}")
                return contents
        except HTTPError as error:
            if attempt == 2 or error.code not in (408, 429, 500, 502, 503, 504):
                raise
            retry_after = error.headers.get("Retry-After")
            if retry_after is not None:
                if not retry_after.isdecimal() or int(retry_after) > 15:
                    raise
                time.sleep(int(retry_after))
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
    raise RuntimeError("Bebop request attempts exhausted")


def cache_write(path: Path, contents: bytes) -> None:
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary_path = Path(stream.name)
        stream.write(contents)
    try:
        path.hardlink_to(temporary_path)
    except FileExistsError:
        if path.read_bytes() != contents:
            raise ValueError(f"Snapshot already exists with different bytes: {path}")
    finally:
        temporary_path.unlink()


def inspect_cached(cache_dir: Path) -> tuple[dict, dict[str, list[dict]]]:
    contents = {name: (cache_dir / name).read_bytes() for name in PATHS}
    verify_robots(contents[ROBOTS])
    if "The list is licensed CC BY-SA 4.0" not in contents[METHOD].decode("utf-8"):
        raise ValueError("Bebop methodology page is missing the expected dataset license")
    rows = {level: parse_word_page(contents[f"{level.lower()}.html"], level) for level in LEVELS}
    metadata = {
        filename: {"url": ORIGIN + PATHS[filename], "sha256": hashlib.sha256(data).hexdigest(),
                   "bytes": len(data)}
        for filename, data in contents.items()
    }
    data_hashes = {
        level: hashlib.sha256(json.dumps(level_rows, ensure_ascii=False, sort_keys=True,
                                         separators=(",", ":")).encode("utf-8")).hexdigest()
        for level, level_rows in rows.items()
    }
    audit = {"files": metadata, "counts": {level: len(rows[level]) for level in LEVELS},
             "vocabulary_projection_sha256": data_hashes}
    return audit, rows


def collect(cache_dir: Path) -> dict:
    cache_dir.mkdir(parents=True, exist_ok=True)
    missing_files = [name for name in PATHS if not (cache_dir / name).is_file()]
    if missing_files:
        robots = fetch(PATHS[ROBOTS])
        verify_robots(robots)
        if ROBOTS in missing_files:
            cache_write(cache_dir / ROBOTS, robots)
        method = fetch(PATHS[METHOD]) if METHOD in missing_files else (cache_dir / METHOD).read_bytes()
        if "The list is licensed CC BY-SA 4.0" not in method.decode("utf-8"):
            raise ValueError("Bebop methodology page is missing the expected dataset license")
        if METHOD in missing_files:
            cache_write(cache_dir / METHOD, method)
        for level in LEVELS:
            filename = f"{level.lower()}.html"
            if filename in missing_files:
                contents = fetch(PATHS[filename])
                parse_word_page(contents, level)
                cache_write(cache_dir / filename, contents)
    return inspect_cached(cache_dir)[0]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, default=ROOT / "data" / "raw" / "bebop-web")
    parser.add_argument("--offline", action="store_true", help="audit existing cache without HTTP")
    args = parser.parse_args()
    try:
        metadata = inspect_cached(args.cache_dir)[0] if args.offline else collect(args.cache_dir)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Bebop collection failed: {error}\n")
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
