import unittest
from planner import *
from fastapi.testclient import TestClient
from app import app
class PlannerTests(unittest.TestCase):
    def test_deterministic(self):self.assertEqual(make_cases(),make_cases())
    def test_slots(self):self.assertEqual(len(make_slots()),90)
    def test_absence(self):self.assertEqual(len(make_slots(3,'A3')),81)
    def test_no_slots(self):self.assertEqual(optimize(make_cases(),[]),{})
    def test_no_cases(self):self.assertEqual(optimize([],make_slots()),{})
    def test_feasibility(self):
        cases=make_cases()
        for f in (greedy,optimize):
            chosen=f(cases,make_slots(3,'A2'))
            self.assertEqual(len({x['slot'] for x in chosen.values()}),len(chosen))
            for c in cases:
                if c['case'] in chosen:self.assertTrue(valid(c,chosen[c['case']]))
    def test_independence(self):
        c=dict(case='a',release=1,deadline=5,value=10,skill='privacy',excluded='A2')
        self.assertFalse(valid(c,dict(day=1,analyst='A2',skills=('privacy',))))
    def test_deadline(self):
        c=dict(case='a',release=2,deadline=3,value=10,skill='privacy',excluded=None)
        self.assertFalse(valid(c,dict(day=4,analyst='A2',skills=('privacy',))))
    def test_specialty(self):
        c=dict(case='a',release=1,deadline=3,value=10,skill='privacy',excluded=None)
        self.assertFalse(valid(c,dict(day=2,analyst='A1',skills=('financial',))))
    def test_release(self):
        c=dict(case='a',release=2,deadline=3,value=10,skill='privacy',excluded=None)
        self.assertFalse(valid(c,dict(day=1,analyst='A2',skills=('privacy',))))
    def test_global_reassignment(self):
        cases=[dict(case='high',release=1,deadline=1,value=10,skill='privacy',excluded=None),
               dict(case='low',release=1,deadline=1,value=9,skill='model',excluded=None)]
        slots=[dict(slot='A',analyst='A3',day=1,skills=('privacy','model')),dict(slot='B',analyst='A2',day=1,skills=('privacy',))]
        result=optimize(cases,slots);self.assertEqual(result['high']['slot'],'B');self.assertEqual(result['low']['slot'],'A')
    def test_objective_dominates(self):
        for seed in range(10):
            d=evaluate(seed)['methods'];self.assertGreaterEqual(d['optimal']['captured_value'],d['greedy']['captured_value'])
    def test_zero_capacity(self):
        for m in evaluate(capacity=0)['methods'].values():self.assertEqual(m['scheduled'],0);self.assertEqual(m['utilization'],0)
    def test_reasons_count(self):
        for m in evaluate()['methods'].values():self.assertEqual(sum(m['unscheduled_reasons'].values())+m['scheduled'],144)
    def test_value_accounting(self):
        for m in evaluate()['methods'].values():self.assertEqual(m['captured_value'],sum(r['value'] for r in m['rows'] if r['slot']))
    def test_schedule_workload_sum(self):
        for m in evaluate()['methods'].values():self.assertEqual(sum(sum(x['days']) for x in m['workload']),m['scheduled'])
class APITests(unittest.TestCase):
    def setUp(self):self.c=TestClient(app)
    def test_plan(self):self.assertEqual(self.c.get('/api/plan?capacity=2').json()['methods']['optimal']['slots'],60)
    def test_bad_absence(self):self.assertEqual(self.c.get('/api/plan?absence=A99').status_code,422)
    def test_bad_n(self):self.assertEqual(self.c.get('/api/plan?n=301').status_code,422)
    def test_csv(self):
        r=self.c.get('/api/plan.csv?n=20');self.assertEqual(r.status_code,200);self.assertEqual(len(r.text.splitlines()),21)
    def test_bad_method(self):self.assertEqual(self.c.get('/api/plan.csv?method=auto').status_code,422)
    def test_static(self):
        for p in ('/','/style.css','/ui.js'):self.assertEqual(self.c.get(p).status_code,200)
if __name__=='__main__':unittest.main()
