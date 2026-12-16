"""Physical page accounting and evidence checks on rendered contest papers."""
import json
import re
import unicodedata
from guard import digest, require

PLAN = 'layout.json'
REVIEW = 'reports/PAGE_REVIEW.json'


def defaults(tasks, bundled=False):
    sections = ['Introduction', 'Assumptions and Justifications']
    if bundled:
        sections += ['Model Design and Methodology', 'Solution and Results']
    else:
        sections += ['Notations', 'Data Preparation']
        sections += [f'Model {i}' for i in range(1, tasks + 1)]
    sections += ['Sensitivity Analysis', 'Strengths and Weaknesses', 'Conclusions']
    # Reserve one page each for the summary, contents, memorandum and references.
    limit = 25
    return dict(sections=sections, body_pages=[1, limit - 4], limit=limit, memo='Memorandum',
                memo_pages=[1, 1], references='References', ai='Report on Use of AI Tools',
                rules='', variation='')


def norm(x):
    return ' '.join(unicodedata.normalize('NFKC', x).casefold().split())


def meaningful(x):
    return isinstance(x, str) and len(norm(x)) >= 8 and not re.match(
        r'(?i)^(todo|tbd|placeholder|待填|待核|未完成|<)', x.strip())


def match(line, title):
    # Ignore contents entries, including dotted leaders rendered as spaced dots.
    if re.search(r'(?:\.\s*){3}|\.{2,}|…', line):
        return False
    text = norm(re.sub(r'^\s*\d+(?:\.\d+)*\.?\s+', '', line))
    t = norm(title)
    return text == t or any(text.startswith(t + sep) for sep in ('. ', ': ', ' — ', ' – ', ' - '))


def span(value, bounds, label):
    require(isinstance(bounds, list) and len(bounds) == 2 and
            all(type(n) is int for n in bounds) and 1 <= bounds[0] <= bounds[1],
            'Invalid page range for ' + label)
    return [] if bounds[0] <= value <= bounds[1] else [f'{label}: {value} pages outside {bounds}']


def measure(text, plan, tasks, bundled=False):
    pages = text.rstrip('\f').split('\f')
    lines = [(i, line.strip()) for i, page in enumerate(pages, 1)
             for line in page.splitlines() if line.strip()]
    errors = []
    standard = defaults(tasks, bundled)
    sections = plan['sections']
    require(isinstance(sections, list) and sections and all(isinstance(x, str) and x.strip()
            for x in sections) and len(set(sections)) == len(sections), 'Invalid section anchors')
    require(meaningful(plan['rules']), 'Set layout.json rules to the applicable source and page scope')
    if any(plan[k] != standard[k] for k in ('sections', 'body_pages', 'limit')):
        require(meaningful(plan['variation']), 'Document the task, user or template exception in variation')
    require(isinstance(plan['references'], str) and plan['references'].strip(), 'References heading required')
    require(type(plan['limit']) is int and plan['limit'] > 0, 'Invalid counted limit')

    def locate(title, start=0):
        for k in range(start, len(lines)):
            if match(lines[k][1], title):
                return k
        raise ValueError('Missing or out-of-order PDF heading: ' + title)

    toc = locate('Contents') if not any(match(s,'Table of Contents') for _,s in lines) else locate('Table of Contents')
    require(lines[toc][0] == 2, 'Expected one summary sheet before contents')
    require('summary' in norm(pages[0]), 'Missing summary sheet')
    order = {}
    pos = toc
    for title in sections:
        pos = locate(title, pos + 1)
        order[title] = lines[pos][0]
    start = order[sections[0]]
    tails = {k: locate(plan[k], pos + 1) for k in ('references','memo','ai') if plan[k]}
    end = min(tails.values())
    # Count a partial last page only when actual body material precedes the next heading.
    def last_before(index):
        i = lines[index][0]
        words = ' '.join(l for p,l in lines[:index] if p == i and not
                         re.fullmatch(r'(?i)(?:team\s*#?\s*(?:xxx|\d+)\s*)?(?:page\s*\d+(?:\s*of\s*\d+)?)?|\d+',l))
        return i if words.strip() else i - 1

    stop = last_before(end)
    counted = len(pages)
    if 'ai' in tails:
        require(tails['ai'] == max(tails.values()), 'AI report must follow all counted sections')
        counted = last_before(tails['ai'])
        require(counted < lines[tails['ai']][0], 'Start the excluded AI report on a fresh page')
    if counted > plan['limit']:
        errors.append(f"Counted pages {counted} exceed limit {plan['limit']}")
    errors += span(stop - start + 1, plan['body_pages'], 'Body')
    memo = 0
    if 'memo' in tails:
        k = tails['memo']
        nxt = [v for v in tails.values() if v > k]
        memo = (last_before(min(nxt)) if nxt else counted) - lines[k][0] + 1
        errors += span(memo, plan['memo_pages'], 'Memo')
    figures = {}
    for p, line in lines:
        m = re.match(r'^(?:Figure|Fig\.)\s+(\d+)\s*[:.]\s+', line)
        if m and start <= p <= stop:
            require(m[1] not in figures, 'Duplicate figure caption ' + m[1])
            figures[m[1]] = p
    return dict(physical=len(pages), counted=counted, body=[start,stop], body_pages=stop-start+1,
                memo_pages=memo, sections=order, tails={k:lines[v][0] for k,v in tails.items()},
                figures=figures, errors=errors)


def checklist(key, layout, tasks):
    return dict(preview=key, tasks=[
        dict(id=i, page=0, anchor='', evidence='', check='') for i in range(1, tasks+1)],
        figures={n:dict(page=p, reading='') for n,p in layout['figures'].items()},
        pages='', decision='REVISE')


def validate(root, key, layout, text, tasks):
    path = root / REVIEW
    require(path.is_file() and not path.is_symlink(), 'Complete ' + REVIEW + ' after preview')
    record = json.loads(path.read_text())
    require(record['preview'] == key, 'Stale review. Read the latest preview and refresh its review')
    require(record['decision'] == 'READY' and meaningful(record['pages']), 'Page review unfinished')
    rows = record['tasks']
    require(isinstance(rows,list) and [x['id'] for x in rows] == list(range(1,tasks+1)),
            'Provide evidence for each task in order')
    pages = text.split('\f')
    lo,hi = layout['body']
    for x in rows:
        page = x['page']
        require(type(page) is int and lo <= page <= hi and meaningful(x['anchor'])
                and norm(x['anchor']) in norm(pages[page-1]), f"Check answer page for task {x['id']}")
        f = root / x['evidence']
        require(f.is_file() and not f.is_symlink() and f.stat().st_size and
                root / 'results' in f.resolve().parents and meaningful(x['check']),
                f"Missing results file or independent check for task {x['id']}")
    require(set(record['figures']) == set(layout['figures']), 'Review every numbered figure')
    for k,p in layout['figures'].items():
        row = record['figures'][k]
        require(row['page'] == p and meaningful(row['reading']), 'Inspect figure ' + k)
    for notes in ([norm(x['check']) for x in rows],
                  [norm(x['reading']) for x in record['figures'].values()]):
        require(len(set(notes)) == len(notes), 'Repeated generic review text')
    return digest(path)
