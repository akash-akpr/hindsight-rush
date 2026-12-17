"""Inline data/prompts.json into src/index.html and write dist/index.html and dist/dev.html.

The page is one self-contained HTML file, so dist/index.html can be hosted anywhere.
dist/dev.html is the same page with src/dev.js pasted in at the /*__DEV__*/ marker:
a panel to jump between rounds, stop the clock, set money or the date, and see
(and play) every answer. It is built from the same source, so it always matches
the game.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = "/*__DATA__*/null"
DEV = "/*__DEV__*/"


def main():
    src = (ROOT / "src/index.html").read_text()
    assert src.count(MARK) == 1, "src/index.html must contain the data marker exactly once"
    assert src.count(DEV) == 1, "src/index.html must contain the dev marker exactly once"
    data = (ROOT / "data/prompts.json").read_text().replace("<", "\\u003c")
    page = src.replace(MARK, data)
    dev = (ROOT / "src/dev.js").read_text()
    assert "</script" not in dev.lower(), "src/dev.js must not contain </script"
    (ROOT / "dist").mkdir(exist_ok=True)
    (ROOT / "dist/index.html").write_text(page.replace(DEV + "\n", ""))
    (ROOT / "dist/dev.html").write_text(page.replace(DEV, dev.rstrip("\n")))
    print("wrote dist/index.html and dist/dev.html")


if __name__ == "__main__":
    main()
