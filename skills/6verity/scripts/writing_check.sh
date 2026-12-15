#!/usr/bin/env bash
set -eu

usage() {
  cat <<'EOF'
Usage:
  writing_check.sh [paper-dir]
  writing_check.sh --paper-dir DIR [options]

Options:
  --root-dir DIR          Project root. Defaults to the parent of paper-dir.
  --template-main FILE   Original template entry for checking fixed section order and sample content.
  --problem-count N      Exact task count in templates with per-problem files.
  --main FILE            Paper entry file. Supports both Typst (main.typ) and LaTeX (main.tex). Defaults to <paper-dir>/main.typ, then main.tex.
  --sections-dir DIR     Section directory. Defaults to <paper-dir>/sections when it exists.
  --references FILE      Reference file. Defaults to <paper-dir>/references.typ when it exists.
  --figures-dir DIR      Figure directory. Defaults to <root-dir>/figures when it exists.
  --results-file FILE    Result summary file. Defaults to <root-dir>/reports/RESULTS_REPORT.md when it exists.
  --problem-analysis FILE
                          Problem analysis file, used only for soft consistency checks.
  --all-results FILE     Aggregated JSON result file. Defaults to <figures-dir>/all_results.json.
  --internal-term TEXT   Extra internal workflow term to reject in paper body. Repeatable.
  --no-internal-check    Skip internal workflow filename leak check.
  -h, --help             Show this help.

The script intentionally accepts paths from the caller. Defaults are convenience
fallbacks only; the verification skill should infer the project layout and pass
the actual files it wants checked.
EOF
}

PAPER_DIR="${PAPER_DIR:-}"
ROOT_DIR="${ROOT_DIR:-}"
MAIN_FILE="${MAIN_FILE:-}"
SECTIONS_DIR="${SECTIONS_DIR:-}"
REFERENCES_FILE="${REFERENCES_FILE:-}"
FIGURES_DIR="${FIGURES_DIR:-}"
RESULTS_FILE="${RESULTS_FILE:-}"
PROBLEM_ANALYSIS_FILE="${PROBLEM_ANALYSIS_FILE:-}"
ALL_RESULTS_FILE="${ALL_RESULTS_FILE:-}"
NO_INTERNAL_CHECK="${NO_INTERNAL_CHECK:-0}"
EXTRA_INTERNAL_TERMS=()
POSITIONAL=()
TEMPLATE_MAIN=""
PROBLEM_COUNT=""

while [ "$#" -gt 0 ]; do
  case "$1" in
    --template-main)
      TEMPLATE_MAIN="${2:?expected a reference entry}"
      shift 2
      ;;
    --problem-count)
      PROBLEM_COUNT="${2:?expected a positive integer}"
      shift 2
      ;;
    --paper-dir)
      PAPER_DIR="${2:-}"
      shift 2
      ;;
    --root-dir)
      ROOT_DIR="${2:-}"
      shift 2
      ;;
    --main)
      MAIN_FILE="${2:-}"
      shift 2
      ;;
    --sections-dir)
      SECTIONS_DIR="${2:-}"
      shift 2
      ;;
    --references)
      REFERENCES_FILE="${2:-}"
      shift 2
      ;;
    --figures-dir)
      FIGURES_DIR="${2:-}"
      shift 2
      ;;
    --results-file)
      RESULTS_FILE="${2:-}"
      shift 2
      ;;
    --problem-analysis)
      PROBLEM_ANALYSIS_FILE="${2:-}"
      shift 2
      ;;
    --all-results)
      ALL_RESULTS_FILE="${2:-}"
      shift 2
      ;;
    --internal-term)
      EXTRA_INTERNAL_TERMS+=("${2:-}")
      shift 2
      ;;
    --no-internal-check)
      NO_INTERNAL_CHECK=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --)
      shift
      while [ "$#" -gt 0 ]; do
        POSITIONAL+=("$1")
        shift
      done
      ;;
    -*)
      echo "ERROR: unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
    *)
      POSITIONAL+=("$1")
      shift
      ;;
  esac
done

if [ -z "$PAPER_DIR" ] && [ "${#POSITIONAL[@]}" -gt 0 ]; then
  PAPER_DIR="${POSITIONAL[0]}"
fi

