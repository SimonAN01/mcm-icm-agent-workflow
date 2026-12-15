"""MCM layout and evidence checks. Static checks cannot certify semantics."""
import difflib
import tempfile
import hashlib
import json
import re
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / 'skills'
DNA = SKILLS / 'mcm-writing-dna'
sys.path.insert(0, str(DNA / 'scripts'))
import compare

BUNDLE = SKILLS / '5writing/templates/en/mcm-latex'
META = r'MCMYear|TeamNumber|ProblemChosen|PaperTitle|PaperDate|SummaryText|KeywordsText|TotalPages|Team|Problem'
STYLE = re.compile(
    r'\\(?:geometry|newgeometry|restoregeometry|pagestyle|thispagestyle|fancyhead|fancyfoot|'
    r'fancyhf|lhead|rhead|chead|lfoot|rfoot|cfoot|setlength|addtolength|linespread|'
    r'titleformat|titlespacing|fontsize|setmainfont|setsansfont|setmonofont|'
    r'textwidth|textheight|oddsidemargin|baselinestretch|parindent|parskip|'
    r'headheight|topmargin|vspace|hspace|renewcommand|def|usepackage|documentclass)\b'
    r'[^\n%]*')
BODY = re.compile(r'\\begin\s*\{document\}')
SPECIAL = re.compile(r'(?i)(?:^|[/_.-])(?:a_code|appendi\w*|references?|bibliography|'
                     r'declaration|disclosure|ai|preamble|style|header|footer|config|macros?)(?:[/_.-]|$)')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def inventory(folder):
    require(folder.is_dir() and not folder.is_symlink(), f'Expected source directory: {folder}')
    return {name: value.hex() for name, value in compare.inventory(folder).items()}


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def preamble(text, fields):
    parts = BODY.split(text, maxsplit=1)
    require(len(parts) == 2, 'Missing LaTeX document start')
    # Mask only the contents of the designated metadata values, preserving declarations.
    start = re.compile(r'\\(?:newcommand|renewcommand|providecommand)\s*\{\\(?:' + fields + r')\}\s*\{')
    head = parts[0]
    result, pos = [], 0
    while (m := start.search(head, pos)):
        result.append(head[pos:m.end()])
        depth = 1
        for token in re.finditer(r'\\.|[{}]', head[m.end():]):
            depth += (token[0] == '{') - (token[0] == '}')
            if not depth:
                pos = m.end() + token.start()
                break
        require(not depth, 'Invalid metadata braces')
    return ''.join(result) + head[pos:]


def check_template(template, entry, fields=META):
    a, b = (p.read_text(encoding='utf-8-sig') for p in (template, entry))
    require(preamble(a, fields) == preamble(b, fields), 'Template preamble changed')
    require(STYLE.findall(a) == STYLE.findall(b), 'Layout declarations changed')
    for x in template.parent.iterdir():
        if x.suffix in ('.sty', '.cls', '.bst', '.clo'):
            require(digest(x) == digest(entry.parent / x.name), 'Template resource changed: ' + x.name)


def validate_bundle():
    expected = json.loads((SKILLS.parent / 'scripts/template.json').read_text())
    require(inventory(BUNDLE) == expected, 'V3.1 template integrity failed')


def prose_only(text):
    """Remove only plain local labels and standard, balanced list wrappers for a second comparison."""
    pattern = re.compile(
        r'\\(begin|end)\{(itemize|enumerate)\}|\\item\b(?!\s*\[)|\\noindent\b|'
        r'\\(?:textbf|subsubsection\*)\{([A-Za-z][A-Za-z ,.?\'!-]{0,80})\}')
    items = []
    def strip(match):
        if match[1] == 'begin':
            items.append(match[2])
        elif match[1] == 'end':
            require(items and items.pop() == match[2], 'Unbalanced list')
        elif match[0] == r'\item':
            require(items, 'Unexpected item')
        return match[3] or ''
    result = pattern.sub(strip, text)
    require(not items, 'Missing list end')
    return result


def compare_draft(base, edit, main, report):
    old, new = inventory(base), inventory(edit)
    require(old.keys() == new.keys(), 'Candidate file list changed')
    check_template(base / main, edit / main, 'SummaryText')
    allowed = [k for k in old if k.endswith('.tex') and not SPECIAL.search(k)
               and (k == main or k.startswith('sections/'))]
    changed, errors, review = compare.compare(base, edit, allowed)
    raw_errors = list(errors)
    diff = []
    structure = []
    for name in changed:
        if name not in allowed:
            continue
        a, b = [(folder / name).read_text() for folder in (base, edit)]
        if any(file == name for file, kind in errors):
            # Keep the original BLOCK diagnostics. Relax only local markup, then re-run the full guard.
            with tempfile.TemporaryDirectory() as tmp:
                left, right = (Path(tmp) / part for part in ('old', 'new'))
                for folder, text in ((left, a), (right, b)):
                    folder.mkdir()
                    (folder / 'body.tex').write_text(prose_only(text))
                _, reasons, _ = compare.compare(left, right, ['body.tex'])
            if not reasons:
                structure.append(name)
                errors = [error for error in errors if error[0] != name]
        if compare.tokens(compare.MATH, a) != compare.tokens(compare.MATH, b):
            errors.append((name, 'formula, table, figure or code'))
        if STYLE.findall(a) != STYLE.findall(b):
            errors.append((name, 'layout'))
        # Preserve inline appendices, declarations, and bibliography through EOF.
        tail = r'\\(?:appendix\b|begin\{thebibliography\}|(?:sub)*section\*?\{(?:report on use of ai|ai use|ai disclosure|appendi|references))'
        def protected_tail(text):
            m = re.search(tail, text, re.I)
            return text[m.start():] if m else ''
        if protected_tail(a) != protected_tail(b):
            errors.append((name, 'protected appendix or references'))
        diff.extend(difflib.unified_diff(a.splitlines(True), b.splitlines(True),
                                         'paper/' + name, 'paper-dna/' + name))
    (report / 'changes.diff').write_text(''.join(diff))
    (report / 'comparison.json').write_text(json.dumps(
        dict(changed=changed, raw=raw_errors, blocked=errors, review_structure=structure, review_meaning=review), indent=2))
    require(not errors, 'BLOCK: ' + str(errors))
    return changed, review
