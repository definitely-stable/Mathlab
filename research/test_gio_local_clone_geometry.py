import copy, json, os, unittest
from pathlib import Path
from gio_local_clone_geometry import certificate
from gio_local_clone_geometry_verify import verify, verify_common, reuse_bound

ROOT=Path(__file__).resolve().parents[1]
DEFAULT=ROOT/'parent_cases.json'
PARENT=os.getenv('GIO_CLONE_PARENT', str(DEFAULT) if DEFAULT.exists() else None)

class LocalCloneTests(unittest.TestCase):
    def test_exact_fixtures(self):
        c=certificate(PARENT)
        self.assertEqual(len(c['records']),12)
        self.assertEqual(sum(r['metrics']['cycles'] for r in c['records']),420)
        self.assertEqual({r['kind'] for r in c['records']},{'W33','Qminus24','dualQminus42','W34'})
        for row in c['records']:
            self.assertEqual(verify(row),row['metrics'])

    def test_common_neighborhoods(self):
        c=certificate(PARENT);rows=c['common_censuses']
        self.assertEqual(len(rows),29)
        self.assertEqual(sum(r['raw_triples'] for r in rows),22)
        self.assertEqual(sum(r['rainbow_triples'] for r in rows),4)
        self.assertEqual(sum(len(r['cycle_union']) for r in rows),12)
        if PARENT is None:
            from gio_dense_neighborhood import certificate as parent
            case=parent()['cases'][0]
        else:
            case=json.loads(Path(PARENT).read_text())['cases'][0]
        first=copy.deepcopy(rows[0]); first['rows'][0]['cover']=[[],[]]
        with self.assertRaises(ValueError):
            verify_common(case,case['core'],[e for k,e in case['edges'] if k=='D6'],first)

    def test_scope_and_shortfalls(self):
        c=certificate(PARENT)
        self.assertFalse(c['global_gio_counterexample'])
        self.assertFalse(c['full_heavy_survival_claimed'])
        self.assertTrue(all(x['status']=='NOT_FOUND' and x['attempts']==150 for x in c['search_shortfalls']))

    def test_mutations(self):
        row=certificate(PARENT)['records'][0]
        for key in ('owners','flags','f','g'):
            bad=copy.deepcopy(row)
            bad[key][0]=bad[key][1]
            with self.subTest(key=key),self.assertRaises(ValueError):
                verify(bad)
        bad=copy.deepcopy(row);bad['m']+=1
        with self.assertRaises(ValueError):verify(bad)

    def test_factor_reuse(self):
        for row in certificate(PARENT)['records']:
            m=row['m']; self.assertEqual(reuse_bound(3*m,1,m),row['metrics']['cycles'])
        self.assertEqual(reuse_bound(100,2,1),0)
        with self.assertRaises(ValueError):reuse_bound(100,-1,5)

if __name__=='__main__':unittest.main()