if [ -z "$PAPER_DIR" ]; then
  if [ -f "main.typ" ] || [ -f "main.tex" ]; then
    PAPER_DIR="."
  else
    CANDIDATE="$(find . -maxdepth 3 -type f \( -name main.typ -o -name main.tex \) -print 2>/dev/null | head -n 1 || true)"
    if [ -n "$CANDIDATE" ]; then
      PAPER_DIR="$(dirname "$CANDIDATE")"
    else
      PAPER_DIR="paper"
    fi
  fi
fi

if [ -z "$ROOT_DIR" ]; then
  if [ "$PAPER_DIR" = "." ]; then
    ROOT_DIR="."
  else
    ROOT_DIR="$(cd "$PAPER_DIR/.." 2>/dev/null && pwd || dirname "$PAPER_DIR")"
  fi
fi

if [ -z "$MAIN_FILE" ]; then
  if [ -f "$PAPER_DIR/main.typ" ]; then
    MAIN_FILE="$PAPER_DIR/main.typ"
  elif [ -f "$PAPER_DIR/main.tex" ]; then
    MAIN_FILE="$PAPER_DIR/main.tex"
  fi
fi

if [ -z "$SECTIONS_DIR" ] && [ -d "$PAPER_DIR/sections" ]; then
  SECTIONS_DIR="$PAPER_DIR/sections"
fi

if [ -z "$REFERENCES_FILE" ]; then
  if [ -f "$PAPER_DIR/references.typ" ]; then
    REFERENCES_FILE="$PAPER_DIR/references.typ"
  elif [ -f "$PAPER_DIR/references.tex" ]; then
    REFERENCES_FILE="$PAPER_DIR/references.tex"
  fi
fi

if [ -z "$FIGURES_DIR" ] && [ -d "$ROOT_DIR/figures" ]; then
  FIGURES_DIR="$ROOT_DIR/figures"
fi

if [ -z "$RESULTS_FILE" ]; then
  if [ -f "$ROOT_DIR/reports/RESULTS_REPORT.md" ]; then
    RESULTS_FILE="$ROOT_DIR/reports/RESULTS_REPORT.md"
  elif [ -f "$ROOT_DIR/RESULTS_REPORT.md" ]; then
    RESULTS_FILE="$ROOT_DIR/RESULTS_REPORT.md"
  elif [ -f "$ROOT_DIR/RESULTS_REPORT" ]; then
    RESULTS_FILE="$ROOT_DIR/RESULTS_REPORT"
  fi
fi

if [ -z "$PROBLEM_ANALYSIS_FILE" ] && [ -f "$ROOT_DIR/reports/ANALYSIS_MODELING_REPORT.md" ]; then
  PROBLEM_ANALYSIS_FILE="$ROOT_DIR/reports/ANALYSIS_MODELING_REPORT.md"
elif [ -z "$PROBLEM_ANALYSIS_FILE" ] && [ -f "$ROOT_DIR/PROBLEM_ANALYSIS.md" ]; then
  PROBLEM_ANALYSIS_FILE="$ROOT_DIR/PROBLEM_ANALYSIS.md"
fi

if [ -z "$ALL_RESULTS_FILE" ] && [ -n "$FIGURES_DIR" ] && [ -f "$FIGURES_DIR/all_results.json" ]; then
  ALL_RESULTS_FILE="$FIGURES_DIR/all_results.json"
fi

export TEMPLATE_MAIN PROBLEM_COUNT PAPER_DIR ROOT_DIR MAIN_FILE SECTIONS_DIR REFERENCES_FILE FIGURES_DIR
export RESULTS_FILE PROBLEM_ANALYSIS_FILE ALL_RESULTS_FILE NO_INTERNAL_CHECK
if [ "${#EXTRA_INTERNAL_TERMS[@]}" -gt 0 ]; then
  EXTRA_INTERNAL_TERMS_STR="$(printf '%s\n' "${EXTRA_INTERNAL_TERMS[@]}")"
else
  EXTRA_INTERNAL_TERMS_STR=""
fi
export EXTRA_INTERNAL_TERMS_STR

python3 - <<'PY'
import json
import os
import re
import sys
from pathlib import Path

exit_code = 0

def fail(msg):
    global exit_code
    print(f"FAIL: {msg}")
    exit_code = 1

def warn(msg):
    print(f"WARN: {msg}")

def info(msg):
    print(f"INFO: {msg}")

def opt_path(name):
    value = os.environ.get(name, "").strip()
    return Path(value) if value else None

