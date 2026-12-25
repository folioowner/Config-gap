import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from config_gap.__main__ import parse, compare, main

class ContractTests(unittest.TestCase):
    def test_missing_and_extra(self):
        self.assertEqual(compare('A=1\nB=2', 'A=9\nC=3'), {'missing':['B'], 'extra':['C'], 'duplicate_expected':[], 'duplicate_actual':[]})
    def test_comments_export_and_quotes(self):
        self.assertEqual(parse('# hello\n export A="a # b" # note\nB=\n'), ({'A','B'}, set()))
    def test_duplicates(self):
        self.assertEqual(parse('A=1\nA=2'), ({'A'}, {'A'}))
    def test_invalid_line_redacted(self):
        with self.assertRaisesRegex(ValueError, '^unsupported assignment at line 1$'):
            parse('private-value')
    def test_multiline_rejected(self):
        with self.assertRaises(ValueError):
            parse('A="secret\nmore"')
    def test_escaped_quote(self):
        self.assertEqual(parse(r'A="hello\"there"'), ({'A'},set()))
    def test_cli_status_and_no_values(self):
        with tempfile.TemporaryDirectory() as d:
            a,b = Path(d)/'expected', Path(d)/'actual'
            a.write_text('A=secret-one')
            b.write_text('A=secret-two\nB=secret-three')
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main([str(a),str(b),'--json']),0)
            self.assertEqual(json.loads(out.getvalue())['extra'],['B'])
            self.assertNotIn('secret',out.getvalue())
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(a),str(b),'--strict']),1)
                b.write_text('C=secret')
                self.assertEqual(main([str(a),str(b)]),1)
    def test_file_error(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main([str(Path(d)/'missing')]),2)

if __name__ == '__main__':
    unittest.main()
