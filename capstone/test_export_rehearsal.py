import tempfile,unittest,runpy,json,copy
from pathlib import Path
collect=runpy.run_path(str(Path(__file__).with_name("export-rehearsal.py")))["collect"]
class ExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"alerts.json"
        common=dict(agent={"id":"001","name":"neolabs-capstone-vcc"},timestamp="2026-12-14T10:00:00+00:00")
        artifact="/var/lib/neolabs-capstone/monitored/phase6-check-20261214T100000Z-123.txt"
        self.rows=[dict(common,id="123.1",rule={"id":"554","groups":["syscheck"]},syscheck={"path":artifact,"event":"added"},full_log="not exported"),dict(common,id="123.2",rule={"id":"553","groups":["syscheck"]},syscheck={"path":artifact,"event":"deleted"})]
    def tearDown(self): self.tmp.cleanup()
    def write(self,rows): self.path.write_text("\n".join(json.dumps(x) for x in rows)+"\n")
    def test_export(self):
        self.write(self.rows)
        r=collect([self.path],["123.1","123.2"])
        self.assertEqual(len(r["alerts"]),2)
        self.assertNotIn("full_log",r["alerts"][0])
    def test_reject_scope(self):
        for replacement in ({"agent":{"id":"000","name":"server"}},{"rule":{"id":"110500","groups":["neolabs_capstone_fixture"]}},{"syscheck":{"path":"/etc/passwd","event":"added"}}):
            rows=copy.deepcopy(self.rows);rows[0].update(replacement);self.write(rows)
            with self.assertRaises(ValueError): collect([self.path],["123.1","123.2"])
    def test_missing(self):
        self.write(self.rows)
        with self.assertRaises(ValueError): collect([self.path],["123.1","123.3"])
if __name__=="__main__": unittest.main()