paper = Path(os.environ["PAPER_DIR"])
root = Path(os.environ["ROOT_DIR"])
main = Path(os.environ["MAIN_FILE"])
sections_dir = opt_path("SECTIONS_DIR")
refs = opt_path("REFERENCES_FILE")
figures_dir = opt_path("FIGURES_DIR")
results_file = opt_path("RESULTS_FILE")
problem_analysis = opt_path("PROBLEM_ANALYSIS_FILE")
all_results = opt_path("ALL_RESULTS_FILE")
no_internal_check = os.environ.get("NO_INTERNAL_CHECK") == "1"
extra_internal_terms = [
    item for item in os.environ.get("EXTRA_INTERNAL_TERMS_STR", "").splitlines()
    if item.strip()
]

def read(path):
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="ignore")

def rel(path):
    try:
        return str(path.resolve().relative_to(root.resolve()))
    except Exception:
        return str(path)

def extract_calls(text, name):
    calls = []
    pattern = re.compile(r"#" + re.escape(name) + r"\s*\(")
    for match in pattern.finditer(text):
        open_pos = text.find("(", match.start())
        depth = 0
        in_string = False
        escape = False
        for idx in range(open_pos, len(text)):
            ch = text[idx]
            if in_string:
                if escape:
                    escape = False
                elif ch == "\\":
                    escape = True
                elif ch == '"':
                    in_string = False
                continue
            if ch == '"':
                in_string = True
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    calls.append((match.start(), idx + 1, text[open_pos + 1:idx]))
                    break
    return calls

def remove_spans(text, spans):
    if not spans:
        return text
    parts = []
    last = 0
    for start, end, _ in spans:
        parts.append(text[last:start])
        last = end
    parts.append(text[last:])
    return "".join(parts)

def unique_paths(paths):
    seen = set()
    out = []
    for path in paths:
        key = str(path.resolve()) if path.exists() else str(path)
        if key not in seen:
            out.append(path)
            seen.add(key)
    return out

def section_sort_key(path):
    match = re.match(r"^(\d+)[_-](.*)$", path.name)
    if match:
        return (0, int(match.group(1)), match.group(2))
    return (1, path.name)

info(f"paper dir: {paper}")
info(f"root dir: {root}")
info(f"main file: {main}")
if sections_dir:
    info(f"sections dir: {sections_dir}")
if figures_dir:
    info(f"figures dir: {figures_dir}")
if results_file:
    info(f"results file: {results_file}")

if not paper.exists():
    fail(f"paper directory not found: {paper}")

template = opt_path("TEMPLATE_MAIN")
expected = os.environ["PROBLEM_COUNT"]
if expected and not re.fullmatch("[1-9][0-9]*", expected):
    fail("invalid problem count")
    sys.exit(2)
if template and (not template.is_file() or template.suffix != main.suffix or template.resolve() == main.resolve()):
    fail("expected a separate original template entry of the same engine")
    sys.exit(2)
if not main.is_file() or main.suffix not in {".typ", ".tex"}:
    fail(f"missing main paper file: {main}")
    sys.exit(exit_code)

# Detect engine by main file extension
is_latex = main.suffix == ".tex"
is_typst = main.suffix == ".typ"
engine_name = "LaTeX" if is_latex else "Typst"
info(f"detected engine: {engine_name} (main suffix: {main.suffix})")

def source(path):
    # Whole comment lines and fenced examples are not active manuscript content.
    text = read(path)
    if is_latex:
        return re.sub(r"(?m)^[ \t]*%.*$|(?<!\\)%.*$", "", text)
    return re.sub(r'(?m)^[ \t]*//.*$|(?s:```.*?```)', '', text)

main_text = source(main)
if is_latex and re.search(r"\\newcommand\{\\TotalPages\}\{\d+\}|\\tocentry\{|\\thepage.*of \?\?", main_text):
    warn("manual page totals or contents detected; check against rendered PDF")
if not main_text.strip():
    fail("empty paper entry")

# Section file extension matches engine
section_ext = "*.tex" if is_latex else "*.typ"
if sections_dir and sections_dir.exists():
    section_files = sorted(sections_dir.glob(section_ext), key=section_sort_key)
elif paper.exists():
    excluded = {main.resolve()}
    if refs:
        excluded.add(refs.resolve())
    section_files = [
        path for path in sorted(paper.rglob(section_ext), key=section_sort_key)
        if path.resolve() not in excluded
    ]
    if section_files:
        warn(f"sections dir not supplied/found; using other {section_ext} files under paper dir as body sections")
