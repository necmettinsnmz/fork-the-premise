import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/fork-the-premise/scripts/blind_packet.py"


class BlindPacketTests(unittest.TestCase):
    def invoke(self, rows):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, str(SCRIPT)], input=json.dumps(rows),
                capture_output=True, text=True, cwd=directory,
            )
            self.assertEqual(list(Path(directory).iterdir()), [])
            return result

    def test_packet_preserves_substance_and_omits_provenance(self):
        shared = {"impact": "one fewer retry", "evidence": "inferred", "test": "count retries"}
        rows = [dict(shared, mechanism=name, reviewer=name + "-author") for name in ("x", "y")]
        result = self.invoke(rows)
        self.assertEqual(result.returncode, 0, result.stderr)
        packet = json.loads(result.stdout)
        self.assertEqual([row.pop("id") for row in packet], ["C1", "C2"])
        self.assertCountEqual(packet, [dict(shared, mechanism=name) for name in ("x", "y")])

    def test_incomplete_packet_fails_without_partial_output(self):
        result = self.invoke([{}, {}])
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
