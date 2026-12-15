"""Rebuild the annotated teaching figure from case 09. Standard library only."""
from pathlib import Path
import csv,html,sys
src=Path(__file__).resolve().parents[1]/'assets'
rows=list(csv.DictReader((src/'sensitivity.csv').open()))
xs=[int(r['k']) for r in rows]
pairs=[[float(r[k]) for r in rows] for k in ('consistency_pct','certainty')]
assert xs==[5,10,15,20,25] and pairs[0][2:]==[98.5]*3 and pairs[1][-1]==.65
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 538" width="1120" height="538" role="img" aria-label="Consistency levels off at k=15, while certainty keeps increasing."><rect width="100%" height="100%" fill="white"/>']
ink='#152b3a';blue='#186987';warm='#a84418';muted='#435765'
def text(x,y,label,size=19,color=ink,weight=400,align='start'):
    s.append(f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{color}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{weight}">{html.escape(str(label))}</text>')
def line(x,y,X,Y,c,sw=1,dash='none'):
    s.append(f'<line x1="{x}" x2="{X}" y1="{y}" y2="{Y}" stroke="{c}" stroke-width="{sw}" stroke-dasharray="{dash}"/>')
text(36,43,'Consistency levels off at k = 15, while certainty continues to rise',30,ink,700)
text(36,79,'Five tested settings of the elimination constraint. Each marker represents one reported setting.',19,muted)
for i,(left,title,low,high,ticks) in enumerate([(102,'A    Consistency rate (%)',97,99,[97,97.5,98,98.5,99]),(654,'B    Average certainty index',.56,.68,[.56,.59,.62,.65,.68])]):
    text(left-62,132,title,22,ink,700)
    X=lambda k:left+19.5*(k-5)
    Y=lambda v:382-202*(v-low)/(high-low)
    for tick in ticks:
        line(left,Y(tick),X(25),Y(tick),'#d4dfe3',1.3)
        text(left-12,Y(tick)+6,format(tick,'.1f' if i==0 else '.2f'),17,muted,400,'end')
    line(X(15),173,X(15),382,warm,2,'6 5')
    vals=pairs[i]
    for j,k in enumerate(xs):
        x=X(k);y=Y(vals[j])
        if j:line(X(xs[j-1]),Y(vals[j-1]),x,y,blue,3)
        if k==15:s.append(f'<rect x="{x-7}" y="{y-7}" width="14" height="14" fill="{warm}" stroke="white" stroke-width="2"/>')
        else:s.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{blue}" stroke="white" stroke-width="2"/>')
        text(x,409,k,18,warm if k==15 else ink,700 if k==15 else 400,'middle')
        if k in (5,15,25):text(x+(-10 if k==15 else 21 if k==5 else 0),y+(19 if k==5 and i==1 else -5 if k==5 else -15),vals[j],18,warm if k==15 else blue,700,'end' if k==15 else 'start' if k==5 else 'middle')
    s.append(f'<rect x="{X(15)-7}" y="{Y(vals[2])-7}" width="14" height="14" fill="{warm}" stroke="white" stroke-width="2"/>')
    text(left+195,444,'Constraint parameter k',19,ink,400,'middle')
line(36,466,1080,466,'#bccbd0')
text(36,493,'The square marks the selected setting. Segments connect tested values only. The vertical scales differ.',17,muted)
text(36,520,'Source: 2026 MCM C, team 2602555, Table 8, PDF p. 19. Redrawn from reported values for editorial study.',16,muted)
s.append('</svg>')
out=Path(sys.argv[1])
with out.open('x',encoding='utf-8') as f:f.write('\n'.join(s))