else:
    section_files = []

info(f"section file count: {len(section_files)}")
if not section_files:
    warn(f"no separate section {section_ext} files detected; treating paper as a single-file {engine_name} document")

# Compare literal links in the entry. Dynamic macro expansion still needs PDF review.
def links(text):
    if is_typst:
        return re.findall(r'(?:#include\s*(?:\(\s*)?|(?<![\w#])include\(\s*)"([^"]+\.typ)"', text)
    names = re.findall(r'\\(?:input|include)\s*\{([^}]+)\}', text)
    return [s if s.endswith(".tex") else s + ".tex" for s in map(str.strip, names)]

def imports(text):
    return re.findall(r'#import\s+"([^"]+\.typ)"', text) if is_typst else []

def roles(names):
    result = []
    for name in names:
        role = re.sub(r'^\d+[_-]', '', Path(name).stem)
        if re.fullmatch(r'problem\d+', role):
            if result and result[-1] == 'problem*':
                continue
            role = 'problem*'
        result.append(role)
    return result

def layout(text):
    # Inspect explicit baseline declarations only. Never rewrite layout on a mismatch.
    if is_latex:
        pattern = (r"\\(?:documentclass|usepackage)\s*(?:\[[^\]]*\]\s*)?\{[^{}]+\}"
                   r"|\\(?:geometry|newgeometry|linespread|setmainfont|setCJKmainfont)\s*\{[^{}]+\}"
                   r"|\\setlength\s*\{\\(?:parindent|textwidth|textheight)\}\s*\{[^{}]+\}")
        return [re.sub(r"\s+", "", m) for m in re.findall(pattern, text)
                if not m.startswith(r"\usepackage") or m.endswith("{geometry}")]
    anchors = []
    # Whitelist page dimensions and typography. Running titles and author fields vary.
    for obj, params in [("page", "paper|margin|width|height"),
                        ("text", "font|size"), ("par", "leading|spacing|first-line-indent")]:
        calls = extract_calls(re.sub(r"(?m)^\s*#?set\s+" + obj + r"\s*\(", "#baseline(", text), "baseline")
        for _, _, body in calls:
            for k, v in re.findall(r"(?:^|,)\s*(" + params + r"):\s*(\([^)]*\)|[^,\n]+)", body):
                anchors.append((obj, k, re.sub(r"\s+", "", v)))
    return anchors

includes = links(main_text)
modules = imports(main_text)
module_paths = [(main.parent / name).resolve() for name in modules]
for path in module_paths:
    if not path.is_file():
        fail(f"missing imported module: {rel(path)}")
if template:
    base = source(template)
    if layout(base) != layout(main_text):
        fail("template layout declarations changed; compare document class, margins, fonts and spacing")
    if "#symbols-table(" in base and "#symbols-table(" not in main_text:
        fail("template symbol table call missing")
    if roles(links(base)) != roles(includes) or roles(imports(base)) != roles(modules):
        fail(f"fixed template section order changed: {roles(links(base))} vs {roles(includes)}")
    if is_typst and not links(base):
        # The bundled inline templates use native headings or the #sec macro.
        def inline_roles(text):
            titles = re.findall(r'(?m)^(?:=\s+|#sec\[)(.+)$', text)
            fixed = []
            for title in titles:
                if re.match(r"问题[一二三四五六七八九十\d]+", title):
                    if fixed and fixed[-1] == "problem*":
                        continue
                    title = "problem*"
                fixed.append(title.strip())
            return fixed
        if inline_roles(base) != inline_roles(main_text):
            fail("inline template heading order changed")
    for name in includes:
        sample, current = template.parent / name, main.parent / name
        if (re.search(r'_(?:problem\d+|solution|results|model_design)\.',name)
                and current.is_file() and sample.is_file() and source(sample).strip()
                and source(sample).strip() == source(current).strip()):
            fail(f"unchanged sample solution: {name}")

qids = [int(m[1]) for name in includes
        if (m := re.search(r'(?:^|[/_-])problem(\d+)\.', name, re.I))]
if qids and qids != list(range(1, int(expected or len(qids)) + 1)):
    fail(f"problem sequence {qids} does not cover 1..{expected or len(qids)}")
if expected and not qids:
    info("grouped or inline template: verify each task in the rendered paper manually")

