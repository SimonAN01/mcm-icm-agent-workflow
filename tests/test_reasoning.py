"""Tests for optional reasoning evidence checks. No network or model calls."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT/'skills/2analysis-modeling/scripts/check_reasoning.py'
CASE = ROOT/'tests/fixtures/geometry'


class Reasoning(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        for name in ('plan.md','review.md','probe.py','derivation.md','results.txt'):
            (self.d/name).write_bytes((CASE/name).read_bytes())

    def run_check(self,*args,ok=True):
        p = subprocess.run([sys.executable,CHECK,'plan.md',*args],cwd=self.d,
                           text=True,capture_output=True,timeout=10)
        self.assertEqual(p.returncode,0 if ok else 1,p.stderr+p.stdout)
        return p.stdout+p.stderr

    def replace(self,name,old,new):
        path = self.d/name
        text = path.read_text()
        self.assertIn(old,text)
        path.write_text(text.replace(old,new))

    def test_no_innovation_needed(self):
        for f in ('plan.md','review.md'):
            path = self.d/f
            path.write_text('\n'.join(s for s in path.read_text().splitlines() if not s.startswith('| H')))
        self.run_check('review.md')

    def test_failed_exploration_accepted(self):
        self.assertIn('H3 推翻', self.run_check('review.md'))
        self.replace('review.md','撤回本例','采用本例')
        self.assertIn('不得将原预期',self.run_check('review.md',ok=False))

    def test_missing_evidence(self):
        (self.d/'probe.py').unlink()
        self.assertIn('证据文件缺失',self.run_check('review.md',ok=False))

    def test_incomplete_required_answer(self):
        self.replace('review.md','Q3a | 完成','Q3a | 未完成')
        self.replace('review.md','给出坐标','不采用坐标')
        self.assertIn('明示任务未完成', self.run_check('review.md',ok=False))

    def test_changed_hypothesis(self):
        self.run_check('--freeze','pre.json')
        self.run_check('--freeze','pre.json',ok=False)
        self.run_check('review.md','--verify','pre.json')
        self.replace('plan.md','若相同','若不同')
        self.assertIn('与实验前记录不一致',self.run_check('review.md','--verify','pre.json',ok=False))

    def test_omitted_result(self):
        self.replace('review.md','| H3 | 推翻','遗漏 H3 | 推翻')
        self.assertIn('缺记录',self.run_check('review.md',ok=False))

    def test_geometry(self):
        output = subprocess.check_output([sys.executable,CASE/'probe.py'],text=True,timeout=15)
        self.assertEqual(output.count('34 条，68 海里'),2)
        self.assertEqual(len(output.strip().splitlines()),40)
        self.assertIn('10.22619%',output)
        self.assertIn('11.09013%',output)
