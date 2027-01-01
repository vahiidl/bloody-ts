"""Run from native/blood with python3 -B locales/test_pack.py."""
import contextlib
import io
import tempfile
import unittest
from unittest.mock import patch

import pack


class CatalogueTests(unittest.TestCase):
    def test_packed_files_and_complete_drafts(self):
        warnings = io.StringIO()
        with contextlib.redirect_stderr(warnings):
            pack.compile_all(verify=True)
        self.assertEqual(warnings.getvalue(), "")

    def test_regional_plural_categories(self):
        for tag in ('zh-CN','ja','ko'):
            self.assertEqual(pack.categories(tag), ['other'])
        self.assertEqual(pack.categories('pt-BR'), ['one','many','other'])
        self.assertCountEqual(pack.categories('ar'), ['zero','one','two','few','many','other'])

    def test_one_file_lists_all_issues_at_once(self):
        base = pack.load(pack.here / "en.txt")
        sample = ("@name\tPolski\nOpen\t" + "W"*20 +
                  "\nNot an app key\tTest\n{count} days @few\t{wrong} dni"
                  "\n{count} days @two\t{count} dni\n")
        report = io.StringIO()
        with patch.object(pack.pathlib.Path, "read_bytes", return_value=sample.encode()), \
                contextlib.redirect_stderr(report), self.assertRaises(ValueError):
            pack.read_locale(pack.here / "pl.txt", base, True)
        for issue in ("missing Language", "unknown key", "wrong plural", "wrong placeholder", "over-long"):
            self.assertIn(issue, report.getvalue())

    def test_new_file_registers_itself_and_region_inherits_parent(self):
        en = pack.here / "en.txt"
        generated = {}
        def capture(path, data, verify):
            generated[path.name] = data
        with tempfile.TemporaryDirectory() as tmp:
            root = pack.pathlib.Path(tmp)
            (root / "en.txt").write_bytes(en.read_bytes())
            (root / "pl.txt").write_text("@name\tPolski\nLanguage\tJęzyk\n")
            (root / "pl-PL.txt").write_text("@name\tPolski (Polska)\n")
            with patch.object(pack, "here", root), patch.object(pack, "emit", capture), \
                    contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                pack.compile_all()
        data = generated["l10n_data.blood"]
        self.assertIn('["en", "pl", "pl-PL"]', data)
        self.assertIn('"Polski"', data)
        for code in ("pl","pl-PL"):
            encoded = data.split(f'"{code}" => unpack_catalogue("', 1)[1].split('"', 1)[0]
            values = pack.zlib.decompress(pack.base64.b64decode(encoded)).decode().splitlines()
            self.assertIn("Język", values)
        self.assertEqual(pack.categories("pl"), ["one","few","many","other"])
        self.assertIn("pl.json", generated)

    def test_invalid_entries_are_rejected(self):
        for line in (
            "Missing tab", "Test\tone\nTest\ttwo", "Test\tvalue\0end",
            "Test\tstart\rend", "Test\tcut\u202eoff", "Test\t",
            "Hello {name}\tHallo {user}", "Say {name}\t{name} {name}",
            "Test\t{name", "Test\tx\ty",
        ):
            with self.subTest(line=line), patch.object(pack.pathlib.Path, "read_bytes", return_value=line.encode()):
                with self.assertRaises(ValueError):
                    pack.load(pack.here / "test.txt")

    def test_variable_order_and_pseudo_language(self):
        key = "Message from {from} for {to}"
        target = "Für {to} von {from}"
        self.assertEqual(pack.check(key), pack.check(target))
        pseudo = pack.pseudo(key)
        self.assertEqual(pack.check(key), pack.check(pseudo))
        self.assertGreater(len(pseudo), len(key))


if __name__ == "__main__":
    unittest.main()
