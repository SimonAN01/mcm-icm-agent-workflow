"""Inspect a compiled contest PDF locally. Only aggregate measures and page numbers leave the temporary directory."""
import json,gzip,sys,re,statistics as st,collections,tempfile,argparse
from pathlib import Path
from measure import collect
def median(values):
    return round(st.median(values),3) if values else None
def find(pattern,s):return re.search(pattern,s,re.I)
def wc(s):return len(re.findall(r"[A-Za-z]+(?:['-][A-Za-z]+)*",s))
def bodyline(a,w):
    x,y,r,z,font,b,s=a
    return (r-x>.43*w and wc(s)>=8 and 8<=z<=15.1 and len(s)<220 and not find(r'^(?:fig(?:ure)?|table)\.?\s*\d+|\. \. \.|\.{4,}|https?:',s))
def join(rows):
    return re.sub(r'(?<=[a-z])- (?=[a-z])','',' '.join(r[-1] for r in rows))
def split(rows,w):
    # Use a paper's own prevalent baseline pitch and both horizontal edges.
    if len(rows)<4:return []
    left=st.quantiles([a[0] for a in rows],n=5,method='inclusive')[0]
    right=st.quantiles([a[2] for a in rows],n=5,method='inclusive')[-1]
    lead=median([b[1]-a[1] for a,b in zip(rows,rows[1:]) if 9<b[1]-a[1]<20]) or 14
    out=[];para=[]
    for a in rows:
        if para:
            prev=para[-1];gap=a[1]-prev[1]
            if gap>1.32*lead or (a[0]>left+8 and prev[0]<=left+5) or (prev[2]<right-22 and find(r'[.?!:]$',prev[-1])) or gap<5:
                out.append(para);para=[]
        para.append(a)
    if para:out.append(para)
    return [r for r in out if wc(join(r))>=26 and len(r)>=2]
def sentences(s):
    s=re.sub(r'\b(Fig|Dr|Eq|i\.e|e\.g|et al)\.',r'\1§',s,flags=re.I)
    return [x.replace('§','.') for x in re.split(r'(?<=[.?!])\s+(?=[A-Z“0-9])',s) if 4<=wc(x)<=80]
def role(t):
    # Only explicit sentence openings, never classifications of scientific validity.
    if find(r'^(?:we|our team)\b',t):return 'we'
    if find(r'^(?:fig(?:ure)?\.?|table|as (?:shown|seen|illustrated)|from (?:fig|table))',t):return 'visual'
    if find(r'^(?:the |our |these |this )?(?:results?|findings?|simulations?|model|analysis|estimates?|data|experiment)\b',t):return 'evidence'
    if find(r'^(?:if |when |under |given |assuming |for a |in the case |as the )',t):return 'condition'
    if find(r'^(?:however|although|whereas|while|in contrast|despite|but |yet |nevertheless|unlike)',t):return 'contrast'
    if find(r'^(?:therefore|thus|consequently|as a result|hence|this (?:means|suggests|implies|indicates))',t):return 'inference'
    if find(r'^(?:first|next|then|finally|second|third|for (?:task|problem|question))',t):return 'step'
    if find(r'^to [a-z]+ ',t):return 'purpose'
    if find(r'^(?:this|these|such|it |they |the above)',t):return 'reference'
    return 'other'
