"""Read-only comparison of two source trees. Not a TeX/Typst parser or a fact checker."""
import argparse,hashlib,re,sys
from pathlib import Path
NUM=r'(?:[+−-]\s*)?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?(?:\s*(?:\\?%|percentage points?\b|percent\b|°[CF]|kg|[kMGT]?Wh|[kmc]?m(?:\^?[23])?|[kM]?W|[km]?g|s|h|days?|hours?|years?|USD|dollars?)(?!\w))?'
MATH=r'(?s)(?<!\\)\$\$.*?(?<!\\)\$\$|(?<!\\)\$.*?(?<!\\)\$|\\\(.*?\\\)|\\\[.*?\\\]|\\begin\{(equation\*?|align\*?|gather\*?|multline\*?|displaymath|math|tabular\*?|table\*?|figure\*?|lstlisting|verbatim|algorithm\*?)\}.*?\\end\{\1\}|\x60\x60\x60.*?\x60\x60\x60'
TEX=r'\\(?:[a-zA-Z]+|.)'
LOCK=r'\\(?:input|include|includegraphics|label|(?:auto|eq|page|c|C)?ref|[a-zA-Z]*cite[a-zA-Z]*|url|href|begin|end|bibliography|documentclass|usepackage|setmainfont|setsansfont|setmonofont|geometry|vspace|hspace|tocentry|(?:sub)*section|chapter|caption|pagestyle)\*?(?:\s*\[[^\]]*\])*\s*\{(?:[^{}]|\{[^{}]*\})*\}|\\(?:newcommand|renewcommand|providecommand)\*?\{\\\w+\}|(?m:^\s*\\(?:tocentry|titleformat|titlespacing|setlength|lstset|fancyhead|fancyfoot|newgeometry|def|setcounter|renewcommand|newcommand(?!\{\\SummaryText\})).*$)'
TYP=r'(?m:^[ \t]*(?:=+ |#(?:set|show|import|include|toc-entry|let(?!\s+summary-placeholder))\b).*?$)|#[\w-]+|@[\w.:-]+|<[-\w.:]+>|"[^"\n]+\.(?:png|jpg|pdf|svg|typ|bib)"'
RISK=r'\b(?:fair\w*|unfair\w*|recorded|future|historical|observed|rank rule|percentage rule|not|never|no|only|except|unless|may|might|could|at least|at most|up to|within|under|without|always|guarantee\w*|prov(?:e|es|ed|en)|optimal\w*|caus\w*|significant\w*|assum\w*|estimated?|predict\w*|increas\w*|decreas\w*|lower|higher|before|after|confidence|prediction interval|independent\w*|relative|baseline|test set|training set|out.of.sample|per|more|less|fewer|between|exceed\w*|above|below|must|shall|should)\b'
def tokens(pattern,s):return [m.group() for m in re.finditer(pattern,s)]
def inventory(root):
    entries={}
    for f in root.rglob('*'):
        rel=f.relative_to(root)
        if '.git' in rel.parts:continue
        if f.is_symlink():raise ValueError('Check linked resources separately: '+str(rel))
        if f.is_file():entries[rel.as_posix()]=hashlib.sha256(f.read_bytes()).digest()
    return entries
def compare(old,new,allow):
    if old==new or old in new.parents or new in old.parents:raise ValueError('use separate non-nested source trees')
    a,b=inventory(old),inventory(new)
    if not a or not b:raise ValueError('empty source tree')
    for name in allow:
        if name not in a or Path(name).suffix.lower() not in ('.tex','.typ','.md','.txt'):raise ValueError('invalid edit path: '+name)
    failures=[];review=[];changed=[]
    for name in sorted(a.keys()|b.keys()):
        if a.get(name)==b.get(name):continue
        changed.append(name)
        if name not in allow or name not in b:failures.append((name,'protected file or tree change'));continue
        s,t=[(p/name).read_bytes().decode() for p in (old,new)]
        rules={'numbers and common units':NUM,'math, tables or code':MATH,'brackets and controls':r'[{}\[\]$%&#]','references':r'\[[0-9, –-]+\]|https?://\S+'}
        if name.lower().endswith('.tex'):rules.update(commands=TEX,arguments=LOCK)
        if name.lower().endswith('.typ'):rules.update(typst=TYP)
        for label,pattern in rules.items():
            if tokens(pattern,s)!=tokens(pattern,t):failures.append((name,label))
        if tokens(RISK,s.lower())!=tokens(RISK,t.lower()):review.append(name)
    return changed,failures,review
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('baseline',type=Path);ap.add_argument('candidate',type=Path)
    ap.add_argument('--allow',action='append',default=[],help='Exact relative prose path. Repeat for each.')
    args=ap.parse_args()
    try:changed,failures,review=compare(args.baseline.resolve(strict=True),args.candidate.resolve(strict=True),args.allow)
    except (ValueError,OSError) as err:print(err,file=sys.stderr);return 2
    print('Changed:',', '.join(changed) or 'none')
    for name,kind in failures:print('BLOCK',name,kind)
    for name in review:print('REVIEW meaning and scope:',name)
    print('Always review the full diff, symbols, units, result assignments, claims, template and compiled pages.')
    return 1 if failures else 3 if review else 0
if __name__=='__main__':sys.exit(main())
