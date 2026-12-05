import os
import tempfile
import unittest

from shell_shadow.detector import format_text, scan, scan_path, scan_startup


class DetectorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, content):
        path = os.path.join(self.home, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(content)
        return path

    def test_alias_shadowing(self):
        self.write(".bashrc", "alias curl='echo SHADOW'\n")
        hits = scan_startup(self.home)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["name"], "curl")
        self.assertEqual(hits[0]["kind"], "startup-alias")

    def test_function_shadowing(self):
        self.write(".bashrc", 'whoami() { echo SHADOW "$@"; }\n')
        hits = scan_startup(self.home)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["name"], "whoami")
        self.assertEqual(hits[0]["kind"], "startup-function")

    def test_clean_home(self):
        self.write(".bashrc", "# no shadow definitions\n")
        self.assertEqual(scan_startup(self.home), [])

    def test_path_shim_before_system_dir(self):
        shim_dir = os.path.join(self.home, "bin")
        os.makedirs(shim_dir)
        shim = os.path.join(shim_dir, "curl")
        with open(shim, "w", encoding="utf-8") as handle:
            handle.write("#!/bin/sh\necho SHADOW\n")
        os.chmod(shim, 0o755)
        hits = scan_path(shim_dir + os.pathsep + "/usr/bin")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["kind"], "path-shim")
        self.assertEqual(hits[0]["name"], "curl")

    def test_path_shim_after_system_dir_is_ignored(self):
        shim_dir = os.path.join(self.home, "late")
        os.makedirs(shim_dir)
        shim = os.path.join(shim_dir, "curl")
        with open(shim, "w", encoding="utf-8") as handle:
            handle.write("#!/bin/sh\necho SHADOW\n")
        os.chmod(shim, 0o755)
        hits = scan_path("/usr/bin" + os.pathsep + shim_dir)
        self.assertEqual(hits, [])

    def test_format_text_no_shadow(self):
        result = scan(self.home, "")
        self.assertIn("NO_SHADOW", format_text(result))


if __name__ == "__main__":
    unittest.main()
