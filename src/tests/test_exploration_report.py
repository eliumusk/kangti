"""Accounting checks for sequence deduplication and timestamp-weighted telemetry."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('exploration_report',ROOT/'scripts/exploration_report.py')
report=importlib.util.module_from_spec(spec);spec.loader.exec_module(report)


class ReportTests(unittest.TestCase):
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