include_paths = [(main.parent / inc).resolve() for inc in includes]
include_names = [Path(inc).name for inc in includes]

info(f"main include count: {len(includes)}")
seen = set()
for name in include_names:
    if name in seen:
        fail(f"duplicate {engine_name} include: {name}")
    seen.add(name)

for inc, path in zip(includes, include_paths):
    if not path.is_file():
        fail(f"included {engine_name} file does not exist: {inc}")

actual_names = [path.name for path in section_files]
if includes:
    included_set = set(include_names) | {p.name for p in module_paths}
    for name in actual_names:
        if name not in included_set and not name.startswith("A_"):
            warn(f"body section file not included by main: {name}")
else:
    warn(f"main has no include/input calls; skip include order checks")

def leading_number(name):
    match = re.match(r"^(\d+)[_-]", name)
    return int(match.group(1)) if match else None

numbers = [leading_number(name) for name in include_names if leading_number(name) is not None]
if numbers and numbers != sorted(numbers):
    fail(f"section include order is not ascending: {numbers}")
if numbers:
    expected = list(range(min(numbers), max(numbers) + 1))
    missing = [num for num in expected if num not in numbers]
    if missing:
        warn(f"numbered section sequence has gaps: {missing}")

if problem_analysis and problem_analysis.exists():
    pa = read(problem_analysis)
    problem_hits = re.findall(r"(?:子问题|问题)\s*[一二三四五六七八九十0-9]+", pa)
    expected_problem_count = len(set(problem_hits))
    paper_problem_sections = [name for name in include_names or actual_names if re.search(r"problem|问题|q\d", name, re.I)]
    if expected_problem_count and paper_problem_sections and len(paper_problem_sections) < expected_problem_count:
        warn(
            "paper problem sections may be fewer than analysis subproblems: "
            f"paper={len(paper_problem_sections)}, analysis={expected_problem_count}"
        )
else:
    info("problem analysis file not supplied/found; skip subproblem count check")

placeholder_re = re.compile(
    r"PLACEHOLDER|TODO|TBD|XXX|待补充|待续写|这里补|示例数据|待完善|中文摘要内容|关键词1"
    r"|论文标题(?=[}\]\\])|\[论文题目\]|\[Paper Title\]|\[Team Number\]|\[Summary: problem overview"
    r"|本文针对数学建模竞赛题目，建立了完整的数学模型体系"
    r"|随机森林的测试集 .{0,16}达到 0\.896，优于线性回归的 0\.834"
)
default_internal_terms = [
    "RESULTS_REPORT",
    "ANALYSIS_MODELING_REPORT.md",
    "PROBLEM_ANALYSIS.md",
    "CLAUDE.md",
    "figures/*.json",
    "_tmp/",
]
internal_terms = default_internal_terms + extra_internal_terms
if results_file:
    internal_terms.append(results_file.name)
if problem_analysis:
    internal_terms.append(problem_analysis.name)
if all_results:
    internal_terms.append(all_results.name)
internal_terms = sorted(set(term for term in internal_terms if term))
internal_re = re.compile("|".join(re.escape(term) for term in internal_terms)) if internal_terms else None

active_files = [p for p in include_paths + module_paths if p.is_file()]
# Inline Typst templates ship unused chapter examples alongside the real entry.
if is_typst and not includes and re.search(r"(?m)^(?:=\s+|#sec\[)", main_text):
    section_files = []
    if refs and refs not in active_files and refs.resolve() not in active_files:
        refs = None
    info("inline entry: check headings and bibliography in the rendered document")
elif is_typst and includes:
    section_files = [p for p in section_files if p.resolve() in active_files or p.name in main_text]
if not includes and not re.search(r'(?m)^(?:=\s+\S|#sec\[)|\\section\*?\s*\{', main_text):
    fail("no included sections or inline body headings detected")
typ_files = unique_paths([main] + section_files + active_files + ([refs] if refs and refs.is_file() else []))

file_texts = []
combined = []
section_titles = []

