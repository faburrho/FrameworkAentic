import json
import unittest
from plan_gate import assess, load_catalog, ROOT

class TestGate(unittest.TestCase):
    def setUp(self):
        self.plan=json.loads((ROOT/'assets/plan.example.json').read_text())
        self.role_ids, self.profiles = load_catalog()
    def run_gate(self): return assess(self.plan,self.role_ids, self.profiles)
    def test_sample(self):
        out=self.run_gate(); self.assertTrue(out['estimated_plan_fits_remaining_budget']); self.assertEqual(out['candidate_states']['01'],'READY'); self.assertEqual(out['candidate_states']['03'],'WAIT_AGENT'); self.assertFalse(out['execution_authorized'])
    def test_parallel_candidates(self):
        self.plan['tasks'][0]['state']='COMPLETED'; self.plan['tasks'][1]['state']='COMPLETED'
        out=self.run_gate(); self.assertEqual(out['candidate_states']['03'],'READY'); self.assertEqual(out['candidate_states']['04'],'READY')
    def test_cycle(self):
        self.plan['tasks'][0]['dependencies']=['06']
        with self.assertRaisesRegex(ValueError,'cycle'): self.run_gate()
    def test_unknown_dependency(self):
        self.plan['tasks'][0]['dependencies']=['missing']
        with self.assertRaisesRegex(ValueError,'unknown dependency'): self.run_gate()
    def test_budget(self):
        self.plan['remaining_tokens']=100
        out=self.run_gate(); self.assertFalse(out['estimated_plan_fits_remaining_budget']); self.assertEqual(out['candidate_states']['01'],'PAUSED_BUDGET')
    def test_paid(self):
        self.plan['tasks'][0]['estimated_cost_usd_micros']=1
        self.assertEqual(self.run_gate()['candidate_states']['01'],'WAIT_APPROVAL')
    def test_failed_dependency(self):
        self.plan['tasks'][0]['state']='FAILED'
        states = self.run_gate()['candidate_states']
        for task_id in ('02', '03', '04', '05', '06'):
            with self.subTest(task_id=task_id):
                self.assertEqual(states[task_id], 'BLOCKED')
        self.assertEqual(states['01'], 'FAILED')
    def test_bad_completion(self):
        self.plan['tasks'][1]['state']='COMPLETED'
        with self.assertRaisesRegex(ValueError,'incomplete prerequisite'): self.run_gate()
    def test_negative_estimate(self):
        self.plan['tasks'][0]['estimated_tokens']=-1
        with self.assertRaises(ValueError): self.run_gate()
    def test_canonical_roles(self):
        self.assertTrue(all(task['role_id'] in self.role_ids for task in self.plan['tasks']))
    def test_invalid_plan_shape(self):
        with self.assertRaisesRegex(ValueError, 'plan must be an object'):
            assess([], self.role_ids, self.profiles)

if __name__=='__main__': unittest.main(verbosity=2)
