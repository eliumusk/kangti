"""Origin accounting must distinguish known imports from explicit derivatives."""
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'scripts'))
from fleet_observe import scientific_counts
from lab.domain import Candidate,CandidateSet,Evaluation


class FleetAccountingTests(unittest.TestCase):
    def test_known_sequence_cannot_become_new_by_reimporting_with_a_parent(self):
        records = {}
        for name, seq in [('seed','ACDE'),('known','ACDF'),('mutant','ACDG')]:
            candidate = Candidate(id=name,created_at='2026-01-01',sequence=seq,sequence_sha256=name)
            evaluation = Evaluation(id='eval-'+name,created_at='2026-01-02',candidate_id=name,
                                    structure_id='struct-'+name,experiment_id='exp-test',contract_sha256='test',
                                    verdict='pass',checks={},failed_rules=[],source={'tool':'fixture'})
            records[candidate.id]=candidate;records[evaluation.id]=evaluation
        for identifier, date, candidate, category, parents in [
            ('set-known','2026-01-01','known','imported',[]),
            ('set-derived','2026-01-02','mutant','modified',['known']),
            ('set-reimport','2026-01-03','known','modified',['mutant'])]:
            batch = CandidateSet(id=identifier,created_at=date,experiment_id='exp-test',method='imported',
                                 items=[{'candidate_id':candidate,'parent_ids':parents}],source={'category':category})
            records[batch.id]=batch
        lab = SimpleNamespace(store=SimpleNamespace(read=lambda:records),seed=lambda:{'candidate_id':'seed'})
        result=scientific_counts(lab)
        self.assertEqual(result['unique_pass'],3)
        self.assertEqual(result['new_unique_evaluated'],1)
        self.assertEqual(result['new_unique_pass'],1)
        self.assertEqual(result['pass_origin_counts'],{'provided_seed':1,'imported':1,'modified':1})


if __name__ == '__main__':unittest.main()
