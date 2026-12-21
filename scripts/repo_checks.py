"""Repository-only distribution and documentation smoke tests."""

import argparse
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def check_skills(names: set[str]) -> None:
    expected = {p.relative_to(ROOT / "src").as_posix()
                for p in (ROOT / "src/forge/_skills").glob("*/SKILL.md")}
    if not expected or expected - names:
        raise ValueError(f"missing packaged skills: {sorted(expected - names)}")
    print(f"Validated {len(expected)} packaged skills")


def wheel(work: Path) -> None:
    for name in ("pyproject.toml", "README.md", "LICENSE"):
        shutil.copy2(ROOT / name, work)
    shutil.copytree(ROOT / "src", work / "src",
                    ignore=shutil.ignore_patterns("*.egg-info", "__pycache__"))
    subprocess.run([sys.executable, "-m", "build", "--wheel", "--no-isolation"],
                   cwd=work, check=True)
    artifact, = (work / "dist").glob("*.whl")
    with ZipFile(artifact) as archive:
        names = set(archive.namelist())
        check_skills(names)
        entry, = (name for name in names if name.endswith(".dist-info/entry_points.txt"))
        if ("forge/cli.py" not in names or archive.testzip() or
                b"forge=forge.cli:main" not in archive.read(entry).replace(b" ", b"").splitlines()):
            raise ValueError("invalid CLI distribution")
    print(f"Validated {artifact.name}")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.styles: list[str] = []
        self.links: list[str] = []
        self.nav = self.article = 0
        self.content = False

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "nav":
            self.nav += 1
        if tag == "article":
            self.article += 1
        if tag == "a" and self.nav and attr.get("href"):
            self.links.append(attr["href"])
        if tag == "link" and attr.get("rel") == "stylesheet" and attr.get("href"):
            self.styles.append(attr["href"])

    def handle_endtag(self, tag):
        if tag == "nav":
            self.nav -= 1
        if tag == "article":
            self.article -= 1

    def handle_data(self, data):
        if self.article and data.strip():
            self.content = True


def check_page(page: Path, site: Path) -> None:
    parsed = Page()
    parsed.feed(page.read_text(encoding="utf8"))
    parsed.close()
    if not any((page.parent / href / "index.html").resolve() ==
               (page.parent / "getting-started/index.html").resolve()
               for href in parsed.links if href.endswith("getting-started/")):
        raise ValueError(f"missing getting-started navigation: {page}")
    if not (page.parent / "getting-started/index.html").is_file() or not parsed.content:
        raise ValueError(f"missing destination or article: {page}")
    styles = [(page.parent / href).resolve() for href in parsed.styles if ":" not in href]
    if not styles or not all(p.is_relative_to(site.resolve()) and p.is_file()
                             and p.stat().st_size for p in styles):
        raise ValueError(f"missing stylesheet: {page}")
    print(f"Validated article, navigation and styles: {page.parent.name}")


def site(work: Path) -> None:
    subprocess.run([sys.executable, "-m", "mkdocs", "build", "--strict", "-d", str(work)],
                   cwd=ROOT, check=True)
    for locale in ("en", "vi", "ja"):
        check_page(work / locale / "index.html", work)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gate", choices=("wheel", "site"))
    with TemporaryDirectory() as temp:
        {"wheel": wheel, "site": site}[parser.parse_args().gate](Path(temp))
