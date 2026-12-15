"""Smoke test the CLI without launching a live language model."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Entry(unittest.TestCase):
    def test_launcher(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for exe in ['latexmk','pdftoppm','pdftotext','codex']:
                f = root / exe
                f.write_text('#!/bin/sh\nprintf "%s\\n" "$@" >"$CAPTURE/argv"\ncat >"$CAPTURE/prompt"\n')
                f.chmod(0o755)
            env = dict(os.environ, PATH=folder+os.pathsep+os.environ['PATH'], CAPTURE=folder)
            r = subprocess.run(['bash',ROOT/'run.sh',root], env=env, text=True, capture_output=True)
            self.assertNotEqual(r.returncode,0, 'A successful CLI exit alone must not pass the workflow')
            self.assertIn('workspace-write',(root/'argv').read_text().splitlines())
            self.assertIn(str(ROOT/'SKILL.md'),(root/'prompt').read_text())
            self.assertIn('state.json',r.stderr)

    def test_wrong_project(self):
        r = subprocess.run(['bash',ROOT/'run.sh',ROOT],capture_output=True,text=True)
        self.assertEqual(r.returncode,2)

    def test_dna_index(self):
        import json
        data = (ROOT/'skills/mcm-writing-dna/references/papers.jsonl').read_text().splitlines()
        self.assertEqual(len({json.loads(line)['sha256'] for line in data}),308)
        self.assertEqual(sum(json.loads(line)['pages'] for line in data),7893)
