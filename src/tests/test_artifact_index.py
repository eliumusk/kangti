"""Cross-host output discovery uses producer receipts, not cached readdir."""
import json
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys
from unittest.mock import patch
from lab.tools.artifact_index import publish,published_files,publishing_command


class ArtifactIndexTests(unittest.TestCase):
    def test_files_remain_readable_when_directory_listing_is_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'final').mkdir();p=root/'final/design.pdb';p.write_text('verified output')
            index=root/'artifact-index.json';publish(root,['final/*.pdb'],index)
            with patch.object(Path,'glob',return_value=iter(())):
                self.assertEqual(published_files(root,index),[p])
            p.write_text('corrupted output')
            with self.assertRaisesRegex(RuntimeError,'integrity'):
                published_files(root,index)

    def test_index_cannot_name_a_file_outside_the_job(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);index=root/'artifact-index.json'
            index.write_text(json.dumps({'version':1,'files':[{'path':'../other','size':0,'sha256':''}]}))
            with self.assertRaisesRegex(ValueError,'escapes'):
                published_files(root,index)

    def test_receipt_is_published_only_after_successful_producer_exit(self):
        repo=Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            success=[sys.executable,'-c',"from pathlib import Path;Path('output.pdb').write_text('finished')"]
            command=publishing_command(repo,root,success,['*.pdb'])
            subprocess.run(command,cwd=root,check=True)
            self.assertEqual(published_files(root,root/'artifact-index.json'),[root/'output.pdb'])
            (root/'artifact-index.json').unlink()
            failed=publishing_command(repo,root,[sys.executable,'-c','raise SystemExit(7)'],['*.pdb'])
            self.assertEqual(subprocess.run(failed,cwd=root).returncode,7)
            self.assertFalse((root/'artifact-index.json').exists())


if __name__=='__main__':unittest.main()
