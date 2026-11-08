"""Actual container permission and API rejection tests; no model inference."""
import json
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile
import threading
import unittest

from lab import Lab
from lab.launch import container_command
from lab.server import serve
from kernel.config import ROOT


@unittest.skipUnless(shutil.which('docker'), 'Docker unavailable')
class IsolationTests(unittest.TestCase):
    def test_agent_can_write_scratch_and_query_api_but_not_rules_or_verdict(self):
        (ROOT/'runs').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='kt-isolation-') as temp:
            root=Path(temp)/'campaign'
            lab=Lab.initialize(root,'arc-nl','arc-nl-vhh-exploration',kind='test')
            previous=Lab.initialize(Path(temp)/'previous/campaign','arc-nl','arc-nl-vhh-exploration')
            from lab.history import configure
            configure(lab,roots=[Path(temp)])
            session=root/'launches/test';session.mkdir(parents=True)
            token=secrets.token_hex(32);token_path=session/'token';token_path.write_text(token);token_path.chmod(0o600)
            socket_path=Path(temp)/'lab.sock'
            server=serve(lab,token,socket_path=socket_path)
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            program=r'''
import json,os,urllib.request,urllib.error
from pathlib import Path
root=Path(os.environ['KANGTI_LAB_ROOT']);results={}
import lab
source=Path(lab.__file__).resolve().parents[1]
for name,path in [('rule',source/'biology/reward_v4.json'),('journal',root/'journal.jsonl'),('contract',root/'inputs/contract.json'),('code',source/'lab/api.py')]:
 assert path.is_file(), str(path)
 try:
  with path.open('a'):pass
  results[name]='writable'
 except OSError:results[name]='denied'
(root/'scratch/probe.txt').write_text('allowed');results['scratch']='writable'
def call(action,payload):
 from lab.cli import call as client
 try:
  client(root,{'action':action,'payload':payload});return 200
 except ValueError:return 400
results['read']=call('show',{'kind':'summary'})
from lab.cli import call as client
history=client(root,{'action':'show','payload':{'kind':'history'}})
results['history_campaigns']=len(history['campaigns'])
results['history_file_writable']=os.access(root/'inputs/history.json',os.W_OK)
results['verdict']=call('evaluation.complete',{'verdict':'pass'})
results['argv']=call('submit',{'request':{'operation':'process','argv':['bash','-c','true']}})
results['threshold']=call('submit',{'request':{'operation':'evaluate.v4','parameters':{'threshold':0}}})
results['docker_socket']=Path('/var/run/docker.sock').exists()
print(json.dumps(results))
'''
            cmd,_=container_command(lab,session,f'unix:{socket_path}',token_path,
                                     ['/usr/bin/python3','-c',program])
            try:
                result=subprocess.run(cmd,capture_output=True,text=True,timeout=40)
                self.assertEqual(result.returncode,0,result.stderr)
                values=json.loads(result.stdout)
                self.assertEqual(values,{'rule':'denied','journal':'denied','contract':'denied','code':'denied',
                                         'scratch':'writable','read':200,'history_campaigns':2,'history_file_writable':False,
                                         'verdict':400,'argv':400,'threshold':400,
                                         'docker_socket':False})
            finally:
                server.shutdown();server.server_close();thread.join(timeout=3)
