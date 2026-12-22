"""The product authority as one text: `SPEC.md` with the files of
`docs/spec/` in place of its section 6 (SPEC R51 step 4), so a test that
reads requirements reads them wherever they live."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "SPEC.md"
SPEC_DIR = ROOT / "docs" / "spec"


def spec_parts() -> list[Path]:
    return sorted(SPEC_DIR.glob("*.md"))


def authority_text() -> str:
    spec = SPEC.read_text(encoding="utf-8")
    parts = "".join("\n" + p.read_text(encoding="utf-8") for p in spec_parts())
    cut = spec.index("\n## 7. ")
    return spec[:cut] + parts + spec[cut:]
