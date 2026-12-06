# /// script
# requires-python = ">=3.12"
# dependencies = ["playwright==1.63.0", "pillow==12.3.0", "pymupdf>=1.26,<2"]
# ///
"""Export trusted static local HTML to PNG or PDF, without a user browser."""
import argparse
import hashlib
import json
import mimetypes
import shutil
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

import pymupdf
from PIL import Image
from playwright.sync_api import sync_playwright

ORIGIN = "http://render-document.local"
RENDER_API_VERSION = 1


def render(args, *, page_check=None, pdf_viewport=None):
    """Reusable API v1 for local generators.

    args: Namespace(input, out, mode, width, max_height, allow_image_only).
    page_check(page): optional synchronous print/screen DOM validator; raises on
    failure and returns JSON-serializable data stored in metrics.page_check.
    pdf_viewport: optional {width, height} for PDF DOM layout only; CSS @page
    remains responsible for paper size. Returns the written report dict.
    Existing CLI behavior is unchanged when these keyword arguments are absent.
    """
    source = args.input.expanduser().resolve(strict=True)
    if source.suffix.lower() not in {".html", ".htm"}:
        raise ValueError("Input must be a trusted local HTML file")
    if args.width < 320 or args.width > 4096 or not 1 <= args.max_height <= 60000:
        raise ValueError("width must be 320..4096; max-height must be 1..60000")
    root = source.parent
    out = args.out.expanduser().absolute()
    # Exclusive directory creation is the no-overwrite boundary, including symlinks.
    out.mkdir(parents=True, exist_ok=False)
    failures, resources, warnings = [], {}, []
    try:
        def route_local(route):
            url = urlsplit(route.request.url)
            if url.scheme != "http" or url.netloc != "render-document.local":
                failures.append(f"External request blocked: {url.scheme}://{url.netloc}{url.path}")
                route.abort()
                return
            target = (root / unquote(url.path).lstrip("/")).resolve()
            if not target.is_relative_to(root) or not target.is_file():
                failures.append(f"Missing or forbidden resource: {url.path}")
                route.fulfill(status=404, body="Not found")
                return
            body = target.read_bytes()
            resources[str(target.relative_to(root))] = hashlib.sha256(body).hexdigest()
            route.fulfill(status=200, body=body,
                          content_type=mimetypes.guess_type(target.name)[0] or "application/octet-stream")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                context = browser.new_context(
                    viewport=({"width": args.width, "height": 1000} if args.mode == "png"
                              else (pdf_viewport or {"width": 643, "height": 1000})),
                    device_scale_factor=1, java_script_enabled=False,
                    service_workers="block", reduced_motion="reduce", locale="zh-CN")
                context.route("**/*", route_local)
                page = context.new_page()
                page.set_default_timeout(30000)
                page.emulate_media(media="print" if args.mode == "pdf" else "screen")
                page.goto(f"{ORIGIN}/{quote(source.name)}", wait_until="load")
                if page.locator("script, iframe, object, embed").count():
                    raise ValueError("Scripts, frames and embedded documents are unsupported")
                page.evaluate("""async () => {
                    document.body.getBoundingClientRect();
                    await Promise.race([
                        (async () => { await document.fonts.ready;
                          await Promise.all([...document.images].map(i => i.decode())); })(),
                        new Promise((_, reject) => setTimeout(() => reject(Error('Font/image timeout')), 20000))
                    ]);
                    const s=document.createElement('style');
                    s.textContent='*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}';
                    document.head.append(s);
                }""")
                metrics = page.evaluate("""() => {
                    const d=document.documentElement, b=document.body;
                    const clipped=[];
                    for (const e of b.querySelectorAll('*')) {
                        const s=getComputedStyle(e);
                        if (s.display==='none'||s.visibility==='hidden' ||
                            !e.checkVisibility({checkVisibilityCSS:true, checkOpacity:true})) continue;
                        if (e.clientWidth && e.scrollWidth>e.clientWidth+2)
                            clipped.push(e.tagName+': horizontal overflow');
                        if (e.clientHeight && e.scrollHeight>e.clientHeight+2 && ['hidden','clip','scroll','auto'].includes(s.overflowY))
                            clipped.push(e.tagName+': vertical clipping/scroll');
                    }
                    const background_images = [d,b,...b.querySelectorAll('*')].filter(e => {
                        const r=e.getBoundingClientRect();
                        return r.width>0 && r.height>0 &&
                          e.checkVisibility({checkVisibilityCSS:true, checkOpacity:true}) &&
                          getComputedStyle(e).backgroundImage!=='none';
                    }).length;
                    return {background_images, width:d.scrollWidth, height:Math.ceil(Math.max(b.getBoundingClientRect().bottom,d.scrollHeight)),
                        text_chars:b.innerText.trim().length, overflow:[...new Set(clipped)],
                        fonts:[...new Set([...b.querySelectorAll('*')].map(e=>getComputedStyle(e).fontFamily))]};
                }""")
                if not metrics["text_chars"] and not page.locator("img, svg").count() and not metrics["background_images"]:
                    raise ValueError("Empty document")
                if page_check is not None:
                    metrics["page_check"] = page_check(page)
                if args.mode == "png":
                    if metrics["width"] > args.width or metrics["overflow"]:
                        raise ValueError(f"Overflow: {metrics}")
                    if metrics["height"] > args.max_height:
                        raise ValueError(f"Height {metrics['height']} exceeds {args.max_height}; split content or use PDF")
                    target = out / "document.png"
                    page.screenshot(path=str(target), full_page=True, animations="disabled", scale="css")
                    with Image.open(target) as im:
                        if im.width != args.width or im.height > args.max_height:
                            raise ValueError(f"Unexpected PNG dimensions: {im.size}")
                        metrics["width"], metrics["height"] = im.size
                        preview = out / "preview"
                        preview.mkdir()
                        for i, top in enumerate(range(0, im.height, 1800), 1):
                            tile = im.crop((0, top, im.width, min(top+1800, im.height)))
                            tile.thumbnail((540, 900))
                            tile.convert("RGB").save(preview / f"section-{i:03d}.jpg", quality=90)
                else:
                    if metrics["overflow"]:
                        warnings.append({"prepagination_overflow": metrics["overflow"]})
                    target = out / "document.pdf"
                    page.pdf(path=str(target), format="A4", prefer_css_page_size=True,
                             print_background=True, display_header_footer=False)
                    with pymupdf.open(target) as pdf:
                        if not len(pdf):
                            raise ValueError("PDF has no pages")
                        text_chars = sum(len(pg.get_text().strip()) for pg in pdf)
                        if not text_chars and not args.allow_image_only:
                            raise ValueError("PDF has no extractable text; use --allow-image-only only intentionally")
                        metrics["pages"] = len(pdf)
                        metrics["pdf_text_chars"] = text_chars
                        metrics["page_sizes_pt"] = sorted(set((pg.rect.width, pg.rect.height) for pg in pdf))
                        metrics["pdf_fonts"] = sorted(set(f[3] for pg in pdf for f in pg.get_fonts()))
                        preview = out / "preview"
                        preview.mkdir()
                        for i, pg in enumerate(pdf, 1):
                            scale = min(900/pg.rect.width, 1200/pg.rect.height)
                            pg.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False).save(preview / f"page-{i:03d}.png")
                if failures:
                    raise ValueError("Resource errors: " + "; ".join(sorted(set(failures))))
                report = {"created_at": datetime.now(timezone.utc).isoformat(), "input": str(source),
                          "mode": args.mode, "chromium": browser.version, "metrics": metrics,
                          "warnings": warnings, "resources_sha256": resources,
                          "external_network": "blocked", "output": str(target),
                          "visual_review": "required"}
                (out / "render-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n")
            finally:
                browser.close()
    except BaseException:
        shutil.rmtree(out)
        raise
    print(f"Exported: {target}\nReport: {out / 'render-report.json'}")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--mode", choices=["png", "pdf"], required=True)
    parser.add_argument("--out", type=Path, required=True, help="New output directory; never overwritten")
    parser.add_argument("--width", type=int, default=1080, help="PNG width in CSS pixels")
    parser.add_argument("--max-height", type=int, default=16000, help="PNG height limit")
    parser.add_argument("--allow-image-only", action="store_true", help="Allow intentionally textless PDF")
    args = parser.parse_args()
    try:
        render(args)
    except Exception as exc:
        parser.exit(1, f"Render failed: {exc}\n")


if __name__ == "__main__":
    main()
