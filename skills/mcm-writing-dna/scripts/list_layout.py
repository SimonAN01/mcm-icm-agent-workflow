"""Detect repeated list markers and measure first and continuation lines in a PDF.
Uses a text layer, not OCR. Coordinates in PDF points from the top left."""
import re, unicodedata as ud
from pathlib import Path
import pymupdf as fitz

def norm(s):
    return ud.normalize('NFKC',s).strip()
def extract(path):
    pages=[]
    with fitz.open(path) as doc:
        for p in doc:
            w,h=p.rect.width,p.rect.height
            rows=[]
            for block in p.get_text('dict',flags=0)['blocks']:
                for line in block.get('lines',[]):
                    if line['dir'][0]<0.99:continue
                    for sp in line['spans']:
                        x,y=sp['origin'];sz=sp['size'];text=norm(sp['text'])
                        if not(text and 6<=sz<=21 and .05*h<y<.96*h and 10<x<.95*w and sp.get('alpha',255)>50):continue
                        rows.append([round(y,2),round(x,2),round(sp['bbox'][2],2),round(sz,2),int(bool(sp['flags']&16)),text])
            bands=[]
            for a in sorted(rows):
                if not bands or a[0]-bands[-1][0][0]>2.6:bands.append([])
                bands[-1].append(a)
            lines=[]
            for group in bands:
                g=sorted(group,key=lambda a:a[1])
                if g[0][1]>.46*w:continue
                # Ignore remote fragments starting left of the actual text when they are watermark debris.
                if len(g)>1 and g[1][1]-g[0][2]>65 and re.match('[微公众微信号数学模型]',g[0][5]):g=g[1:]
                text=' '.join(a[5] for a in g)
                if not text:continue
                lines.append([g[0][0],g[0][1],g[-1][2],g[0][3],g[0][4],text,[[a[1],len(a[5]),a[4]] for a in g[:10]]])
            pages.append([round(w,1),round(h,1),lines])
    return pages

BUL=r'[•●▪◦‣◆♦▶▷▸➢➤✓✔⚫■○●□❖★\uf0b7\uf0d8\uf03d\uf076\uf06c\uf06e\uf0a7\uf0fc\uf0e0\uf0a8–—-]'
PAT=re.compile(r'^(?P<m>'+BUL+r'|\(\s*\d{1,2}\s*\)|\d{1,2}\s*[.)]|\(\s*[a-h]\s*\)|[a-h]\)|(?:Assumption|Step|Task|Problem|Case|Priority|Recommendation)\s+\d{1,2}\s*[:.])\s*(?P<t>.+)$')
def detect(page):
    w,h,rows=page
    hits=[];heads=[]
    for j,(y,x,r,z,b,s,spans) in enumerate(rows):
        if not (.075*h<y<.94*h and .045*w<x<.35*w and 8<=z<=18):continue
        if b and z>=11 and re.match(r'^\d+(?:\.\d+){1,3}\s+[a-zA-Z]',s) and len(s)<85:heads.append(y)
        m=PAT.match(s)
        if not m:continue
        marker=''.join(m['m'].split());t=m['t']
        if not re.match(r'^[A-Za-z“"\u4e00-\u9fff]',t) or re.search(r'\.{3}|\. \. \.|https?://',t) or len(re.findall('[A-Za-z]{2,}|[一-鿿]',t))<2:continue
        if re.fullmatch(BUL,marker):kind='bullet';val=None;key=marker
        elif marker[0].isupper():kind='label';key=re.sub('[^A-Za-z]','',marker);val=int(re.search(r'\d+',marker)[0])
        elif re.search('[a-h]',marker):kind='number';key='letter';val=ord(re.search('[a-h]',marker)[0])-96
        else:kind='number';key=re.sub(r'\d+','N',marker);val=int(re.search(r'\d+',marker)[0])
        if kind!='label' and z>13.6:continue
        if kind=='number' and (val==0 or val>25 or (x<.12*w and b and len(t)<40 and not t.endswith(('.',':')))):continue
        end=0;tx=None;bold=None
        for sx,n,sb in spans:
            if end==m.start('t'):tx=sx;bold=bool(sb);break
            end+=n+1
        if tx is not None and tx-x>58 and kind!='label':continue
        wrap=None
        if j+1<len(rows):
            ny,nx,nr,nz,nb,ns,_=rows[j+1]
            if 8<ny-y<20 and r>.73*w and nr-nx>45 and not PAT.match(ns) and abs(nz-z)<2.5:wrap=nx
        hits.append(dict(i=j,y=y,x=x,text_x=tx,wrap_x=wrap,bold=bold,kind=kind,marker=marker,key=key,value=val))
    groups=[]
    for a in hits:
        for g in reversed(groups):
            prev=g[-1]
            if a['key']!=prev['key'] or abs(a['x']-prev['x'])>4 or not 8<a['y']-prev['y']<164:continue
            if a['value'] is not None and a['value']!=prev['value']+1:continue
            if any(prev['y']<y<a['y'] for y in heads):continue
            if any(re.match(r'^(?:Figure|Table)\s+\d|^(?:Strengths|Weaknesses)\b',v[5]) for v in rows[prev['i']+1:a['i']]):continue
            g.append(a);break
        else:groups.append([a])
    return [g for g in groups if len(g)>=2]
def headings(pages, allowed=None):
    """Visual candidates only. A bold line does not reveal its LaTeX command."""
    out=[]
    for i,(w,h,rows) in enumerate(pages,1):
        if allowed is not None and i not in allowed:continue
        for j,(y,x,r,z,b,t,spans) in enumerate(rows):
            if not (b and 10.5<=z<=20 and .075*h<y<.94*h and .065*w<x<.22*w):continue
            if not 3<len(t)<86 or re.search(r'\.{2}|\.\s+\.|\s\d+$',t):continue
            num=re.match(r'^(\d{1,2}(?:\.\d{1,2}){0,2})\.?\s+[A-Za-z]',t)
            if num and (z>=13.7 or '.' in num[1]) and not t.endswith(('.',':')):
                kind='level_'+str(1+num[1].count('.'))
            elif (len(t)<52 and all(a[2] for a in spans) and
                  re.fullmatch(r'[A-Z][a-zA-Z /,&-]+[:?]?',t) and
                  not re.match(r'^(?:Team|Page|Contents|Table|Figure|References|Appendix|Summary|Keywords|Problem Chosen)\b',t) and
                  j+1<len(rows) and 8<rows[j+1][0]-y<40 and
                  len(rows[j+1][5])>25 and rows[j+1][1]<.25*w):
                kind='local_bold'
            else:continue
            out.append(dict(page=i,kind=kind,i=j,x=x,y=y))
    return out

def scan(pages,allowed=None):
    out=[]
    for i,page in enumerate(pages,1):
        if allowed is not None and i not in allowed:continue
        if allowed is None and re.search(r'\b(?:References|Contents|Bibliography|Report on Use of AI|Appendix)\b',' '.join(x[5] for x in page[2][:5])):continue
        for g in detect(page):
            out.append(dict(page=i,kind=g[0]['kind'],items=g))
    return out
if __name__=='__main__':
    import sys
    pages=extract(Path(sys.argv[1]))
    for row in headings(pages):
        print(row['page'],row['kind'],row['x'],row['y'])
    for g in scan(pages):
        print(g['page'],g['kind'],len(g['items']),[(a['marker'],a['x'],a['text_x'],a['wrap_x']) for a in g['items']])
