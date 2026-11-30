"""Build a skill download using only the canonical skill files."""

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
MEMBERS = {
    "humantempo/LICENSE": "skills/humantempo/LICENSE",
    "humantempo/SKILL.md": "skills/humantempo/SKILL.md",
    "humantempo/assets/timeline-reference.png": "skills/humantempo/assets/timeline-reference.png",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    payload = {name: (ROOT / path).read_bytes() for name, path in MEMBERS.items()}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.output, "w") as archive:
        for name, content in payload.items():
            entry = ZipInfo(name)
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content, compress_type=ZIP_DEFLATED)
    with ZipFile(args.output) as archive:
        assert archive.testzip() is None
        assert archive.namelist() == list(payload)
        assert all(archive.read(name) == content for name, content in payload.items())
    print(args.output)


if __name__ == "__main__":
    main()