def profile(pages,body=None):
    data=[]; paragraphs=[]; header=collections.Counter(); fonts=collections.Counter(); samples=[];figs=[]
    for i,p in enumerate(pages,1):
        w,h=p['w'],p['h']; lines=p['lines']
        rows=[a for a in lines if .085*h<a[1]<.94*h]
        dd=dict(page=i,pt=[w,h],ink=p['ink'],chromatic=p['color'],lines=len(rows),caps=[],head=[],prose=0)
        data.append(dd)
        if body is not None and i not in body and i!=1:continue
        if body is None and i!=1 and find(r'\b(?:contents|report on use of ai|references|appendix)\b',join(rows)[:95]):continue
        if i==1:
            for a in rows:
                if a[1]<.34*h and 3<=wc(a[-1]) and 13<=a[3]<=29 and abs((a[0]+a[2])/2-w/2)<25 and not find('summary sheet|team control',a[-1]):header[round(a[3],1)]+=len(a[-1])
        prose=[a for a in rows if bodyline(a,w)]
        dd['prose']=len(prose)
        if i>1:
            for a in prose:fonts[a[3],a[4]]+=wc(a[-1])
            samples.extend((i,w,h,a) for a in prose)
            for a in rows:
                m=find(r'^(Figure|Fig\.?|Table)\s*(\d+(?:\.\d+)*)(?:\s*[:.：\-–]|\s+[A-Z])',a[-1])
                if m and 7<a[3]<15 and len(a[-1])>=10 and not find(r'\d\s+(?:Shows|Illustrates|Is |Presents|Reveals|Displays)',a[-1]):
                    kind='T' if m[1].lower()=='table' else 'F'
                    centered=abs(a[0]+a[2]-w)<20
                    dd['caps'].append([kind,m[2],a[3],round(a[1]/h,3),int(centered)])
                    if kind=='F':figs.append([i,m[2],a[3],int(centered)])
                if a[3]>=11.5 and len(a[-1])<86 and a[5]>len(a[-1])*.6 and (find(r'^\d+(?:\.\d+)*\s+[A-Z]',a[-1]) or find('^(?:introduction|assumptions|sensitivity analysis|conclusion|model evaluation|our work)',a[-1])):
                    dd['head'].append(a[3])
        blocks=[a for a in rows if (a[2]-a[0]>.17*w and wc(a[-1])>=4 and 8<a[3]<14 and not find(r'^(?:keywords|fig(?:ure)?\.?\s*\d+\s*[:.]|table\s*\d+\s*[:.])|\. \. \.|\.{4,}',a[-1]))]
        for par in split(blocks,w):
            s=join(par);ss=sentences(s)
            if len(ss)<2 or len(ss)>15 or not find(r'[.?!][”"]?$',s) or not re.match('[A-Z“"]',s):continue
            paragraphs.append(dict(p=i,y=round(par[0][1]/h,3),words=wc(s),lengths=[wc(x) for x in ss],order=[role(x) for x in ss],bold=round(sum(x[5] for x in par)/sum(len(x[-1]) for x in par),3)))
    f=fonts.most_common(1)
    z,name=f[0][0] if f and len(samples)>=40 else (None,None)
    support=[a for a in samples if z and abs(a[3][3]-z)<.4 and a[3][2]-a[3][0]>.6*a[1]]
    lead=[b[3][1]-a[3][1] for a,b in zip(support,support[1:]) if a[0]==b[0] and .95*z<=b[3][1]-a[3][1]<1.7*z]
    def pct(xs):return round(st.quantiles(xs,n=5,method='inclusive')[0]*100,2) if len(xs)>=24 else None
    title=header.most_common(1)
    return dict(prose_pt=z,font=name,title_pt=title[0][0] if title else None,baseline_pt=median(lead) if len(lead)>=18 else None,left_pct=pct([a[0]/w for i,w,h,a in support]),right_pct=pct([1-a[2]/w for i,w,h,a in support]),caption_pt=median([a[2] for a in figs]),head_pt=median([z for p in data for z in p['head']]),figures=len(figs),centered=sum(a[3] for a in figs),pages=data,paragraphs=paragraphs)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('pdf',type=Path);ap.add_argument('--json',type=Path);args=ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        collect(args.pdf,Path(tmp))
        result=profile(json.load(gzip.open(next(Path(tmp).glob('*.gz')))))
    if args.json:
        with args.json.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=1)
    print({k:v for k,v in result.items() if k not in ['pages','paragraphs']})
    print('Pages',len(result['pages']),'paragraph candidates',len(result['paragraphs']))
    print('Check visually: low-ink pages', [r['page'] for r in result['pages'] if r['ink']<.04])
