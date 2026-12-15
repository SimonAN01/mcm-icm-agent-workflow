"""Run with a private temporary directory. The cache contains copyrighted source text."""
from pathlib import Path
import csv,sys,gzip,json,re,unicodedata
import pymupdf as pdf
import numpy as np
def collect(f,where):
    target=where/(f.stem+'.json.gz')
    if target.is_file():return
    pdf.TOOLS.mupdf_display_errors(False);pdf.TOOLS.mupdf_display_warnings(False)
    pages=[]
    with pdf.open(f) as doc:
        for p in doc:
            w,h=p.rect.width,p.rect.height
            lines=[]
            for b in p.get_text('dict',flags=0)['blocks']:
                for l in b.get('lines',[]):
                    if l['dir'][0]<0.99:continue
                    spans=[s for s in l['spans'] if s.get('alpha',255)>30 and s['size']>3 and s['color']!=0xffffff and s['text'].strip()]
                    if not spans:continue
                    best=max(spans,key=lambda s:len(s['text'].strip()))
                    s=unicodedata.normalize('NFKC',' '.join(s['text'].strip() for s in spans))
                    if len(s)<2:continue
                    x,_,r,_=l['bbox']
                    lines.append([round(x,1),round(best['origin'][1],1),round(r,1),round(best['size'],1),best['font'],sum(len(z['text'].strip()) for z in spans if z['flags']&16),s])
            lines.sort(key=lambda r:(round(r[1]),r[0]))
            # Raster measurements also cover flattened pages. Exclude running headers and edges.
            pix=p.get_pixmap(matrix=pdf.Matrix(.62,.62),alpha=False,annots=False)
            im=np.frombuffer(pix.samples,dtype='uint8').reshape(pix.height,pix.width,3).astype('int16')
            a=im[int(.085*len(im)):int(.94*len(im)),int(.06*pix.width):int(.94*pix.width)]
            mx=a.max(axis=2);mn=a.min(axis=2)
            ink=(mn<216)
            bands=[int(x.sum()) for x in np.array_split(ink,16)]
            pages.append(dict(w=round(w,1),h=round(h,1),lines=lines,ink=round(float(ink.mean()),4),color=round(float(((mx-mn>32)&ink).sum())/max(1,int(ink.sum())),4),bands=bands))
    with gzip.open(target,'wt') as out:json.dump(pages,out,ensure_ascii=False)
