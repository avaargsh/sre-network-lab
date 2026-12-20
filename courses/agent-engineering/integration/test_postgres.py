"""Real database acceptance: each operation starts a fresh Python process.

Requires an actual disposable PostgreSQL server at AGENT_LAB_PG_DSN.
Missing configuration is a hard failure, not a skipped or simulated check.
"""
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path

class PostgreSQL(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.environ.get("AGENT_LAB_PG_DSN"):
            raise RuntimeError("AGENT_LAB_PG_DSN required for real database test")
    def run_cli(self,mode,tenant,user="u",thread="a",value="fixture",tickets=None):
        cmd=[sys.executable,"-m","labs.postgres_lab",mode,"--allow-test-db","--tenant",tenant,"--user",user,"--thread",thread,"--value",value]
        if tickets: cmd+=["--tickets",str(tickets)]
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
        self.assertEqual(r.returncode,0,f"{mode} subprocess failed (inspect local sanitized logs)")
        return json.loads(r.stdout)
    def test_persistence_across_processes_and_scope(self):
        tenant="lab-"+uuid.uuid4().hex
        self.run_cli("init",tenant)
        self.assertEqual(self.run_cli("memory",tenant,value="one")["messages"],["one"])
        self.assertEqual(self.run_cli("memory",tenant,value="two")["messages"],["one","two"])
        self.run_cli("remember",tenant,value="SRE")
        self.assertEqual(self.run_cli("memory",tenant,thread="b",value="third"),{"messages":["third"],"preference":"SRE"})
        self.assertEqual(self.run_cli("memory",tenant,user="different",value="isolated"),{"messages":["isolated"],"preference":None})
        self.assertEqual(self.run_cli("memory",tenant+"-other",value="other tenant"),{"messages":["other tenant"],"preference":None})
        self.run_cli("forget",tenant)
        self.assertIsNone(self.run_cli("memory",tenant,value="after deletion")["preference"])
    def test_approval_resume_and_no_duplicate_effect(self):
        tenant="lab-"+uuid.uuid4().hex
        self.run_cli("init",tenant)
        with tempfile.TemporaryDirectory() as d:
            tickets=Path(d)/"local.sqlite"
            self.assertEqual(self.run_cli("approval",tenant,tickets=tickets)["status"],"waiting")
            self.assertFalse(tickets.exists())
            self.assertEqual(self.run_cli("resume",tenant,value="approved",tickets=tickets)["status"],"executed")
            self.run_cli("approval",tenant,thread="reject",tickets=tickets)
            self.assertEqual(self.run_cli("resume",tenant,thread="reject",value="rejected",tickets=tickets)["status"],"rejected")
            # A fresh checkpoint replay of the same synthetic operation (same thread)
            # still has the same operation ID; the local unique key prevents duplication.
            self.run_cli("approval",tenant,tickets=tickets)
            self.run_cli("resume",tenant,value="approved",tickets=tickets)
            with sqlite3.connect(tickets) as conn:
                self.assertEqual(conn.execute("SELECT count(*) FROM tickets").fetchone()[0],1)
