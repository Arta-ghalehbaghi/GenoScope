"""Small, offline regression tests for the generated reports."""
import csv
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from genoscope import run


class Reports(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / 'out'

    def analyze(self, data):
        source = self.root / 'test.fa'
        source.write_bytes(data)
        with redirect_stdout(io.StringIO()):
            run(source, self.out)
        return (self.out / 'summary.txt').read_text(encoding='utf8')

    def test_pooled_gc_weights_called_bases(self):
        summary = self.analyze(b'>a\nGGGN\n>b\nT\n')
        self.assertIn('Pooled GC (%) 75.0\n', summary)
        self.assertIn('ambiguous 1\n', summary)

    def test_no_calls(self):
        summary = self.analyze(b'>none\nNRYS\n')
        self.assertIn('Pooled GC (%) undefined', summary)
        tree = ElementTree.parse(self.out / 'gc.svg')
        self.assertEqual(tree.findall('.//{*}circle'), [])

    def test_bom_crlf_and_quoted_identifier(self):
        self.analyze(b'\xef\xbb\xbf>a,b text\r\ngc\r\nAT\r\n')
        with (self.out / 'profile.csv').open(encoding='utf8', newline='') as f:
            row, = csv.DictReader(f)
        self.assertEqual((row['identifier'], row['gc_pct']), ('a,b', '50.0'))

    def test_records_are_independent(self):
        summary = self.analyze(b'>a\nATG\n>b\nTAG\n')
        self.assertIn('plus1 0\n', summary)
