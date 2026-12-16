import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import quality


class DefaultLayout(unittest.TestCase):
    def setUp(self):
        self.plan = quality.defaults(4)
        self.plan['rules'] = 'Synthetic 25-page limit excluding the AI report'

    def measure(self, body=21, memo=1):
        sections = self.plan['sections']
        pages = ['Summary Sheet', 'Contents'] + sections[:-1]
        pages += ['Task details'] * (body - len(sections)) + sections[-1:]
        if memo:
            pages += ['Memorandum'] + ['More advice'] * (memo - 1)
        pages += ['References']
        if self.plan['ai']:
            pages += ['Report on Use of AI Tools', 'Further disclosure']
        return quality.measure('\f'.join(pages), self.plan, 4)

    def test_full_budget(self):
        q = self.measure()
        self.assertEqual(q['errors'], [])
        self.assertEqual(q['body'], [3, 23])
        self.assertEqual(q['tails'], {'memo': 24, 'references': 25, 'ai': 26})
        self.assertEqual((q['counted'], q['physical']), (25, 27))

    def test_shorter_without_ai(self):
        self.plan['ai'] = ''
        q = self.measure(body=18)
        self.assertEqual(q['errors'], [])
        self.assertEqual((q['counted'], q['physical']), (22, 22))

    def test_memo_overflow_within_total(self):
        q = self.measure(body=20, memo=2)
        self.assertEqual(q['counted'], 25)
        self.assertEqual(q['errors'], ['Memo: 2 pages outside [1, 1]'])
        self.plan.update(body_pages=[1, 20], memo_pages=[2, 2], variation='Two-page memo required')
        self.assertEqual(self.measure(body=20, memo=2)['errors'], [])

    def test_reallocate_memo_page(self):
        q = self.measure(body=22)
        self.assertIn('Counted pages 26 exceed limit 25', q['errors'])
        self.assertIn('Body: 22 pages outside [1, 21]', q['errors'])
        self.plan.update(memo='', body_pages=[1, 22], variation='No memo required')
        self.assertEqual(self.measure(body=22, memo=0)['errors'], [])


class Layout(unittest.TestCase):
    def setUp(self):
        self.plan=quality.defaults(1)
        self.plan['rules']='Test prompt limited to 25 pages'
        self.plan.update(body_pages=[23, 25], memo='Memo', memo_pages=[1, 2],
                         variation='Mixed pages with an explicit project minimum')
        self.text='\f'.join(['Summary Sheet','Contents\n1 Introduction . . . . 1\n1 Introduction\nBackground']+
            ['Body page '+str(i) for i in range(14)]+self.plan['sections'][1:]+[
             '7 Conclusions\nResults follow from estimates\nReferences\nCitation','Memo\nAdvice',
             'Team xxx                    Page 25\nReport on Use of AI Tools\nDisclosure'])+'\f'

    def check(self):
        return quality.measure(self.text,self.plan,1)

    def test_mixed_pages(self):
        q=self.check()
        self.assertEqual(q['body'],[2,24])
        self.assertEqual((q['counted'],q['physical'],q['memo_pages']),(25,26,1))
        self.assertFalse(q['errors'])

    def test_mixed_ai(self):
        self.text=self.text.replace('Report on','A short reference.\nReport on')
        with self.assertRaises(ValueError): self.check()

    def test_explicit_lower_bound(self):
        self.text=self.text.replace('Body page 0\f','')
        self.assertIn('Body',self.check()['errors'][0])

    def test_wrong_order(self):
        self.text=self.text.replace('Notations','Something else')
        with self.assertRaises(ValueError): self.check()

    def test_over(self):
        self.text=self.text.replace('Memo\n','Memo\nAdvice\fMore advice\n')
        self.assertIn('exceed',self.check()['errors'][0])
