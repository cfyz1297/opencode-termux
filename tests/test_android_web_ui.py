#!/usr/bin/env python3
"""The Android build is the headless CLI, without upstream's Rune Web bundle."""

import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMPILE = ROOT / "scripts" / "compile.sh"


class AndroidWebUiTests(unittest.TestCase):
    def test_the_build_skips_the_rune_web_bundle(self):
        command = next(line for line in COMPILE.read_text().splitlines()
                       if "bun script/build.ts" in line)
        self.assertIn("--skip-web-ui", command)


if __name__ == "__main__":
    unittest.main()
