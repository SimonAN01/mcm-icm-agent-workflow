#!/usr/bin/env python3
"""Run one local MCM/ICM workflow. The host agent performs reasoning and edits."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from guard import (BUNDLE, DNA, SKILLS, check_template, compare_draft, digest,
                   fingerprint, inventory, require, validate_bundle)

BUILDS = {'pdflatex': '-pdf', 'xelatex': '-xelatex', 'lualatex': '-lualatex'}
REPORT = 'reports/VERIFY_REPORT.md'
INPUTS = ['data', 'code', 'figures', 'results', 'reports/RESULTS_REPORT.md',
          'reports/ANALYSIS_MODELING_REPORT.md', 'reports/DRAWIO_REPORT.md']


def save(path, obj):
    with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False) as out:
        json.dump(obj, out, ensure_ascii=False, indent=2)
        out.write('\n')
    os.replace(out.name, path)


def snapshot(root):
    result = {}
    for name in INPUTS:
        item = root / name
        require(not item.is_symlink(), 'Linked input: ' + name)
        if item.exists():
            result[name] = inventory(item) if item.is_dir() else digest(item)
    return result


TEAM = re.compile(r'(?m)^([ \t]*\\(?:newcommand|renewcommand|providecommand)\s*\{\\(?:TeamNumber|Team)\}\s*\{)([^{}\r\n]*)(\})')


def team_status(path, fill=False):
    original = path.read_bytes()
    text = original.decode('utf-8')
    matches = list(TEAM.finditer(text))
    if not matches:
        return 'manual-check'
    require(len(matches) == 1, 'Ambiguous team macros. Check the template.')
    m = matches[0]
    value = m[2].strip()
    placeholder = value in ('', '0000', '1111111', 'XXX', 'xxx', '[Team Number]')
    if placeholder and value != 'xxx':
        require(fill, 'Set the team macro to xxx or the actual team number before preflight.')
        updated = text[:m.start(2)] + 'xxx' + text[m.end(2):]
        path.write_bytes(updated.encode('utf-8'))
    return 'placeholder-xxx' if placeholder else 'provided-check-with-team'


def init(root, wd, args):
    template = args.template.resolve(strict=True)
    require(template.suffix == '.tex' and template.is_file(), 'Specify the original .tex entry')
    require(args.tasks > 0, 'Use the actual task count')
    require(not wd.exists(), 'Already initialized. Use status to resume.')
    require(root != template.parent and template.parent not in root.parents,
            'Keep the independent template in a dedicated folder')
    paper = root / 'paper'
    require(paper not in template.parents and wd not in template.parents, 'Independent template required')
    require(not (root / 'paper-dna').exists(), 'Candidate already present')
    main = args.main or template.name
    require(Path(main).name == main and main.endswith('.tex') and not main.startswith('-'),
            'Entry must be a .tex filename in paper/')
    existing = paper.exists()
    if existing:
        inventory(paper)
        require((paper / main).is_file(), 'Existing paper has no matching entry. Use --main.')
    else:
        require(main == template.name, 'New projects keep the original entry name')
        inventory(template.parent)
        shutil.copytree(template.parent, paper, ignore=shutil.ignore_patterns('.git', '.DS_Store'))
    # Only the inherited V3.1 example has this syntax error. Never patch official files.
    bundled = template == BUNDLE / 'main.tex'
    wd.mkdir()
    ref = wd / 'reference'
    ref.mkdir()
    for x in template.parent.iterdir():
        if x.is_file() and x.suffix in ('.cls', '.sty', '.bst', '.clo', '.tex'):
            shutil.copy2(x, ref / x.name)
    if (template.parent / 'sections').is_dir():
        shutil.copytree(template.parent / 'sections', ref / 'sections')
    if bundled:
        old = '\\hfill\\ #\n  #3'
        new = '\\hfill\\ %\n  #3'
        for p in ([ref / template.name] if existing else [ref / template.name, paper / main]):
            text = p.read_text()
            if old in text:
                require(p != paper / main or digest(p) == digest(template),
                        'Do not auto-patch an existing draft')
                p.write_text(text.replace(old, new, 1))
    if existing:
        shutil.copy2(paper / main, wd / 'received-entry.tex')
    team = team_status(paper / main, fill=True)
    return dict(stage='DRAFT', team=team, main=main, ref=template.name, engine=args.engine,
                tasks=args.tasks, template_sha256=digest(template), reference=inventory(ref))


def checked(cmd, cwd, log):
    with log.open('w') as out:
        proc = subprocess.run(cmd, cwd=cwd, stdout=out, stderr=subprocess.STDOUT, timeout=420)
    require(proc.returncode == 0, f'Failed: {cmd[0]}. See {log}')


def validate_pdf(text, pages, placeholder, bundled):
    if placeholder:
        require(re.search(r'\bxxx\b', text), 'Team placeholder missing from rendered PDF')
    for n, total in re.findall(r'(?im)\bPage\s+(\d+)\s+of\s+(\d+)\b', text):
        require(0 < int(n) <= int(total), f'Invalid page header: Page {n} of {total}')
        if bundled:
            require(int(total) == pages, f'Update TotalPages in the draft to {pages}, then verify the TOC')


def build(root, wd, cfg, source, label):
    template = wd / 'reference' / cfg['ref']
    entry = source / cfg['main']
    check_template(template, entry)
    out = Path(tempfile.mkdtemp(prefix=label + '-', dir=wd))
    checked(['bash', SKILLS / '6verity/scripts/writing_check.sh', '--root-dir', root,
             '--paper-dir', source, '--main', entry, '--template-main', template,
             '--problem-count', str(cfg['tasks'])], root, out / 'static.log')
    # Compile a clean sibling copy so ../figures, ../code etc. keep working.
    with tempfile.TemporaryDirectory(prefix='.mcm-build-', dir=root) as tmp:
        # Keep the exact nesting depth of paper/ when resolving relative paths.
        work = Path(tmp)
        shutil.copytree(source, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns('.git'))
        for ext in ('pdf', 'aux', 'log', 'fls', 'fdb_latexmk', 'xdv', 'out', 'toc'):
            (work / entry.with_suffix('.' + ext).name).unlink(missing_ok=True)
        checked(['latexmk', '-norc', BUILDS[cfg['engine']], '-no-shell-escape', '-halt-on-error',
                 '-interaction=nonstopmode', '-file-line-error', './' + entry.name],
                work, out / 'compile.log')
        log = (work / entry.with_suffix('.log').name).read_text(errors='replace')
        require(not re.search(r'undefined (?:references|citations)|(?:Citation|Reference) .+ undefined|Missing character:', log, re.I),
                f'Resolve references or missing characters. See {out}/compile.log')
        pdf = out / 'paper.pdf'
        shutil.copy2(work / entry.with_suffix('.pdf').name, pdf)
    checked(['pdftoppm', '-png', '-r', '128', pdf, out / 'page'], root, out / 'render.log')
    pages = len(list(out.glob('page-*.png')))
    require(pages, 'No rendered pages')
    text = subprocess.check_output(['pdftotext', '-layout', pdf, '-'], timeout=90).decode()
    validate_pdf(text, pages, cfg['team'] == 'placeholder-xxx',
                 cfg['template_sha256'] == digest(BUNDLE / 'main.tex'))
    return dict(dir=out.name, pages=pages, pdf=digest(pdf))


def unchanged(root, wd, cfg):
    require(inventory(wd / 'reference') == cfg['reference'], 'Template reference changed')
    if 'draft' in cfg:
        require(inventory(root / 'paper') == cfg['draft'], 'Frozen draft changed')
        require(snapshot(root) == cfg['inputs'], 'Evidence changed. Revalidate from the draft.')
        require(digest(wd / cfg['before']['dir'] / 'paper.pdf') == cfg['before']['pdf'],
                'Preflight PDF changed')


def advance(root, wd, cfg):
    src, edit = root / 'paper', root / 'paper-dna'
    unchanged(root, wd, cfg)
    if cfg['stage'] == 'DRAFT':
        require(not edit.exists(), 'Refusing to overwrite an existing candidate')
        cfg.update(team=team_status(src / cfg['main']), draft=inventory(src), inputs=snapshot(root))
        cfg['before'] = build(root, wd, cfg, src, 'initial')
        unchanged(root, wd, cfg)
        for stale in (cfg['main'][:-4] + ext for ext in ('.pdf', '.log', '.aux', '.xdv', '.fls', '.toc', '.fdb_latexmk')):
            require(not (src / stale).exists(), 'Use a clean source copy. Move build artifact out of paper/: ' + stale)
        shutil.copytree(src, edit, ignore=shutil.ignore_patterns('.git'))
        cfg['stage'] = 'DNA'
    elif cfg['stage'] == 'DNA':
        candidate = inventory(edit)
        changed, review = compare_draft(src, edit, cfg['main'], wd)
        cfg['after'] = build(root, wd, cfg, edit, 'review')
        unchanged(root, wd, cfg)
        require(candidate == inventory(edit), 'Candidate changed during verification')
        cfg.update(stage='REVIEW', candidate=candidate, changed=changed, review_meaning=review)
        cfg['revision'] = fingerprint([cfg['draft'], cfg['inputs'], candidate, cfg['after']])
    elif cfg['stage'] == 'REVIEW':
        if inventory(edit) != cfg['candidate']:
            cfg['stage'] = 'DNA'
            return advance(root, wd, cfg)
        verify_revision(root, wd, cfg)
        report = root / REPORT
        require(report.is_file(), 'Review still needed: ' + REPORT)
        text = report.read_text()
        require(text.splitlines()[:2] == ['Verdict: PASS', 'Revision: ' + cfg['revision']],
                'Only a PASS report bound to this revision can finish')
        for key in ('Tasks', 'Evidence', 'Changes', 'Layout', 'Rules'):
            require(re.search(r'^' + key + r':[ \t]*\S.+$', text, re.M), 'Review missing: ' + key)
        cfg.update(stage='DONE', report=digest(report))
    else:
        verify_revision(root, wd, cfg)
    return cfg


def verify_revision(root, wd, cfg):
    require(inventory(root / 'paper-dna') == cfg['candidate'], 'Recheck revised candidate')
    require(digest(wd / cfg['after']['dir'] / 'paper.pdf') == cfg['after']['pdf'], 'Final PDF changed')
    if cfg['stage'] == 'DONE':
        require(digest(root / REPORT) == cfg['report'], 'Final report changed')


def show(root, wd, cfg):
    stage = cfg['stage']
    print(stage)
    print("Team:", cfg["team"])
    if cfg["team"] == "placeholder-xxx":
        print("NOT FOR SUBMISSION: replace xxx with the verified control number and recheck.")
    print({'DRAFT': 'Complete the initial paper/ and check each task.',
           'DNA': 'Read ' + str(DNA / 'STAGE.md') + ' and edit only paper-dna/.',
           'REVIEW': 'Inspect changes.diff, comparison.json, rendered pages and evidence. Write ' + REPORT,
           'DONE': 'Deliver paper-dna/ with the verified PDF. No submission was made.'}[stage])
    for name in ('before', 'after'):
        if name in cfg:
            print(name, wd / cfg[name]['dir'] / 'paper.pdf', cfg[name]['pages'], 'pages')
    if 'revision' in cfg:
        print('Revision:', cfg['revision'])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('project', type=Path)
    sub = ap.add_subparsers(dest='action', required=True)
    first = sub.add_parser('init')
    first.add_argument('--template', type=Path, required=True)
    first.add_argument('--engine', choices=BUILDS, required=True)
    first.add_argument('--main')
    first.add_argument('--tasks', type=int, required=True)
    sub.add_parser('advance')
    sub.add_parser('status')
    args = ap.parse_args()
    root = args.project.resolve()
    wd = root / '.mcm'
    state = wd / 'state.json'
    validate_bundle()
    require(not any((root / x).is_symlink() for x in ('.mcm', 'paper', 'paper-dna', 'reports', REPORT)),
            'Use real project paths')
    if args.action == 'init':
        root.mkdir(parents=True, exist_ok=True)
        cfg = init(root, wd, args)
    else:
        cfg = json.loads(state.read_text())
        if args.action == 'advance':
            cfg = advance(root, wd, cfg)
        else:
            unchanged(root, wd, cfg)
            if cfg['stage'] in ('REVIEW', 'DONE'):
                verify_revision(root, wd, cfg)
    if args.action != 'status':
        save(state, cfg)
    show(root, wd, cfg)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError, KeyError) as err:
        sys.exit('BLOCK: ' + str(err))
