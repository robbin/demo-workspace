# /// script
# requires-python = ">=3.12"
# dependencies = ["pymupdf>=1.26,<2", "python-pptx==1.0.2"]
# ///
"""Read-only PDF/PPTX structural inspection, including files with the wrong target aspect ratio."""
import argparse
import json
from pathlib import Path

import pymupdf
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


def inspect_file(path, size=(1280,720)):
    source = path.expanduser().resolve(strict=True)
    width,height = size
    if width<=0 or height<=0:
        raise ValueError('Target width and height must be positive')
    report = {'input': str(source), 'read_only': True, 'target_aspect': [width,height],
              'issues': [], 'visual_review': 'required'}
    if source.suffix.lower()=='.pdf':
        with pymupdf.open(source) as pdf:
            report.update(format='pdf', pages=len(pdf), encrypted=bool(pdf.needs_pass))
            if pdf.needs_pass:
                report['issues'].append('PDF is encrypted; page details require an unlocked copy')
                return report
            pages = []
            for i,page in enumerate(pdf,1):
                rect=page.rect
                ok=bool(rect.height) and abs(rect.width/rect.height-width/height)<=0.002
                pages.append({'page':i,'size_pt':[rect.width,rect.height],
                              'text_chars':len(page.get_text().strip()), 'rotation':page.rotation,
                              'matches_target_aspect':ok})
                if not ok:
                    report['issues'].append(f'Page {i}: does not match target aspect')
            report['page_details']=pages
            sizes=sorted({tuple(p['size_pt']) for p in pages})
            report['page_sizes_pt']=sizes
            if len(sizes)>1:
                report['issues'].append('Mixed page dimensions')
            if not pages:
                report['issues'].append('No pages')
    elif source.suffix.lower()=='.pptx':
        prs=Presentation(source)
        report.update(format='pptx',pages=len(prs.slides),
                      size_emu=[prs.slide_width,prs.slide_height],
                      application_visual_review='required')
        if not prs.slide_height or abs(prs.slide_width/prs.slide_height-width/height)>0.002:
            report['issues'].append('Presentation does not match target aspect')
        pages=[]
        for i,slide in enumerate(prs.slides,1):
            pictures=[s for s in slide.shapes if s.shape_type==MSO_SHAPE_TYPE.PICTURE]
            full=(len(slide.shapes)==1 and len(pictures)==1 and
                  (pictures[0].left,pictures[0].top,pictures[0].width,pictures[0].height)==
                  (0,0,prs.slide_width,prs.slide_height))
            pages.append({'page':i,'shapes':len(slide.shapes),'pictures':len(pictures),
                          'single_full_slide_picture':full,'has_notes':slide.has_notes_slide})
        report['page_details']=pages
        if not pages:
            report['issues'].append('No slides')
    else:
        raise ValueError('Read-only inspection accepts PDF or PPTX; HTML checks use export.py in a new working directory')
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,required=True)
    p.add_argument('--size',type=int,nargs=2,default=[1280,720])
    args=p.parse_args()
    try:
        print(json.dumps(inspect_file(args.input,args.size),ensure_ascii=False,indent=2))
    except Exception as exc:
        p.exit(1,f'Inspection failed: {exc}\n')


if __name__=='__main__':
    main()
