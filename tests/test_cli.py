"""Verify exhibit-collection-links through its installed CLI."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path



def command(*args, expected=0, input=None, cwd=None):
    """Run the installed command and require the expected exit status."""
    result = subprocess.run(["exhibit-collection-links", *args], input=input, text=True, cwd=cwd,
                            capture_output=True, timeout=12)
    if result.returncode != expected:
        raise AssertionError(f"status {result.returncode}: {result.stderr}")
    return result


class CommandTests(unittest.TestCase):
    """Exercise the external command and its resulting state."""


    def test_collection_round_trip(self):
        """Retain the Cyrillic section, repeated filter and fragment."""
        url = command("build", "Зимний сад", "pottery", "glass", "старое стекло").stdout.strip()
        self.assertTrue(url.endswith("topic=pottery&topic=glass&topic=%D1%81%D1%82%D0%B0%D1%80%D0%BE%D0%B5+%D1%81%D1%82%D0%B5%D0%BA%D0%BB%D0%BE#results"))
        self.assertEqual(json.loads(command("open", url).stdout),
                         {"section": "Зимний сад", "topics": ["pottery", "glass", "старое стекло"],
                          "anchor": "results"})
        catalog = Path(__file__).resolve().parents[1] / "examples/catalog.json"
        self.assertEqual(json.loads(command("open", url, "--catalog", catalog).stdout),
                         {"section": "Зимний сад", "topics": ["pottery", "glass", "старое стекло"],
                          "anchor": "results", "exhibits": ["Winter Vase", "Frosted Bowl"]})
        command("open", "https://example.invalid/collections/Other", expected=2)


if __name__ == "__main__":
    unittest.main()
