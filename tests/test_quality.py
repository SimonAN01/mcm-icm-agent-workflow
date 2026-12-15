import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import quality


class Layout(unittest.TestCase):
    def setUp(self):
        self.plan=quality.defaults(1)
        self.plan['rules']='Test prompt limited to 25 pages'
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

    def test_short(self):
        self.text=self.text.replace('Body page 0\f','')
        self.assertIn('Body',self.check()['errors'][0])

    def test_wrong_order(self):
        self.text=self.text.replace('Notations','Something else')
        with self.assertRaises(ValueError): self.check()

    def test_over(self):
        self.text=self.text.replace('Memo\n','Memo\nAdvice\fMore advice\n')
        self.assertIn('exceed',self.check()['errors'][0])
