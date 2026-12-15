"""Cross-check selected Markdown rows, never assign contest scores. Python 3.9+."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

TASK = '编号|依据|应交答案|判定方法'
IDEA = '编号|关联|线索与位置|常规解法及风险|竞争解释与预期|最小验证及推翻条件'
RESULT = '编号|结论|实际观察与范围|证据文件|正文处理'
IMPACT = '检验/任务|处置|仍满足原题的理由|复核文件'
RESOLUTIONS = {'修正后复验', '替代证据', '收窄仍满足', '主解独立成立'}
ALLOWED = {'Q': {'完成','缺证','未完成'}, 'H': {'支持','限定','推翻','无差异','缺证'}}
Q_ID = r'Q[1-9][0-9]*[a-z]*'
H_ID = r'H[1-9][0-9]*[a-z]*'
UNFINISHED = {'待填', '待验证', '待补充', 'TODO', 'TBD', '...', '…', '—', '-'}

def rows(path, head, pattern):
    cols = head.split('|')
    headers = {TASK, IDEA, RESULT, IMPACT}
    active = False
    data = {}
    for lineno, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        line = line.strip()
        if not line.startswith('|'):
            active = False
            continue
        parts = [v.strip() for v in line.strip('|').split('|')]
        if "|".join(parts) in headers:
            active = parts == cols
            continue
        if not active or all(re.fullmatch(r':?-{3,}:?', v) for v in parts):
            continue
        if len(parts) != len(cols) or any(not v or v in UNFINISHED for v in parts):
            raise ValueError(f'{path}:{lineno} 表格列数或空白内容有误')
        key = parts[0]
        if not re.fullmatch(pattern, key) or key in data:
            raise ValueError(f'{path}:{lineno} 编号错误或重复 {key}')
        data[key] = parts[1:]
    return data

def links(value):
    """Bare Q links are critical. Only explicitly optional links can be dropped."""
    seen = set()
    for item in re.split('[,，]', value):
        token = item.strip()
        task = token.removesuffix('?')
        if task in seen:
            raise ValueError(f'重复或冲突的关联 {task}')
        seen.add(task)
        yield task, token == task


def plan(path):
    tasks = rows(path, TASK, Q_ID)
    ideas = rows(path, IDEA, H_ID)
    if not tasks:
        raise ValueError('缺少明示任务表')
    for name,(value, *_) in ideas.items():
        for task, _ in links(value):
            if task not in tasks:
                raise ValueError(f'{name} 未关联到明示任务 {task}')
    return {**tasks,**ideas}


def check_file(root, key, evidence):
    path = (root / evidence).resolve()
    if (Path(evidence).is_absolute() or not path.is_relative_to(root.resolve())
            or not path.is_file() or not path.stat().st_size):
        raise ValueError(f'{key} 证据文件缺失、为空或越出项目 {evidence}')


def check_impacts(data, answers, result, root):
    # Each resolution belongs to a particular answer, not to the whole hypothesis.
    required = set()
    valid = set()
    for h, (value, *_) in data.items():
        if not h.startswith('H') or answers[h][0] == '支持':
            continue
        for task, critical in links(value):
            pair = f'{h}/{task}'
            valid.add(pair)
            if critical:
                required.add(pair)
    records = rows(result, IMPACT, f'{H_ID}/{Q_ID}')
    unknown = records.keys() - valid
    if unknown:
        raise ValueError(f'处置与当前检验或任务不符 {sorted(unknown)}')
    for pair, (decision, reason, evidence) in records.items():
        if decision not in RESOLUTIONS:
            raise ValueError(f'{pair} 无效处置 {decision}')
        check_file(root, pair, evidence)
    unresolved = required - records.keys()
    if unresolved:
        raise ValueError(f'关键检验影响尚未复核 {sorted(unresolved)}，请补充处置和证据或修正任务状态')


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def review(data, result, root):
    answers = rows(result, RESULT, f'{Q_ID}|{H_ID}')
    missing = data.keys()-answers.keys()
    extra = answers.keys()-data.keys()
    if missing or extra:
        raise ValueError(f'缺记录 {sorted(missing)}，无来源 {sorted(extra)}')
    issues = []
    for key, (verdict, finding, evidence, action) in answers.items():
        if verdict not in ALLOWED[key[0]]:
            raise ValueError(f'{key} 状态错误 {verdict}')
        if verdict in ('缺证','未完成'):
            if key.startswith('Q'):
                issues.append(key)
            if not action.startswith('不采用'):
                raise ValueError(f'{key} 缺证不能进入结论')
            continue
        check_file(root, key, evidence)
        if verdict in ('推翻','无差异') and not action.startswith(('撤回','不采用','报告边界')):
            raise ValueError(f'{key} 不得将原预期作为优势')
        if verdict == '限定' and not action.startswith('仅限'):
            raise ValueError(f'{key} 必须写明适用范围')
    if issues:
        raise ValueError(f'明示任务未完成 {issues}')
    check_impacts(data, answers, result, root)
    return answers

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('plan',type=Path,help='第二阶段分析报告')
    cli.add_argument('results',type=Path,nargs='?',help='第三阶段结果报告')
    cli.add_argument('--root',type=Path,default=Path.cwd(),help='证据文件根目录')
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--freeze',type=Path,help='新建一份检验前快照，拒绝覆盖')
    mode.add_argument('--verify',type=Path,help='核对原始任务和预测行是否变化')
    args = cli.parse_args()
    data = plan(args.plan)
    digest = fingerprint(data)
    if args.freeze:
        if args.results:
            cli.error('快照须在验证前单独创建')
        with args.freeze.open('x',encoding='utf-8') as f:
            json.dump({'sha256':digest,'rows':data},f,ensure_ascii=False,indent=2)
            f.write('\n')
    if args.verify:
        saved = json.loads(args.verify.read_text(encoding='utf-8'))
        if not isinstance(saved,dict) or saved.get('sha256') != digest or saved.get('rows') != data:
            raise ValueError('与实验前记录不一致，请保留原记录，另列新假设')
    print(f'任务和判断共 {len(data)} 条，摘要 {digest}')
    if args.results:
        answers = review(data,args.results,args.root)
        for key in data:
            print(key, answers[key][0], answers[key][3])
        print('记录对应关系已核对。关键检验与处置已匹配。数学正确性、证据内容与赛制需另验。')

if __name__ == '__main__':
    try:
        main()
    except (OSError,ValueError) as exc:
        sys.exit(f'检查未通过：{exc}')
