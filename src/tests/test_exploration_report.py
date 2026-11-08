"""Accounting checks for sequence deduplication and timestamp-weighted telemetry."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
from dataclasses import replace
from tempfile import TemporaryDirectory
import unittest
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
spec=importlib.util.spec_from_file_location('exploration_report',ROOT/'scripts/exploration_report.py')
report=importlib.util.module_from_spec(spec);spec.loader.exec_module(report)


class ReportTests(unittest.TestCase):
    def test_round_excludes_seed_frozen_history_and_post_exit_results(self):
        from lab import Lab
        from lab.history import configure
        from lab.domain import Evaluation
        from exploration_series import snapshot
        from kernel.utils import now,write_json
        with TemporaryDirectory() as temp:
            root=Path(temp)
            previous=Lab.initialize(root/'prior','arc-nl','arc-nl-vhh-exploration',kind='experiment')
            lab=Lab.initialize(root/'current','arc-nl','arc-nl-vhh-exploration',kind='experiment')
            seq=lab.get(lab.seed()['candidate_id']).sequence
            def variant(owner, name, sequence):
                exp=owner.start_experiment(name)
                batch=owner.register_batch(exp.id,'mpnn',[{'sequence':sequence}],source={'tool':'fixture'})
                seed=owner.get(owner.seed()['structure_id'])
                structure=replace(seed,id='struct-'+name,candidate_id=batch.items[0]['candidate_id'],
                                  chains=seed.chains|{'B':sequence},created_at=now())
                owner.store.put(structure)
                return exp,structure
            historical='A'+seq[1:]
            variant(previous,'prior',historical)
            configure(lab,roots=[root])
            phase=root/'phase';phase.mkdir()
            started=now();write_json(phase/'before.json',snapshot(lab))
            for name,sequence in [('history',historical),('new','C'+seq[1:])]:
                exp,structure=variant(lab,name,sequence)
                lab.store.put(Evaluation(id='eval-'+name,created_at=now(),candidate_id=structure.candidate_id,
                    structure_id=structure.id,experiment_id=exp.id,contract_sha256=lab.campaign.contract_sha256,
                    verdict='pass',checks={},failed_rules=[],source={}))
            write_json(phase/'at-agent-exit.json',snapshot(lab))
            exp,structure=variant(lab,'future','D'+seq[1:])
            lab.store.put(Evaluation(id='eval-future',created_at=now(),candidate_id=structure.candidate_id,
                structure_id=structure.id,experiment_id=exp.id,contract_sha256=lab.campaign.contract_sha256,
                verdict='pass',checks={},failed_rules=[],source={}))
            write_json(phase/'round.json',{'stage':'cold','status':'completed','started_at':started})
            value=report.round_report(lab.workspace.root,phase)['research']
            self.assertEqual(value['first_evaluated_new_sequences'],1)
            self.assertEqual(value['additional_new_sequence_passes'],1)
            self.assertEqual(value['historical_or_known_input_passes'],1)
            self.assertEqual(len(value['new_pass_ids']),1)

    def test_warm_reused_pass_is_not_new_and_pose_repeats_do_not_expand_denominator(self):
        candidates={'a':SimpleNamespace(sequence='ACDE'),'b':SimpleNamespace(sequence='ACDF'),
                    'seed':SimpleNamespace(sequence='AAAA')}
        def ev(cid,verdict):return SimpleNamespace(candidate_id=cid,verdict=verdict,failed_rules=[])
        before=[ev('a','pass')]
        result=report.eval_counts([ev('a','pass'),ev('a','fail'),ev('b','pass'),ev('seed','fail')],candidates,'AAAA',before)
        self.assertEqual(result['unique_evaluated'],3)
        self.assertEqual(result['unique_pass'],2)
        self.assertEqual(result['additional_unique_pass'],1)
        self.assertEqual(result['repeated_sequence_evaluations'],1)
        self.assertEqual(result['newly_evaluated_pass'],1)
        self.assertEqual(result['excluding_seed']['pass_rate'],1.)

    def test_real_timestamps_not_row_counts_define_gpu_interval(self):
        def row(time,util):return {'host':'h','gpu':0,'at':f'2026-11-06T00:00:{time:02d}+00:00','utilization':util,'memory_mb':100}
        start=report.timestamp('2026-11-06T00:00:00+00:00')
        values=report.utilization([row(0,100),row(2,0),row(20,50)],start,start+24,expected_interval=2)
        value=values[0]
        self.assertEqual(value['observed_seconds'],10)
        self.assertEqual(value['mean_utilization_pct'],30)
        self.assertEqual(value['busy_seconds'],4)
        self.assertAlmostEqual(value['coverage_fraction'],10/24)

    def test_script_labels_do_not_treat_all_python_as_waste(self):
        self.assertEqual(report.command_category("python3 -c 'import json; json.load(open(\"result.json\"))'"),'data_handling_script')
        self.assertEqual(report.command_category("python3 -c 'from Bio.PDB import PDBParser; residue=1'"),'scientific_or_mixed_script')
        self.assertEqual(report.command_category('lab show summary'),'ordinary_command')


if __name__=='__main__':unittest.main()
