#!/usr/bin/env python3
"""Termux never runs a glibc ripgrep.

`bun build --compile` runs on glibc Linux and would embed that target's ripgrep
into the Android Bun; the embedded copy only fails on a device, never in CI.
And when Termux has no `rg`, the ripgrep service must say how to install one
instead of downloading the glibc release. Neither is caught by a green build.
"""

import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMPILE = ROOT / "scripts" / "compile.sh"
PATCH = ROOT / "patches" / "opencode-0003-ripgrep-from-termux.patch"


class AndroidRipgrepTests(unittest.TestCase):
    def test_the_build_does_not_embed_the_glibc_binary(self):
        command = next(line for line in COMPILE.read_text().splitlines()
                       if "bun script/build.ts" in line)
        self.assertIn("--skip-ripgrep", command)

    def test_the_patch_stops_the_download_on_termux(self):
        added = "\n".join(line for line in PATCH.read_text().splitlines()
                          if line.startswith("+") and not line.startswith("+++"))
        self.assertIn('process.env.PREFIX?.startsWith("/data/data/")', added)
        self.assertIn("pkg install ripgrep", added)


if __name__ == "__main__":
    unittest.main()
