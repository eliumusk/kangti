"""Warm launch must use the inherited campaign, history and configured pool."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'scripts'))
from exploration_series import run_chain, validate_chains, task_text, STOP, LaunchSlots
from lab import Lab
from kernel.utils import write_json, now


class WarmSeriesTests(unittest.TestCase):
    def test_launch_slots_space_first_and_following_rounds(self):
        clock = [100.]
        waited = []
        def wait(seconds):
            waited.append(seconds)
            clock[0] += seconds
            return False
        with patch('exploration_series.time.monotonic',side_effect=lambda:clock[0]), patch.object(STOP,'wait',side_effect=wait):
            slots=LaunchSlots(120)
            self.assertTrue(slots.wait())
            self.assertTrue(slots.wait())
            clock[0] += 300
            self.assertTrue(slots.wait())
            self.assertTrue(slots.wait())
        self.assertEqual(waited,[0.,120.,0.,120.])
        with patch.object(STOP,'wait',return_value=True):
            self.assertFalse(LaunchSlots(120).wait())

    def test_two_rounds_inherit_history_on_canonical_path_without_residents(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)/'warm';root.mkdir();(root/'arc').mkdir()
            lab=Lab.initialize(Path(tmp)/'cold','arc-nl','arc-nl-vhh-exploration',kind='experiment')
            exp=lab.start_experiment('previous hypothesis')
            lab.note(exp.id,'Preserved cold evidence')
            (root/'arc/campaign').symlink_to(lab.workspace.root,target_is_directory=True)
            model={'model':'qwen3.8-flash','target':'arc-nl','site':'arc-nl-vhh-exploration'}
            manifest={'rounds':['warm1','warm2'],'round_seconds':60,'parallel_evaluations':2,'history_mode':'isolated',
                      'pool':{'local_endpoint':'http://pool','token_file':'/tmp/test-token','resident_models':[]}}
            validate_chains(root,{'arc':model},manifest,True)
            commands=[]
            class Finished:
                pid=123;returncode=0
                def poll(self):return 0
            def start(argv, **kwargs):
                commands.append((argv,kwargs))
                session=lab.workspace.root/'launches'/f'launch-{len(commands)}';session.mkdir(parents=True)
                write_json(session/'launch.json',{'status':'completed','started_at':now(),'timeout_seconds':60})
                (session/'console.log').write_text('Final report '+str(len(commands)))
                return Finished()
            STOP.clear()
            with patch('exploration_series.subprocess.Popen',side_effect=start), patch('exploration_series.cleanup_session'):
                records=run_chain(root,'arc',model,manifest,resume=True)
            self.assertEqual([r['stage'] for r in records],['warm1','warm2'])
            for argv,kwargs in commands:
                self.assertEqual(argv[argv.index('--root')+1],str(lab.workspace.root))
                self.assertEqual(argv[argv.index('--resident-models')+1],'')
                self.assertEqual(argv[argv.index('--history-mode')+1],'isolated')
                self.assertEqual(kwargs['env']['KANGTI_LAB_PARALLEL_EVALUATIONS'],'2')
            first=root/'arc/warm1';second=root/'arc/warm2'
            self.assertIn(exp.id,(first/'inherited-history.md').read_text())
            self.assertIn(exp.id,(second/'inherited-history.md').read_text())
            self.assertNotIn('Final report 1',(second/'inherited-history.md').read_text())
            self.assertNotIn('previous hypothesis',(first/'inherited-history.md').read_text())
            self.assertIn(exp.id,json.loads((first/'before.json').read_text())['ids']['experiment'])

    def test_wrong_directory_or_target_fails_before_launch(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'arc').mkdir()
            Lab.initialize(root/'arc/campaign','arc-nl','arc-nl-vhh-exploration')
            with self.assertRaisesRegex(ValueError,'differs'):
                validate_chains(root,{'arc':{'target':'il4ra','site':'il4ra-vhh-exploration'}},{},True)
            with self.assertRaises(FileNotFoundError):
                validate_chains(root/'arc',{'arc':{'target':'arc-nl','site':'arc-nl-vhh-exploration'}},{},True)

    def test_default_round_uses_target_pool_and_isolation_is_explicit(self):
        shared = task_text('', 'cold', 60)
        isolated = task_text('', 'cold', 60, 'isolated')
        self.assertIn('同靶点', shared)
        self.assertNotIn('不要读取其他 campaign', shared)
        self.assertIn('不要读取其他 campaign', isolated)
        self.assertIn('共享经验的首轮', shared)
        warm = task_text('', 'warm1', 60, 'isolated')
        self.assertIn('previous-round-summary.md', warm)
        self.assertIn('不要读取其他 campaign', warm)


if __name__=='__main__':unittest.main()
