import importlib.util, json, pathlib, unittest
P=pathlib.Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('postcard',P/'render.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Render(unittest.TestCase):
    def texts(self,f):return m.validate(json.loads((P/'examples'/f).read_text()))
    def test_dimensions_and_dwell(self):
        for name in m.STYLES:
            for fmt,(w,h,_) in m.SIZE.items():
                c=m.Card(name,fmt,self.texts('postcard.json'))
                self.assertEqual(c.frame(c.end-.02,last=True).size,(w,h))
                self.assertGreaterEqual(c.end-c.done,6)
    def test_copy_survives_wrap(self):
        s=self.texts('long-note.json');c=m.Card('bridge-fireworks','phone',s)
        actual=[' '.join(words) for k,words in c.main if k=='note'];self.assertEqual(actual,s['note'])
        self.assertTrue(any(len(words)>1 for k,words in c.main if k=='note'))
    def test_does_not_silently_overflow(self):
        with self.assertRaisesRegex(ValueError,'word is too wide'):
            m.Card('classic-santa','phone',m.validate({'note':['Q'*100]}))
    def test_rejects_control_and_excess_lines(self):
        for txt in ({'note':['a\nb']},{'note':['hello\u202e']},{'note':['ok']*5},{'note':[' ']}):
            with self.assertRaises(ValueError):m.validate(txt)
    def test_deterministic_images(self):
        input=self.texts('postcard.json');c=m.Card('electric-sleigh','wide',input);d=m.Card('electric-sleigh','wide',input)
        self.assertEqual(c.frame(2).tobytes(),d.frame(2).tobytes())
if __name__=='__main__':unittest.main()
