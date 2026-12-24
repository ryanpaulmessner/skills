"""Keep try-it handoff slots in the builder worker rules every build prompt opens with."""
from pathlib import Path
import unittest


class TryItBriefTest(unittest.TestCase):
    def test_builder_receives_preview_and_walkthrough_handoff_slots(self):
        root = Path(__file__).parents[3]
        worker = (root / "factory/workers/builder/worker.md").read_text()
        brief = (Path(__file__).parents[1] / "brief-template.md").read_text()
        self.assertIn("<<FILL: Browser checks>>", brief)
        browser = worker.split("## Previews and browser checks", 1)[1].split("## Build loop", 1)[0]
        report = worker.split("## Report back", 1)[1]
        for required in ["DEVSERVE_OWNER=try-it-<ticket> devserve up",
                         "builds/<ticket>/walkthrough.json", "seed", "walkthrough record",
                         "Leave the preview running"]:
            self.assertIn(required, browser)
        for required in ["## Try it", "unit", "owner", "URL", "JSON path",
                         "seed commands", "video path"]:
            self.assertIn(required, report)
        self.assertNotIn("devserve", brief)


if __name__ == "__main__":
    unittest.main()
