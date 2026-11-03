import gzip, importlib.util, json, tempfile, unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('clean',Path(__file__).resolve().parents[1]/'scripts/clean_data.py')
clean=importlib.util.module_from_spec(spec);spec.loader.exec_module(clean)

class CleaningTests(unittest.TestCase):
    def test_labels_duplicates_and_missing(self):
        examples=[('Same query',['yes']),('same QUERY',['yes']),('conflict',['yes']),('CONFLICT',['No Answer Present.']),('negative',['No Answer Present.']),('missing',[]),('mixed',['yes','No Answer Present.']),(' \t ',['yes'])]
        raw={k:{} for k in ['query','query_id','answers','passages','query_type']}
        for i,(q,a) in enumerate(examples):
            key=str(i)
            for col,val in [('query',q),('query_id',i),('answers',a),('passages',[]),('query_type','DESCRIPTION')]:raw[col][key]=val
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/'source.gz'
            with gzip.open(source,'wt') as f:json.dump(raw,f)
            clean.build(source,Path(d)/'out')
            r=json.loads((Path(d)/'out/reports/cleaning_report.json').read_text())
            self.assertEqual(r['retained_rows'],2)
            self.assertEqual(r['counts']['conflicting_duplicate_rows_removed'],2)
            self.assertEqual(r['counts']['consistent_duplicate_rows_removed'],1)
            self.assertEqual(r['counts']['missing_or_invalid_answers'],1)
    def test_preserves_meaning(self):
        self.assertEqual(clean.normalize('  What\tIS café?\n'), 'What IS café?')

if __name__=='__main__':unittest.main()