for path in typ_files:
    if not path.exists():
        continue
    text = source(path)
    file_texts.append((path, text))
    combined.append(text)
    path_rel = rel(path)

    if path.resolve() in include_paths and not text.strip() and path.name.startswith("A_") and path.suffix == ".tex":
        fail(f"empty appendix included: {path_rel}")
    if path == main and re.search(
        r"\[(?:Author Name|学校名称|队员[123]|电话[123]|队伍编号|报名序号)\]"
        r"|\\newcommand\{\\TeamNumber\}\{0{4,}\}|#let\s+team-number\s*=\s*\"0{4,}\""
        r"|Team\s+\\#\s+2024000000001\b", text
    ):
        fail(f"sample identity in {path_rel}; use xxx only for an unknown team number")
    without_team = re.sub(r"(?m)^[ \t]*\\(?:newcommand|renewcommand|providecommand)\s*\{\\(?:TeamNumber|Team)\}\s*\{xxx\}", "", text) if path == main else text
    if re.search(r"\bxxx\b", without_team):
        fail(f"xxx outside the team field in {path_rel}")
    if placeholder_re.search(text):
        fail(f"placeholder text remains in {path_rel}")

    is_appendix = path.name.startswith("A_") or "appendix" in path.name.lower()
    if not no_internal_check and internal_re and internal_re.search(text):
        if is_appendix:
            warn(f"internal workflow term appears in appendix: {path_rel}")
        else:
            fail(f"internal workflow term leaked into paper text: {path_rel}")

    if path in section_files:
        body = text.strip()
        info(f"section length: {path.name} {len(body)} chars")
        if len(body) < 800 and not path.name.startswith("A_"):
            warn(f"section is short: {path.name} ({len(body)} chars)")

        # Auxiliary sections (appendix code, abstracts, appendices) may
        # legitimately omit a level-1 heading because the title is rendered
        # by main.typ/main.tex directly.
        lower_name = path.name.lower()
        is_aux_section = (
            path.name.startswith("A_")
            or lower_name.startswith("abstract")
            or lower_name.startswith("appendices")
            or path.resolve() in module_paths
        )

        if is_typst:
            # Typst heading check: `= Title` (space after =)
            malformed_headings = [
                line.strip()
                for line in text.splitlines()
                if re.match(r"^={1,6}(?![=\s]).+", line)
            ]
            for line in malformed_headings[:5]:
                fail(f"Typst heading is missing a space after '=' in {path.name}: {line[:80]}")
            heading = re.search(r"(?m)^=\s+.+", text)
            if not heading and not is_aux_section:
                fail(f"section has no level-1 Typst heading: {path.name}")
            if heading:
                title = heading.group(0).lstrip("= ").strip()
                section_titles.append((path.name, title))
                if re.search(r"problem\d+|q\d", path.name, re.I) and not re.search(r"问题|Problem|Question", title, re.I):
                    warn(f"problem section title may not match filename: {path.name} -> {title}")
            if re.search(r"(?m)^={3,}\s+", text):
                warn(f"deep heading level appears in section: {path.name}")
            list_count = len(re.findall(r"#(?:enum|list)\s*\(", text))
            if list_count >= 3:
                warn(f"many lists in section, consider prose: {path.name} ({list_count})")
            figure_calls = extract_calls(text, "figure")
            text_without_figures = remove_spans(text, figure_calls)
            if len(figure_calls) >= 2 and len(text_without_figures.strip()) < 1000:
                warn(f"many figures but little surrounding prose: {path.name}")
        else:
            # LaTeX heading check: \section{...}
            section_headings = re.findall(r"\\section\{([^}]*)\}", text)
            subsection_headings = re.findall(r"\\subsection\{([^}]*)\}", text)
            if not section_headings and not subsection_headings and not is_aux_section:
                fail(f"section has no \\section{{}} heading: {path.name}")
            for title in section_headings:
                section_titles.append((path.name, title))
                if re.search(r"problem\d+|q\d", path.name, re.I) and not re.search(r"问题|Problem|Question", title, re.I):
                    warn(f"problem section title may not match filename: {path.name} -> {title}")
            list_count = len(re.findall(r"\\begin\{(?:itemize|enumerate)\}", text))
            if list_count >= 3:
                warn(f"many lists in section, consider prose: {path.name} ({list_count})")
            figure_env_count = len(re.findall(r"\\begin\{figure\}", text))
            if figure_env_count >= 2 and len(text) < 2000:
                warn(f"many figures but little surrounding prose: {path.name}")

paper_text = "\n".join(combined)

if section_titles:
    info("section title order:")
    for idx, (name, title) in enumerate(section_titles, 1):
        info(f"  {idx}. {name} -> {title}")
    titles = [title for _, title in section_titles]
    if len(titles) != len(set(titles)):
        fail("duplicate level-1 section titles detected")

