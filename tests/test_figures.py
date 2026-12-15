from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import figure_gate

class TestFigures4Papers(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root=self.root=Path(tmp.name).resolve()
        self.wd=root/'.mcm'
        for name in ('.mcm','code','results','figures','work'):
            (root/name).mkdir()
        (root/'results/test.csv').write_text('score\n1\n2')
        (root/'code/draw.py').write_text('pass\n')
        self.plan=dict(skill='scientific-figure-making',backend='python',export='SVG PDF PNG',figures={'signal':dict(
            chart='Labelled comparison bars',claim='Group two has the larger value.',
            panels='Single distribution',risk='Check numerical scale',data='results/test.csv')})
        (root/figure_gate.PLAN).write_text(json.dumps(self.plan))

    def test_missing_skill(self):
        with patch.object(figure_gate,'RULES',self.root),self.assertRaises(ValueError):
            figure_gate.request(self.root,'code/draw.py')

    def test_backend(self):
        with self.assertRaises(ValueError): figure_gate.request(self.root,'code/draw.R')

    def test_unregistered(self):
        with self.assertRaises(ValueError): figure_gate.verify(self.root,self.wd)
        with self.assertRaises(ValueError): figure_gate.render(self.root,self.wd,'code/draw.py')

    def test_inventory(self):
        doc=figure_gate.request(self.root,'code/draw.py')
        f=self.root/'figures/signal.pdf'
        f.write_text('fixture')
        doc['outputs']=figure_gate.inventory(f.parent)
        (self.wd/'figures.json').write_text(json.dumps(doc))
        run=lambda s:figure_gate.check_compiled(self.root,self.wd,self.root/'work',s)
        run('INPUT ../figures/signal.pdf')
        for s in ('','INPUT other.pdf','INPUT ../figures/signal.png'):
            with self.assertRaises(ValueError):run(s)
        f.write_text('replacement')
        with self.assertRaises(ValueError):figure_gate.verify(self.root,self.wd)
        f.write_text('fixture')
        (self.root/'results/test.csv').write_text('changed')
        with self.assertRaises(ValueError):figure_gate.verify(self.root,self.wd)

    def test_old_receipt_and_unsupported_backend(self):
        (self.root/figure_gate.PLAN).unlink()
        (self.wd/'nature.json').write_text('{}')
        with self.assertRaisesRegex(ValueError, 'Legacy graphics'):
            figure_gate.verify(self.root,self.wd)
        for change in (dict(backend='r'),dict(skill='other')):
            (self.root/figure_gate.PLAN).write_text(json.dumps(dict(self.plan,**change)))
            with self.assertRaisesRegex(ValueError,'scientific-figure-making'):
                figure_gate.request(self.root,'code/draw.py')

    def test_real_render_and_stale_plan(self):
        (self.root/'code/draw.py').write_text("""
import os
from pathlib import Path
import matplotlib.pyplot as plt
plt.rcParams.update({'svg.fonttype':'none','pdf.fonttype':42})
fig,ax=plt.subplots(figsize=(3,2))
ax.bar([1,2],[1,2],color=['#0F4D92','#E9A6A1'],edgecolor='black')
ax.spines[['right','top']].set_visible(False)
for ext in ['png','svg','pdf']:
    fig.savefig(Path(os.environ['FIGURE_OUT'])/('signal.'+ext),dpi=300)
""")
        receipt=figure_gate.render(self.root,self.wd,'code/draw.py')
        self.assertEqual(receipt['skill'],'scientific-figure-making')
        self.assertIn('references/api.md',receipt['rules'])
        (self.wd/'figures.json').write_text(json.dumps(receipt))
        self.assertEqual(set(figure_gate.verify(self.root,self.wd)),{'signal'})
        legacy = self.root/'nature-plan.json'
        legacy.write_text('{}')
        with self.assertRaisesRegex(ValueError,'Legacy graphics'):
            figure_gate.verify(self.root,self.wd)
        legacy.unlink()
        self.plan['export']='Changed proof requirements'
        (self.root/figure_gate.PLAN).write_text(json.dumps(self.plan))
        with self.assertRaisesRegex(ValueError,'Stale'):
            figure_gate.verify(self.root,self.wd)

    def test_render_rejects_bad_exports(self):
        program = self.root/'code/draw.py'
        for config, dpi, message in [('path',300,'Editable SVG'),('none',96,'300 dpi')]:
            program.write_text(f'''
import matplotlib.pyplot as plt
import os
from pathlib import Path
plt.rcParams.update({{'svg.fonttype':{config!r},'pdf.fonttype':42}})
plt.plot([1,2])
for ext in ('pdf','svg','png'):
    plt.savefig(Path(os.environ['FIGURE_OUT'])/('signal.'+ext),dpi={dpi})
''')
            with self.subTest(config=config,dpi=dpi), self.assertRaisesRegex(ValueError,message):
                figure_gate.render(self.root,self.wd,'code/draw.py')
            self.assertEqual(list((self.root/'figures').iterdir()),[])

    def test_inline_and_changed_guidance(self):
        receipt=figure_gate.request(self.root,'code/draw.py')
        (self.root/'figures/signal.pdf').write_text('fixture')
        receipt['outputs']=figure_gate.inventory(self.root/'figures')
        (self.wd/'figures.json').write_text(json.dumps(receipt))
        work=self.root/'work'
        (work/'main.tex').write_text(r'\begin{tikzpicture}')
        with self.assertRaisesRegex(ValueError,'inline'):
            figure_gate.check_compiled(self.root,self.wd,work,'INPUT ../figures/signal.pdf')
        import shutil
        tmp=self.root/'guidance'
        shutil.copytree(figure_gate.RULES,tmp)
        (tmp/'references/api.md').write_text('changed')
        with patch.object(figure_gate,'RULES',tmp),self.assertRaisesRegex(ValueError,'Stale'):
            figure_gate.verify(self.root,self.wd)
