"""Inline data/prompts.json into src/index.html and write dist/index.html.

The page is one self-contained HTML file, so dist/index.html can be hosted anywhere.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = "/*__DATA__*/null"


def main():
    src = (ROOT / "src/index.html").read_text()
    assert src.count(MARK) == 1, "src/index.html must contain the data marker exactly once"
    data = (ROOT / "data/prompts.json").read_text().replace("<", "\\u003c")
    (ROOT / "dist").mkdir(exist_ok=True)
    (ROOT / "dist/index.html").write_text(src.replace(MARK, data))
    print("wrote dist/index.html")


if __name__ == "__main__":
    main()