# Image reference check: Typst uses image("..."), LaTeX uses \includegraphics{...}
if is_typst:
    image_re = re.compile(r'image\(\s*"([^"]+)"')
else:
    image_re = re.compile(r'\\includegraphics\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}')
for path, text in file_texts:
    for ref in image_re.findall(text):
        target = ((main.parent if is_latex else path.parent) / ref).resolve()
        if is_latex and ("\\" in ref or r"\graphicspath" in main_text):
            warn(f"verify macro or graphicspath image during compilation: {ref}")
            continue
        if is_latex and not target.suffix and any(target.with_suffix(ext).is_file()
                                                  for ext in (".pdf", ".png", ".jpg", ".jpeg")):
            continue
        if not target.is_file():
            fail(f"referenced image does not exist from {rel(path)}: {ref}")

if figures_dir and figures_dir.exists():
    for fig in sorted(figures_dir.glob("*.pdf")):
        if fig.name not in paper_text:
            warn(f"figure PDF not referenced in paper: {fig.name}")
else:
    info("figures dir not supplied/found; skip unused figure check")

# Figure caption check
if is_typst:
    for _, _, body in extract_calls(paper_text, "figure"):
        if "caption:" not in body:
            fail("figure without caption")
            continue
        cap_match = re.search(r"caption:\s*\[(.*?)\]", body, re.S)
        if cap_match:
            cap = re.sub(r"\s+", " ", cap_match.group(1)).strip()
            if len(cap) > 80:
                warn(f"long figure caption: {cap[:80]}...")
            if len(cap) < 4:
                warn("very short figure caption")
else:
    # LaTeX: check \begin{figure}...\end{figure} blocks contain \caption{}
    figure_blocks = re.findall(r"\\begin\{figure\}.*?\\end\{figure\}", paper_text, re.S)
    for block in figure_blocks:
        cap_match = re.search(r"\\caption\{([^}]*)\}", block)
        if not cap_match:
            fail("LaTeX figure without \\caption{}")
            continue
        cap = re.sub(r"\s+", " ", cap_match.group(1)).strip()
        if len(cap) > 80:
            warn(f"long figure caption: {cap[:80]}...")
        if len(cap) < 4:
            warn("very short figure caption")

if refs and refs.exists():
    refs_text = read(refs)
    if len(refs_text.strip()) < 80:
        warn(f"{rel(refs)} looks very short")
    if is_typst:
        citation_re = r"@\w[\w:-]*|#cite\("
    else:
        citation_re = r"\\cite\w*\{[^}]+\}"
    if re.search(citation_re, paper_text):
        info("citation markers detected")
    else:
        warn(f"{rel(refs)} exists but no citation markers detected in paper")
else:
    warn("references file not supplied/found; skip reference completeness check")

if results_file and results_file.exists():
    results_text = read(results_file)
    metric_names = re.findall(
        r"(?i)\b(?:rmse|mae|mape|r2|score|objective|accuracy|precision|recall|f1|"
        r"权重|目标值|误差|得分)\b",
        results_text,
    )
    if metric_names and not any(name.lower() in paper_text.lower() for name in metric_names[:20]):
        warn("metrics appear in result file but are hard to find in paper text")
else:
    info("results file not supplied/found; skip metric consistency scan")

if all_results and all_results.exists():
    try:
        data = json.loads(read(all_results))
        nums = []

        def walk(value):
            if isinstance(value, dict):
                for item in value.values():
                    walk(item)
            elif isinstance(value, list):
                for item in value:
                    walk(item)
            elif isinstance(value, (int, float)):
                nums.append(value)

        walk(data)
        key_nums = []
        for num in nums[:100]:
            if abs(num) >= 1:
                key_nums.append(f"{num:.4f}".rstrip("0").rstrip("."))
        if key_nums and not any(num and num in paper_text for num in key_nums[:30]):
            warn("numeric values from all-results JSON are hard to find in paper")
    except Exception as exc:
        warn(f"cannot parse all-results JSON: {exc}")
else:
    info("all-results JSON not supplied/found; skip JSON numeric scan")

if exit_code == 0:
    print("PASS: writing text gate passed (static scope only; verify values, PDF and contest rules separately)")
else:
    print("FAIL: writing text gate failed")

sys.exit(exit_code)
PY
