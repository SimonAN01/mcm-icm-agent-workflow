import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / 'scripts/workflow.py'
sys.path.insert(0, str(ROOT / 'scripts'))
import guard

BODY = r"""\documentclass[12pt]{article}
\usepackage[margin=1in]{geometry}
\newcommand{\Team}{xxx}
\begin{document}
Team \Team
\section{Comparing schedules}
The following case is a synthetic illustration.
Schedule A needs 7 buses. Schedule B needs 8 buses.
The capacity is $b=8$.
\end{document}
"""
EDIT = BODY.replace('The following case is a synthetic illustration.', 'We compare two simulated schedules.').replace(
    'Schedule A needs 7 buses. Schedule B needs 8 buses.',
    r"""\begin{itemize}
\item \textbf{Schedule A.} This service needs 7 buses.
\item \textbf{Schedule B.} This service needs 8 buses.
\end{itemize}""")


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='MCM 测试 ')
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.root = self.home / 'work'
        self.template = self.home / 'baseline' / 'official.tex'
        self.template.parent.mkdir()
        self.template.write_text(BODY.replace('Comparing schedules', 'Example'))
        self.draft = self.root / 'paper/official.tex'
        self.candidate = self.root / 'paper-dna/official.tex'
        self.wd = self.root / '.mcm'
        self.call('init','--template',self.template,'--tasks','1','--engine','pdflatex')
        self.draft.write_text(BODY)
        (self.root / 'results').mkdir()
        (self.root / 'results/values.txt').write_text('7,8')

    def call(self, *args, ok=True):
        run = subprocess.run([sys.executable, '-B', CLI, self.root, *args], capture_output=True, text=True)
        self.assertEqual(run.returncode == 0, ok, run.stdout + run.stderr)
        return run.stdout + run.stderr

    def state(self):
        return json.loads((self.wd / 'state.json').read_text())

    def test_init_page_budget(self):
        plan = json.loads((self.root / 'layout.json').read_text())
        self.assertEqual((plan['limit'], plan['body_pages']), (25, [1, 21]))
        self.assertEqual((plan['memo'], plan['memo_pages']), ('Memorandum', [1, 1]))

    def test_init_preserves_existing_budget(self):
        self.root = self.home / 'custom'
        self.root.mkdir()
        plan = self.root / 'layout.json'
        original = (self.home / 'work/layout.json').read_text()
        custom = json.dumps(dict(json.loads(original), memo='', body_pages=[1, 22]))
        plan.write_text(custom)
        self.call('init', '--template', self.template, '--tasks', '1', '--engine', 'pdflatex')
        self.assertEqual(plan.read_text(), custom)

    def test_preserve_template(self):
        guard.validate_bundle()
        before = self.template.read_bytes()
        self.call('init', '--template', self.template, '--tasks', '2', '--engine', 'xelatex', ok=False)
        self.assertEqual(self.template.read_bytes(), before)
        self.assertEqual(self.draft.read_text(), BODY)
        self.assertEqual(len(list(ROOT.rglob('SKILL.md'))), 1)

    def test_team_placeholder(self):
        for macro in ('Team','TeamNumber'):
            for initial, want in [('', 'xxx'), ('0000', 'xxx'), ('1111111', 'xxx'), ('7623401','7623401')]:
                src = self.home / 'team.tex'
                original = ('\\newcommand{\\'+macro+'}{'+initial+'}\r\n').encode()
                src.write_bytes(original)
                import workflow
                workflow.team_status(src, fill=True)
                self.assertEqual(src.read_bytes(), ('\\newcommand{\\'+macro+'}{'+want+'}\r\n').encode())

    def test_changed_style(self):
        for old, new in [('1in','2in'), ('12pt','10pt'), ('article','book')]:
            self.draft.write_text(BODY.replace(old, new))
            self.call('advance', ok=False)
            self.assertFalse(self.candidate.exists())

    def test_rendered_headers(self):
        import workflow
        workflow.validate_pdf('Team xxx Page 4 of 10', 10, True, True)
        for text in ['Team xxx Page 5 of 4', 'Team xxx Page 1 of 4', 'Team Page 1 of 10']:
            with self.assertRaises(ValueError):
                workflow.validate_pdf(text, 10, True, True)

    def test_placeholder(self):
        self.draft.write_text(BODY.replace('Schedule A', 'TODO'))
        self.assertIn('static.log', self.call('preview', ok=False))

    def test_dna_guard(self):
        self.candidate.parent.mkdir()
        for a, b in [('7 buses','17 buses'), ('b=8','b=9'), ('1in','2in'),
                     ('This service',r'\vspace{-3pt}This service')]:
            self.candidate.write_text(EDIT.replace(a,b))
            with self.assertRaises(ValueError):
                guard.compare_draft(self.draft.parent, self.candidate.parent, 'official.tex', self.wd)
        self.candidate.write_text(EDIT)
        guard.compare_draft(self.draft.parent, self.candidate.parent, 'official.tex', self.wd)
        self.assertTrue(json.loads((self.wd / 'comparison.json').read_text())['review_structure'])

    @unittest.skipUnless(os.getenv('MCM_BUILD') == '1', 'requires TeX Live and Poppler')
    def test_full_chain(self):
        header = r"""Team \Team{}
Summary Sheet
\clearpage
Contents
\clearpage
"""
        end = r"""
\clearpage
References
\end{document}"""
        def extend(text):
            return text.replace(r'Team \Team',header).replace(r'\end{document}',end)
        self.draft.write_text(extend(BODY))
        plan = self.root / 'layout.json'
        cfg = json.loads(plan.read_text())
        cfg.update(sections=['Comparing schedules'], body_pages=[1,1], memo='',ai='',
                   rules='Controlled synthetic solution',variation='One page for fixture')
        plan.write_text(json.dumps(cfg))
        self.call('advance',ok=False)
        def preview():
            self.call('preview')
            record=json.loads((self.wd/'review-template.json').read_text())
            record.update(decision='READY', pages='Verified the three sheet fixture')
            record['tasks'][0].update(page=3, anchor='Comparing schedules',evidence='results/values.txt',
                                      check='Both schedule counts verified')
            path=self.root/'reports/PAGE_REVIEW.json'
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps(record))
        preview()
        (self.root/'results/values.txt').write_text('7,8\n')
        self.call('advance',ok=False)
        preview()
        self.call('advance')
        self.assertEqual(self.state()['stage'],'DNA')
        (self.root/'results/values.txt').write_text('7,8')
        self.call('advance',ok=False)
        self.call('rework')
        self.assertEqual(self.state()['stage'],'DRAFT')
        self.assertTrue(list(self.wd.glob('history-*/candidate/official.tex')))
        preview()
        self.call('advance')
        self.candidate.write_text(extend(EDIT.replace('7 buses','9 buses')))
        self.call('advance',ok=False)
        self.candidate.write_text(extend(EDIT))
        self.call('advance')
        cfg=self.state()
        self.assertEqual(cfg['stage'],'REVIEW')
        self.assertEqual(cfg['before']['pages'],4)
        self.assertEqual(self.draft.read_text(),extend(BODY))
        self.call('advance',ok=False)
        report=self.root/'reports/VERIFY_REPORT.md'
        sample='Verdict: PASS\nRevision: {}\nTasks: fixture\nEvidence: results/values.txt\nChanges: two bullets\nLayout: 1 page\nRules: synthetic only\nQ1: 3 | results/values.txt | Comparing schedules | Checked 7 and 8\n'
        for fake in (sample.format('stale'),sample.format(cfg['revision']).replace('Q1: 3','Q1: 999'),
                     sample.format(cfg['revision']).replace('| results/values','| results/no')):
            report.write_text(fake)
            self.call('advance',ok=False)
        report.write_text(sample.format(cfg['revision']))
        self.call('advance')
        self.assertEqual(self.state()['stage'],'DONE')
        self.call('status')
        self.check_revision(sample, preview)
        (self.root/'results/values.txt').write_text('8,8')
        self.assertIn('Evidence changed', self.call('revise', ok=False))
        self.assertFalse((self.home / 'work-r4').exists())
        self.assertIn('Evidence changed',self.call('status',ok=False))

    def test_revise_requires_done(self):
        target = self.home / 'second'
        self.assertIn('requires a verified DONE', self.call('revise', '--to', target, ok=False))
        self.assertFalse(target.exists())

    def check_revision(self, sample, preview):
        original, old_wd = self.root, self.wd
        parent = self.state()
        target = self.home / 'work-r2'
        (original / 'problem').mkdir()
        (original / 'problem/question.txt').write_text('Fixture')
        (original / 'old-final.pdf').write_bytes(b'not a manuscript')
        linked = original / 'problem/link'
        linked.symlink_to(original / 'paper')
        self.call('revise', '--to', target, ok=False)
        self.assertFalse(target.exists())
        linked.unlink()
        (original / 'todo.md').write_text('Obsolete completion message')
        prior = guard.inventory(original)
        for path in (self.candidate, original / 'reports/VERIFY_REPORT.md',
                     old_wd / parent['after']['dir'] / 'paper.pdf'):
            saved = path.read_bytes()
            path.write_bytes(saved + b'changed')
            self.call('revise', '--to', target, ok=False)
            self.assertFalse(target.exists())
            path.write_bytes(saved)
        self.call('revise', '--to', original / 'child', ok=False)
        self.call('revise', '--to', self.template.parent, ok=False)
        self.call('revise', '--reason', 'Add disclosure appendix')
        self.call('revise', '--to', target, ok=False)
        self.assertEqual(guard.inventory(original), prior)
        self.root, self.wd = target, target / '.mcm'
        self.assertEqual(self.state()['stage'], 'DRAFT')
        self.assertEqual(self.state()['parent']['revision'], parent['revision'])
        self.assertNotIn('revision', self.state())
        self.assertIn('Add disclosure appendix', (target / 'todo.md').read_text())
        self.assertNotIn('Obsolete', (target / 'todo.md').read_text())
        self.assertEqual(guard.inventory(target / 'paper'), parent['candidate'])
        self.assertEqual((target / 'problem/question.txt').read_text(), 'Fixture')
        for name in ('old-final.pdf', 'paper-dna', 'reports/VERIFY_REPORT.md',
                     'reports/PAGE_REVIEW.json', '.mcm/review-template.json'):
            self.assertFalse((target / name).exists())
        self.call('advance', ok=False)
        plan = target / 'layout.json'
        data = json.loads(plan.read_text())
        data['ai'] = 'A Report on Use of AI Tools'
        plan.write_text(json.dumps(data))
        draft = target / 'paper/official.tex'
        manuscript = draft.read_text().replace('Contents', r'\tableofcontents')
        draft.write_text(manuscript.replace(r'\end{document}', r'''
            \clearpage
            \appendix
            \section[Report on Use of AI]{Report on Use of AI Tools}
            Disclosure
            \end{document}'''))
        self.call('preview')
        shutil.copy2(original / 'reports/PAGE_REVIEW.json', target / 'reports/PAGE_REVIEW.json')
        self.assertIn('Stale review', self.call('advance', ok=False))
        preview()
        self.call('advance')
        self.call('advance')
        revised = self.state()
        self.assertEqual(revised['stage'], 'REVIEW')
        self.assertNotEqual(revised['revision'], parent['revision'])
        self.assertEqual(revised['after']['layout']['tails']['ai'], 5)
        pages = (self.wd / revised['after']['dir'] / 'pages.txt').read_text().split('\f')
        self.assertRegex(pages[1], r'(?m)^\s*A\s+Report on Use of AI\s+5\s*$')
        self.assertRegex(pages[4], r'(?m)^\s*A\s+Report on Use of AI Tools\s*$')
        report = target / 'reports/VERIFY_REPORT.md'
        shutil.copy2(original / 'reports/VERIFY_REPORT.md', report)
        self.assertIn('bound to this revision', self.call('advance', ok=False))
        report.write_text(sample.format(revised['revision']))
        self.call('advance')
        self.assertEqual(self.state()['stage'], 'DONE')
        self.call('revise')
        self.assertTrue((self.home / 'work-r3/paper/official.tex').exists())
        (target / 'results/values.txt').write_text('independent')
        self.root, self.wd = original, old_wd
        self.assertEqual(guard.inventory(original), prior)
        self.call('status')


if __name__ == '__main__':
    unittest.main()
