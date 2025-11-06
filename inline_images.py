import base64
import mimetypes
import os
import pathlib
import re

HTML = "leverless_review_mobile_v2.html"
ASSETS_DIR = "assets"
OUT = "leverless_review_mobile_v2_inlined.html"


def to_data_uri(path: str) -> str:
    """Return a data URI with base64-encoded contents of the given file."""
    mime, _ = mimetypes.guess_type(path)
    with open(path, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode("ascii")
    return f"data:{mime or 'application/octet-stream'};base64,{b64}"


def repl_img(match: re.Match) -> str:
    src = match.group(1).strip()
    if src.startswith("data:") or "://" in src or src == "":
        return match.group(0)

    candidate = pathlib.Path(src)
    if not candidate.exists():
        candidate = pathlib.Path(ASSETS_DIR) / os.path.basename(src)
    if not candidate.exists():
        candidate = pathlib.Path(ASSETS_DIR) / src
    if not candidate.exists():
        print(f"[WARN] 未找到图片：{src}")
        return match.group(0)

    return match.group(0).replace(src, to_data_uri(str(candidate)))


def main() -> None:
    html_path = pathlib.Path(HTML)
    html = html_path.read_text(encoding="utf-8")
    pattern = re.compile(r'<img\\s+[^>]*src="([^"]+)"', re.IGNORECASE)
    html_inlined = re.sub(pattern, repl_img, html)
    pathlib.Path(OUT).write_text(html_inlined, encoding="utf-8")
    print(f"OK -> {OUT}")


if __name__ == "__main__":
    main()
