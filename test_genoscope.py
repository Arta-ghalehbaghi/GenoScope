import unittest
from genoscope import records, reverse_complement, spans, profile, ALPHABET


class Checks(unittest.TestCase):
    def test_wrap(self):
        self.assertEqual(list(records('>a desc\nac\ng\n>b\nt')), [('a','ACG'),('b','T')])

    def test_invalid(self):
        for text in ('', 'AC', '>a\nZ', '>a\nA\n>a\nT', '>a\n>b\nT'):
            with self.assertRaises(ValueError):
                list(records(text))

    def test_iupac(self):
        self.assertEqual(reverse_complement(reverse_complement(ALPHABET)), ALPHABET)
        self.assertEqual(reverse_complement('ACGTRY'), 'RYACGT')

    def test_gc(self):
        self.assertEqual(profile('x','GCATNN')['gc_pct'], 50)
        self.assertIsNone(profile('x','NN')['gc_pct'])

    def test_reverse(self):
        self.assertEqual(profile('x','TTACAT')['minus1'], 1)

    def test_nested_and_partial(self):
        self.assertEqual(spans('ATGATGTAAATG',0), 1)

    def test_break(self):
        self.assertEqual(spans('ATGNNNTGA',0), 0)

    def test_frames(self):
        for offset in range(3):
            self.assertEqual(spans('C'*offset+'ATGTAGATGTGAATGTAA', offset), 3)
