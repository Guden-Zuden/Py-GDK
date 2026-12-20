import subprocess
import sys
import unittest
from pathlib import Path


class TestBaseImportCycle(unittest.TestCase):
    def test_importing_base_does_not_cycle_through_gui(self):
        project_root = Path(__file__).resolve().parents[2]
        result = subprocess.run(
            [sys.executable, "-c", "import pygdk.base"],
            cwd=project_root,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
