"""Agent observations remain concise and waiting never hides unfinished/error states."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from lab import Lab
from lab.facts import summarize
from lab.api import dispatch
from lab.cli import main, wait_many_call
from lab.jobs import Jobs
from lab.views import Views
from lab.tools.diagnostics import germinal_execution
from lab.tools.base import ToolContext, ToolRequest
from lab.tools.germinal import GerminalTool
from kernel.utils import write_json


class InteractionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.lab = Lab.initialize(Path(self.temp.name)/'campaign','arc-nl','arc-nl-vhh-exploration',kind='test')
        self.jobs = Jobs(self.lab)

    def job(self, key):
        return self.jobs.submit({'operation':'inspect.input','refs':[self.lab.seed()['structure_id']]},key=key,launch=False)

    def test_read_cache_detects_external_appends_and_does_not_share_mutable_records(self):
        from lab.store import Store
        self.lab.store.read()
        other = Lab.open(self.lab.workspace.root)
        note = other.start_experiment("external writer")
        self.assertEqual(self.lab.get(note.id).hypothesis, "external writer")
        state = self.lab.store.read()
        structure = state[self.lab.seed()['structure_id']]
        structure.source['description'] = 'mutation outside store'
        self.assertNotEqual(self.lab.get(structure.id).source['description'], 'mutation outside store')

    def test_seed_is_ready_and_in_target_view(self):
        seed = dispatch(self.lab,{'action':'show','payload':{'kind':'target'}})['seed']
        self.assertEqual(len(self.lab.resolve([seed['structure_id']])),1)
        self.assertEqual(summarize(self.lab)['seed'],seed)

    def test_compact_jobs_retain_errors_and_outputs_without_large_provenance(self):
        j=self.job('compact')
        self.jobs.update(j.id, execution='failed', error={'kind':'tool_error','message':'GPU failure','details':{'log':'x'*20000}},result={'candidate_set_id':'set-partial','items':[{'source':'z'*20000}]}, production='partial')
        full=dispatch(self.lab,{'action':'job.show','payload':{'id':j.id}})
        compact=dispatch(self.lab,{'action':'job.show','view':'compact','payload':{'id':j.id}})
        self.assertEqual(compact['result']['candidate_set_id'],'set-partial')
        self.assertEqual(compact['error']['message'],'GPU failure')
        self.assertLess(len(json.dumps(compact)),len(json.dumps(full))/20)

    def test_any_wait_cursor_suppresses_completed_jobs(self):
        a,b=self.job('a'),self.job('b')
        self.jobs.update(a.id,execution='succeeded')
        first=self.jobs.wait_many([a.id,b.id],mode='any',timeout=0)
        self.assertTrue(first['condition_met'])
        second=self.jobs.wait_many([a.id,b.id],mode='any',timeout=0,cursor=first['cursor'])
        self.assertFalse(second['condition_met']);self.assertEqual(second['jobs'],[])
        self.jobs.update(b.id,execution='cancelled')
        final=self.jobs.wait_many([a.id,b.id],mode='all',timeout=0,cursor=first['cursor'])
        self.assertTrue(final['all_finished']);self.assertEqual([j['id'] for j in final['jobs']],[b.id])
        self.assertEqual(final['jobs'][0]['execution'],'cancelled')

    def test_wait_wakes_when_selected_job_finishes(self):
        a=self.job('async')
        thread=threading.Thread(target=lambda:(time.sleep(.05),self.jobs.update(a.id,execution='succeeded')))
        thread.start()
        try:result=self.jobs.wait_many([a.id],timeout=2)
        finally:thread.join()
        self.assertTrue(result['condition_met'])

    def test_client_owns_long_wait_and_preserves_changed_results(self):
        response1={'jobs':[{'id':'a'}],'cursor':{'a':1},'pending':['a'],'condition_met':False,'all_finished':False}
        response2={'jobs':[{'id':'a','execution':'succeeded'}],'cursor':{'a':2},'pending':[],'condition_met':True,'all_finished':True}
        with patch('lab.cli.call',side_effect=[response1,response2]) as call:
            result=wait_many_call(self.lab.workspace.root,{'action':'job.wait_many','payload':{'ids':['a'],'timeout':300}})
        self.assertEqual(call.call_count,2)
        self.assertLessEqual(call.call_args_list[0].args[1]['payload']['timeout'],60)
        self.assertEqual(result['jobs'][0]['execution'],'succeeded')

    def test_cli_table_and_json_share_api_without_scripts(self):
        j=self.job('view')
        for mode in ['table','compact','json']:
            out=io.StringIO()
            with contextlib.redirect_stdout(out):
                code=main(['--root',str(self.lab.workspace.root),'job','list','--format',mode])
            self.assertEqual(code,0);self.assertIn(j.id,out.getvalue())
            if mode!='table':self.assertIn('result',json.loads(out.getvalue()))

    def test_client_can_reuse_cursor_when_finished_jobs_leave_selection(self):
        a,b=self.job('removed'),self.job('remaining')
        self.jobs.update(a.id,execution='succeeded')
        first=self.jobs.wait_many([a.id,b.id],timeout=0)
        self.jobs.update(b.id,execution='succeeded')
        with patch('lab.cli.call',side_effect=lambda root,command:dispatch(self.lab,command)):
            result=wait_many_call(self.lab.workspace.root,{'action':'job.wait_many','payload':{
                'ids':[b.id],'cursor':first['cursor'],'mode':'any','timeout':0}})
        self.assertTrue(result['condition_met'])
        self.assertEqual([j['id'] for j in result['jobs']],[b.id])
        self.assertEqual(set(result['cursor']),{b.id})

    def test_germinal_warnings_are_not_errors_but_caught_crashes_are(self):
        work=Path(self.temp.name)/'logs-test';(work/'logs').mkdir(parents=True)
        log=work/'logs/stdout.jsonl'
        log.write_text('CUDA warning: optional feature unavailable\n')
        self.assertFalse(germinal_execution(work,'Finished all designs after 2 attempted trajectories.')['errors'])
        log.write_text('[kangti] design crash; skipping trajectory: XlaRuntimeError: DNN library initialization failed\n'*2)
        d=germinal_execution(work,'Finished all designs after 2 attempted trajectories.')
        self.assertEqual(d['attempted_trajectories'],2);self.assertEqual(d['errors'][0]['count'],2)

    def test_germinal_zero_exit_with_internal_crash_is_failed_not_empty(self):
        def fake_step(root, directory, argv, **kw):
            (directory/'logs').mkdir(parents=True)
            (directory/'logs/stdout.jsonl').write_text('[kangti] design crash; skipping trajectory: XlaRuntimeError: DNN failed\n')
            return {'status':'completed'},directory
        with patch('lab.tools.germinal.subprocess.run',return_value=type('Check',(),{'returncode':0})()), patch('lab.tools.germinal.step.run',side_effect=fake_step), patch('lab.tools.germinal._materialize',return_value={'designs':[],'rejected':[],'run_summary':'Finished all designs after 1 attempted trajectories.'}):
            result=GerminalTool().run(ToolRequest('generate',{'max_trajectories':1}),ToolContext(self.lab.workspace,self.lab.campaign))
        self.assertEqual(result.status,'failed');self.assertIn('DNN failed',result.outputs['error'])


if __name__=='__main__':unittest.main()
