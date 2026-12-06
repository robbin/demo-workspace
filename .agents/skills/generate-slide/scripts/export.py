# /// script
# requires-python = ">=3.12"
# dependencies = ["playwright==1.63.0", "pillow==12.3.0", "pymupdf>=1.26,<2", "python-pptx==1.0.2"]
# ///
"""Trusted local HTML/PDF → validated slide PDF → PNG previews → optional image PPTX."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import shutil
import unicodedata

import pymupdf
from PIL import Image, ImageDraw
from playwright.sync_api import Error as PlaywrightError
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Inches

SKILL = Path(__file__).resolve().parent.parent
DOCUMENT_RENDER = SKILL.parent / "generate-document/scripts/render.py"
PRINT_MARGINS = (SKILL / 'scripts/print_margins.js').read_text(encoding='utf-8')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalized(text):
    return ''.join(c for c in unicodedata.normalize('NFKC', text)
                   if not c.isspace() and c != '\u00ad')


# Run in the same isolated browser / print media as generate-document, not a second renderer.
SLIDE_CHECK = r"""({width, height}) => {
  const slides = [...document.querySelectorAll('.slide')];
  if (!slides.length) throw Error('No .slide elements found');
  const issues = [], pages = [], ids = new Set();
  const visible = e => {
    const s = getComputedStyle(e);
    return s.display !== 'none' && s.visibility !== 'hidden' && s.visibility !== 'collapse' &&
      e.checkVisibility({checkVisibilityCSS: true, checkOpacity: true});
  };
  const outside = (r, b) => r.left < b.left-2 || r.top < b.top-2 ||
    r.right > b.right+2 || r.bottom > b.bottom+2;
  slides.forEach((slide, i) => {
    const label = slide.dataset.page || slide.id || String(i+1);
    const issue = msg => issues.push(`Page ${i+1} [${label}]: ${msg}`);
    if (ids.has(label)) issue('duplicate page identifier');
    ids.add(label);
    if (slide.parentElement.closest('.slide')) issue('nested .slide');
    const b = slide.getBoundingClientRect();
    if (!visible(slide) || Math.abs(b.width-width)>1 || Math.abs(b.height-height)>1)
      issue(`expected ${width}x${height}, got ${b.width}x${b.height}; check box-sizing: border-box`);
    // A valid slide box can still be cropped by a narrower/shorter outer wrapper.
    for (let ancestor = slide.parentElement; ancestor; ancestor = ancestor.parentElement) {
      const s = getComputedStyle(ancestor), r = ancestor.getBoundingClientRect();
      const desc = ancestor.tagName.toLowerCase() + (ancestor.id ? '#'+ancestor.id : '');
      if (s.clipPath !== 'none' || (s.maskImage && s.maskImage !== 'none') || s.clip !== 'auto')
        issue(`ancestor ${desc} uses unsupported clipping/masking`);
      const paint = /\b(paint|strict|content)\b/.test(s.contain);
      const rootStyle = getComputedStyle(document.documentElement);
      // Root overflow (and body's when propagated to the viewport) does not
      // clip printed pages to the screen viewport's height. Inner wrappers do.
      const viewportOverflow = ancestor === document.documentElement ||
        (ancestor === document.body && rootStyle.overflowX === 'visible' && rootStyle.overflowY === 'visible');
      const clipX = paint || (!viewportOverflow && ['hidden','clip','scroll','auto'].includes(s.overflowX));
      const clipY = paint || (!viewportOverflow && ['hidden','clip','scroll','auto'].includes(s.overflowY));
      if (s.display === 'contents' || (!clipX && !clipY)) continue;
      if (s.transform !== 'none') issue(`ancestor ${desc} combines transform and clipping; cannot verify bounds`);
      const left = r.left + ancestor.clientLeft, top = r.top + ancestor.clientTop;
      if (clipX && (b.left < left-1 || b.right > left+ancestor.clientWidth+1))
        issue(`ancestor ${desc} clips slide horizontally`);
      if (clipY && (b.top < top-1 || b.bottom > top+ancestor.clientHeight+1))
        issue(`ancestor ${desc} clips slide vertically`);
    }
    const footers = [...slide.querySelectorAll('footer')].filter(visible)
      .map(e => e.getBoundingClientRect());
    const bodySizes = [], smallBody = [];
    for (const el of [slide, ...slide.querySelectorAll('*')]) {
      if (!visible(el) || el.closest('svg') && el.tagName.toLowerCase() !== 'svg') continue;
      const s = getComputedStyle(el), r = el.getBoundingClientRect();
      const desc = el.tagName.toLowerCase() + (el.className && typeof el.className === 'string'
        ? '.'+el.className.trim().replace(/\s+/g,'.') : '');
      if (r.width && r.height && outside(r,b)) issue(`${desc} outside slide`);
      if (el.clientWidth && el.scrollWidth > el.clientWidth+2) issue(`${desc} horizontal overflow`);
      if (el.clientHeight && el.scrollHeight > el.clientHeight+2 &&
          (el === slide || ['hidden','clip','auto','scroll'].includes(s.overflowY)))
        issue(`${desc} vertical clipping/overflow`);
      for (const node of el.childNodes) {
        if (node.nodeType !== Node.TEXT_NODE || !node.textContent.trim()) continue;
        const range = document.createRange(); range.selectNodeContents(node);
        for (const tr of range.getClientRects()) {
          if (!tr.width || !tr.height) continue;
          if (outside(tr,b)) issue(`${desc} text outside slide`);
          if (!el.closest('footer') && footers.some(f => tr.left < f.right && tr.right > f.left &&
              tr.top < f.bottom && tr.bottom > f.top)) issue(`${desc} text overlaps footer`);
        }
        if (!el.closest('header, footer, label, .note, small, .num, .th, .flow > div > span, .speaker span, [data-role="annotation"]')) {
          const size = parseFloat(s.fontSize);
          bodySizes.push(size);
          if (size < 20) smallBody.push(`${desc}: ${size}px (${node.textContent.trim().slice(0,32)})`);
        }
      }
    }
    pages.push({page:i+1, id:label, text:slide.innerText,
      min_body_font_px: bodySizes.length ? Math.min(...bodySizes) : null,
      small_body_elements: [...new Set(smallBody)]});
  });
  // Visible content outside slides would otherwise add unaccounted pages or leak into output.
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode, el = node.parentElement;
    if (node.textContent.trim() && !el.closest('.slide,style,script') && visible(el) &&
        el.getClientRects().length) issues.push('Visible text outside .slide');
  }
  if (issues.length) throw Error([...new Set(issues)].slice(0,40).join('\n'));
  return {pages, width, height};
}"""


def render_html(source, out, width, height, allow_image_only):
    spec = importlib.util.spec_from_file_location('document_render', DOCUMENT_RENDER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if getattr(module, 'RENDER_API_VERSION', None) != 1:
        raise RuntimeError('generate-document renderer API mismatch: generate-slide requires render API v1')
    args = argparse.Namespace(input=source, out=out, mode='pdf', width=width,
                              max_height=16000, allow_image_only=allow_image_only)
    def check_page(page):
        size = {'width': width, 'height': height}
        try:
            margins = page.evaluate(PRINT_MARGINS, size)
            result = page.evaluate(SLIDE_CHECK, size)
        except PlaywrightError as exc:
            raise ValueError(f'HTML slide validation failed: {exc}') from exc
        result['print_pages'] = margins
        return result

    report = module.render(args, page_check=check_page,
                           pdf_viewport={'width': width, 'height': height})
    check = report.get('metrics', {}).get('page_check') if isinstance(report, dict) else None
    if not isinstance(check, dict) or not isinstance(check.get('pages'), list):
        raise RuntimeError('generate-document renderer API mismatch: metrics.page_check.pages missing')
    return report


def validate_pdf(pdf, width, height, expected=None):
    if pdf.needs_pass:
        raise ValueError('Encrypted PDF requires an unlocked copy; passwords are not accepted here')
    if not 1 <= len(pdf) <= 500:
        raise ValueError('Expected 1..500 PDF pages')
    if expected is not None and len(pdf) != len(expected):
        raise ValueError(f'PDF has {len(pdf)} pages but HTML has {len(expected)} slides')
    first = pdf[0].rect
    result = []
    for i, page in enumerate(pdf):
        rect = page.rect
        if not rect.width or not rect.height or abs(rect.width/rect.height-width/height) > 0.002:
            hint = (f'; HTML requires @page {{ size: {width}px {height}px; margin: 0; }}'
                    if expected is not None else '; use check_file.py for a read-only report')
            raise ValueError(f'Page {i+1}: wrong aspect ratio {rect.width}x{rect.height} pt; expected {width}:{height}{hint}')
        if abs(rect.width-first.width)>0.5 or abs(rect.height-first.height)>0.5:
            raise ValueError(f'Page {i+1}: mixed page sizes are not supported')
        if expected is not None and (abs(rect.width-width*0.75)>1 or abs(rect.height-height*0.75)>1):
            raise ValueError(f'Page {i+1}: PDF paper does not match the HTML canvas at 96 CSS px/in')
        text = page.get_text()
        if expected is not None:
            missing = Counter(normalized(expected[i]['text'])) - Counter(normalized(text))
            if missing:
                raise ValueError(f'Page {i+1}: PDF missing HTML characters {dict(missing)}; inspect fonts/content')
        result.append({'page': i+1, 'size_pt': [rect.width, rect.height],
                       'text_chars': len(text.strip()), 'rotation': page.rotation})
    return result


def rasterize(pdf, directory, pixels):
    directory.mkdir()
    images = []
    for i, page in enumerate(pdf, 1):
        scale = pixels/page.rect.width
        pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csRGB, alpha=False)
        target = directory / f'{i:03d}.png'
        pix.save(target)
        expected_height = round(pixels*page.rect.height/page.rect.width)
        if abs(pix.width-pixels)>1 or abs(pix.height-expected_height)>1:
            raise ValueError(f'Page {i}: unexpected raster dimensions {pix.width}x{pix.height}')
        images.append(target)
    return images


def contact_sheets(images, directory):
    """Up to 12 slides per sheet, bounded memory and legible page-number labels."""
    directory.mkdir()
    sheets = []
    thumb_w = 480
    for start in range(0, len(images), 12):
        group = images[start:start+12]
        with Image.open(group[0]) as im:
            thumb_h = round(thumb_w*im.height/im.width)
        columns = min(2, len(group))
        rows = math.ceil(len(group)/columns)
        sheet = Image.new('RGB', (columns*(thumb_w+16)+16, rows*(thumb_h+40)+16), '#dce2e5')
        draw = ImageDraw.Draw(sheet)
        for j, path in enumerate(group):
            x, y = 16+(j%columns)*(thumb_w+16), 16+(j//columns)*(thumb_h+40)
            with Image.open(path) as im:
                im.thumbnail((thumb_w,thumb_h), Image.Resampling.LANCZOS)
                sheet.paste(im.convert('RGB'), (x,y))
            draw.text((x,y+thumb_h+7), f'{start+j+1:03d} / {len(images):03d}', fill='#182e43')
        name = 'overview.png' if start == 0 else f'overview-{start//12+1:02d}.png'
        target = directory/name
        sheet.save(target)
        sheets.append(target)
    return sheets


def validate_notes(notes, count=None):
    if not isinstance(notes, list) or not all(isinstance(n, str) for n in notes):
        raise ValueError('Notes must be a JSON array of strings, not null or another type')
    if count is not None and len(notes) != count:
        raise ValueError('Notes must contain exactly one string per page')
    # OOXML serializes carriage returns as _x000D_; normalize line endings only,
    # retaining all content, whitespace and the source JSON file unchanged.
    return [n.replace('\r\n', '\n').replace('\r', '\n') for n in notes]


def make_pptx(images, target, width, height, notes=None):
    prs = Presentation()
    prs.slide_width = Inches(13+1/3)
    prs.slide_height = round(prs.slide_width*height/width)
    if notes is not None:
        notes = validate_notes(notes, len(images))
    for i, path in enumerate(images):
        with Image.open(path) as im:
            # Raster dimensions are whole pixels; allow one-pixel rounding on
            # either axis in addition to the PDF aspect tolerance, not arbitrary resizing.
            lower = max(1, im.width-1)/(im.height+1)
            upper = (im.width+1)/max(1, im.height-1)
            if not lower-0.002 <= width/height <= upper+0.002:
                raise ValueError(f'Page {i+1}: image aspect mismatch; refusing to stretch')
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.shapes.add_picture(str(path), 0, 0, width=prs.slide_width, height=prs.slide_height)
        if notes is not None and notes[i]:
            slide.notes_slide.notes_text_frame.text = notes[i]
    with target.open('xb') as stream:
        prs.save(stream)
    # Reopen and verify OOXML structure AND embedded image content in page order.
    check = Presentation(target)
    if len(check.slides)!=len(images):
        raise ValueError('PPTX page-count verification failed')
    for i, slide in enumerate(check.slides):
        if len(slide.shapes)!=1 or slide.shapes[0].shape_type!=MSO_SHAPE_TYPE.PICTURE:
            raise ValueError(f'PPTX page {i+1}: expected one picture')
        shape = slide.shapes[0]
        if (shape.left,shape.top,shape.width,shape.height)!=(0,0,check.slide_width,check.slide_height):
            raise ValueError(f'PPTX page {i+1}: placement mismatch')
        if hashlib.sha256(shape.image.blob).hexdigest()!=digest(images[i]):
            raise ValueError(f'PPTX page {i+1}: image content mismatch')
        if notes is not None and notes[i] and slide.notes_slide.notes_text_frame.text!=notes[i]:
            raise ValueError(f'PPTX page {i+1}: notes mismatch')
    return {'pages': len(check.slides), 'size_emu': [check.slide_width, check.slide_height],
            'image_only': True, 'notes_requested': notes is not None,
            'notes_included': bool(notes and any(notes)),
            'notes_pages': sum(bool(n) for n in notes) if notes else 0,
            'structure_verified': True, 'application_visual_review': 'required'}


def export(args):
    source = args.input.expanduser().resolve(strict=True)
    if source.suffix.lower() not in {'.html','.htm','.pdf'}:
        raise ValueError('Input must be trusted local HTML or PDF; PPTX reverse editing is unsupported')
    width, height = args.size
    if not 320<=width<=4096 or not 240<=height<=4096 or not 640<=args.pixels<=3840:
        raise ValueError('Size: width 320..4096, height 240..4096; pixels 640..3840')
    if args.pixels*height/width>4096:
        raise ValueError('Raster height exceeds 4096; reduce --pixels')
    if args.notes_json is not None and not args.pptx:
        raise ValueError('--notes-json requires --pptx; notes are never exported implicitly')
    notes = (validate_notes(json.loads(args.notes_json.expanduser().read_text(encoding='utf-8')))
             if args.notes_json is not None else None)
    out = args.out.expanduser().absolute()
    out.mkdir(parents=True, exist_ok=False)
    try:
        html_report = None
        pdf_path = out/'slides.pdf'
        if source.suffix.lower() in {'.html','.htm'}:
            html_report = render_html(source, out/'document-render', width, height, args.allow_image_only)
            shutil.copyfile(out/'document-render/document.pdf', pdf_path)
            expected = html_report['metrics']['page_check']['pages']
        else:
            shutil.copyfile(source, pdf_path)
            expected = None
        with pymupdf.open(pdf_path) as pdf:
            pages = validate_pdf(pdf, width, height, expected)
            if notes is not None:
                notes = validate_notes(notes, len(pages))
            images = rasterize(pdf, out/'pages', args.pixels)
        sheets = contact_sheets(images, out/'preview')
        pptx = make_pptx(images, out/'slides.pptx', width, height, notes) if args.pptx else None
        warnings = []
        if not any(p['text_chars'] for p in pages):
            warnings.append('Image-only PDF: text cannot be searched; no OCR was performed')
        if expected:
            for p in expected:
                if p['min_body_font_px'] is not None and p['min_body_font_px']<20:
                    warnings.append(f"Page {p['page']}: body text below 20 CSS px: "
                                    + '; '.join(p['small_body_elements']))
        if html_report:
            warnings.extend(w if isinstance(w, str) else json.dumps(w, ensure_ascii=False, sort_keys=True)
                            for w in html_report['warnings'])
        if source.suffix.lower()=='.pdf':
            warnings.append('PDF input: no HTML geometry/source-text completeness check available')
        files = [pdf_path, *images, *sheets] + ([out/'slides.pptx'] if pptx else [])
        report = {'created_at': datetime.now(timezone.utc).isoformat(),
                  'input': str(source), 'source_sha256': digest(source), 'size_css': [width,height],
                  'raster_width': args.pixels, 'pages': pages, 'pptx': pptx, 'warnings': warnings,
                  'files_sha256': {str(p.relative_to(out)): digest(p) for p in files},
                  'visual_review': 'required', 'pipeline': 'HTML (optional) -> PDF -> PNG -> PPTX (optional)'}
        (out/'render-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    except BaseException:
        shutil.rmtree(out)
        raise
    print(f'Slides exported: {out}\nPages: {len(pages)}; PPTX: {bool(pptx)}; visual review required')
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True, help='New directory; never overwritten')
    p.add_argument('--size', type=int, nargs=2, default=[1280,720], metavar=('WIDTH','HEIGHT'))
    p.add_argument('--pixels', type=int, default=2560, help='PNG width (default 2560; 1920 for smaller files)')
    p.add_argument('--pptx', action='store_true', help='Include pure full-slide-image PPTX')
    p.add_argument('--notes-json', type=Path, help='Explicitly authorized notes only; array in page order')
    p.add_argument('--allow-image-only', action='store_true', help='Permit deliberately textless HTML PDF')
    args = p.parse_args()
    try:
        export(args)
    except Exception as exc:
        p.exit(1, f'Slide export failed: {exc}\n')


if __name__=='__main__':
    main()
