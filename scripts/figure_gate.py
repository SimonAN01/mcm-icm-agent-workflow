"""Enforce a reviewed figures4papers render and a closed inventory for manuscript graphics."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from guard import SKILLS, digest, inventory, require
from quality import meaningful

SKILL = 'scientific-figure-making'
REVISION = 'daa2833f03878454cb9b6ad3f9ecb68acad36ade'
RULES = SKILLS / SKILL
PLAN = 'figure-plan.json'
TYPES = {'.pdf','.svg','.png','.eps','.jpg','.jpeg','.tif','.tiff','.webp','.mps'}
REQUIRED = ('STAGE.md', 'LICENSE', 'NOTICE.md', 'references/api.md', 'references/common-patterns.md',
            'references/demos.md', 'references/design-theory.md', 'references/tutorials.md')


def reject_legacy(root, wd):
    require(not (wd/'nature.json').exists() and not (root/'nature-plan.json').exists(),
            'Legacy graphics project. Rebuild from a clean draft with figure-plan.json and figures4papers')


def request(root, script):
    plan = root / PLAN
    require(plan.is_file() and not plan.is_symlink(), 'Missing figures4papers plan')
    obj = json.loads(plan.read_text())
    backend = obj['backend']
    require(obj.get('skill') == SKILL and backend == 'python',
            'Use scientific-figure-making with Python/Matplotlib in figure-plan.json')
    require(all((RULES / k).is_file() and (RULES / k).stat().st_size for k in REQUIRED),
            'Missing figures4papers skill files')
    require(meaningful(obj['export']) and obj['figures'], 'Define exports and figure claims')
    script = root / script
    require(script.is_file() and not script.is_symlink() and root/'code' in script.resolve().parents
            and script.suffix == '.py', 'Wrong backend or script path')
    sources = {}
    for name,row in obj['figures'].items():
        require(re.fullmatch('[A-Za-z0-9_-]+',name) and meaningful(row['chart']),
                'Invalid figure id or chart description')
        require(all(meaningful(row[k]) for k in ('claim','panels','risk')), 'Incomplete contract for '+name)
        data = root / row['data']
        require(data.is_file() and not data.is_symlink() and data.stat().st_size and
                any(root/k in data.resolve().parents for k in ('results','data')), 'Missing data for '+name)
        sources[name] = digest(data)
    return dict(skill=SKILL,revision=REVISION,backend=backend,script=str(script.relative_to(root)),
                rules=inventory(RULES), plan=digest(plan), sources=sources,
                inputs={k:inventory(root/k) for k in ('code','results','data') if (root/k).exists()})


def render(root, wd, script):
    """Only this explicit command executes a user's reviewed plot program."""
    reject_legacy(root, wd)
    contract = request(root,script)
    src = root / contract['script']
    from PIL import Image  # Matplotlib dependency, only needed by the explicit render command.
    command = [sys.executable,'-B']
    with tempfile.TemporaryDirectory(dir=wd) as tmp:
        dest = Path(tmp)
        subprocess.run(command+[str(src)],cwd=root,env=dict(os.environ,FIGURE_OUT=tmp,MPLBACKEND='Agg'),
                       timeout=1200,check=True)
        require(request(root,script)==contract, 'Rendering changed inputs. Separate plotting from analysis')
        expected = {name+ext for name in contract['sources'] for ext in ('.pdf','.png','.svg')}
        require(set(inventory(dest))==expected, 'Expected exactly PDF, SVG and PNG for every planned figure')
        for name in contract['sources']:
            svg = (dest / (name+'.svg')).read_text()
            require('Matplotlib v' in svg, 'Expected a Matplotlib SVG for '+name)
            require('<text' in svg, 'Editable SVG labels missing for '+name)
            with Image.open(dest/(name+'.png')) as proof:
                require(proof.format == 'PNG' and min(proof.info.get('dpi', (0, 0))) >= 299.9,
                        'Expected a PNG proof at 300 dpi or above for '+name)
                proof.verify()
            fonts = subprocess.check_output(['pdffonts',dest/(name+'.pdf')],timeout=60)
            require(b'Type 3' not in fonts, 'Set pdf.fonttype to 42 for '+name)
            text = subprocess.check_output(['pdftotext',dest/(name+'.pdf'),'-'],timeout=60)
            require(text.strip() and text.count(b'\f')==1,'Missing text or multipage figure '+name)
        out = root/'figures'
        require(not out.is_symlink(),'Linked figure folder')
        out.mkdir(exist_ok=True)
        old = inventory(out)
        require(not set(old)-expected, 'Move unused graphics out of figures/ first')
        if old:
            archive = Path(tempfile.mkdtemp(prefix='prior-figures-',dir=wd))
            shutil.copytree(out,archive,dirs_exist_ok=True)
        for file in dest.iterdir():
            shutil.copyfile(file,out/file.name)
        contract['outputs'] = inventory(out)
        return contract


def verify(root,wd):
    out = root/'figures'
    record = wd/'figures.json'
    reject_legacy(root, wd)
    if not record.exists():
        require(not (root/PLAN).exists() and (not out.exists() or not inventory(out)),
                'Run figures --script with figures4papers before preview')
        return {}
    receipt = json.loads(record.read_text())
    require(receipt.pop('outputs') == inventory(out),'Unregistered or edited figure. Run figures again')
    require(request(root,receipt['script'])==receipt,'Stale figures4papers inputs. Run figures again')
    return receipt['sources']


def check_compiled(root,wd,work,fls):
    names = set(verify(root,wd))
    used = set()
    for line in fls.splitlines():
        if not line.startswith('INPUT '):
            continue
        asset = (work/line[6:]).resolve()
        if asset.suffix.lower() not in TYPES:
            continue
        require(asset.parent==root/'figures' and asset.suffix=='.pdf' and asset.stem in names,
                'Unregistered manuscript graphic: '+asset.name)
        used.add(asset.stem)
    require(names == used,'Unused figures4papers assets: '+str(sorted(names-used)))
    for file in work.rglob('*.tex'):
        tex = '\n'.join(re.split(r'(?<!\\)%',l)[0] for l in file.read_text().splitlines())
        require(not re.search(r'\\(?:begin\s*\{(?:tikzpicture|axis|picture|pspicture|pgfpicture)\}|addplot\b|tikz\b|pgfplot\w*)',tex),
                'Export plots through figures4papers instead of drawing them inline')
