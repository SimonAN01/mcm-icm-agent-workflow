"""V3.1 regression checks for the link between conclusions and evidence."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECK = Path(__file__).resolve().parents[1]/'skills/2analysis-modeling/scripts/check_reasoning.py'
PLAN = """| 编号 | 依据 | 应交答案 | 判定方法 |
| --- | --- | --- | --- |
| Q1 | 问题一 | 预测误差 | 分组留出 |
| Q2a | 问题二 | 最低成本 | 取整后回代 |
| 编号 | 关联 | 线索与位置 | 常规解法及风险 | 竞争解释与预期 | 最小验证及推翻条件 |
| --- | --- | --- | --- | --- | --- |
| H1 | {links} | 同组重复观测 | 行间泄漏 | 整组更难 | 比较两种划分 |
"""
RESULT = """| 编号 | 结论 | 实际观察与范围 | 证据文件 | 正文处理 |
| --- | --- | --- | --- | --- |
| Q1 | 完成 | 分组误差 | out.txt | 第一问 |
| Q2a | 完成 | 成本 | out.txt | 第二问 |
| H1 | {status} | 按组留出 | out.txt | {action} |

| 检验/任务 | 处置 | 仍满足原题的理由 | 复核文件 |
| --- | --- | --- | --- |
"""
A = '| H1/Q1 | 修正后复验 | 已重新按组划分并估计误差 | out.txt |\n'
B = '| H1/Q2a | 替代证据 | 独立成本数据已复算 | cost.txt |\n'


class ImpactTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d = Path(temp.name)
        (self.d/'out.txt').write_text('held-out MAE = 5')
        (self.d/'cost.txt').write_text('min = 12')

    def check(self, expected='', *, links='Q1,Q2a?', records='', status='限定',
              action='仅限有观测的组', args=()):
        (self.d/'p.md').write_text(PLAN.format(links=links))
        (self.d/'r.md').write_text(RESULT.format(status=status,action=action)+records)
        p = subprocess.run([sys.executable, CHECK, 'p.md', 'r.md', *args], cwd=self.d,
                           text=True,capture_output=True,timeout=10)
        self.assertEqual(p.returncode, int(bool(expected)), p.stderr+p.stdout)
        self.assertIn(expected,p.stderr)
        return p.stderr

    def test_group_failure_requires_resolution_for_each_affected_answer(self):
        self.check('H1/Q1')
        self.check(records=A)
        self.check('H1/Q2a',links='Q1， Q2a',records=A)
        self.check(links='Q1,Q2a',records=A+B)

    def test_non_supporting_results(self):
        for status,action in [('推翻','撤回预测'),('无差异','报告边界'),('缺证','不采用假设')]:
            with self.subTest(status=status):
                self.check('H1/Q1',status=status,action=action)
                self.check(links='Q1?',status=status,action=action)
                self.check(status=status,action=action,records=A)

    def test_supported_answer_and_stale_disposition(self):
        self.check(status='支持',action='保留')
        self.check('处置与当前',status='支持',action='保留',records=A)

    def test_link_integrity(self):
        self.check('冲突',links='Q1?,Q1')
        self.check('未关联',links='Q2a??')
        self.check('未关联',links='Q9?')
        self.check('编号错误或重复',records=A+A)
        self.check('处置与当前',links='Q1',records=A+B)
        self.check('无效处置',records=A.replace('修正后复验','直接通过'))
        self.check('空白内容',records=A.replace('已重新按组划分并估计误差','TODO'))

    def test_resolution_evidence(self):
        cost = self.d/'cost.txt'
        for value in ['missing.txt', '../out.txt', str(cost)]:
            self.check('证据文件缺失',records=A+B.replace('cost.txt',value))
        cost.write_text('')
        self.check('证据文件缺失',records=A+B)
        cost.unlink()
        cost.symlink_to(CHECK)
        self.check('证据文件缺失',records=A+B)

    def test_no_downgrade_after_freeze(self):
        self.check(records=A)
        subprocess.run([sys.executable, CHECK, 'p.md', '--freeze','pre.json'],
                       cwd=self.d,check=True,capture_output=True)
        self.check('不一致',links='Q1?,Q2a?',args=('--verify','pre.json'))
