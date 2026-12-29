"""The audit's shape cases: which networks, which one controls, what falls back."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
AUDIT = SKILL_DIR / "references" / "audit.md"
SKILL = SKILL_DIR / "SKILL.md"
NETWORKS = SKILL_DIR / "references" / "networks.md"
EXAMPLES = SKILL_DIR / "examples"


def read(path):
    return path.read_text(encoding="utf-8")


def rows():
    return re.findall(r"^\| ([A-Z]\d) \| ([a-z, ]+) \| (.+?) \| (.+?) \|$",
                      AUDIT.read_text(encoding="utf-8"), re.M)


class ShapeTest(unittest.TestCase):
    def test_the_three_shapes_are_described_with_their_cost(self):
        body = read(NETWORKS)
        for shape in ("One network", "One controller, several networks inside it",
                      "Several direct SDKs, a code-level waterfall"):
            self.assertTrue(shape in body, "missing shape: %s" % shape)
        self.assertTrue("one init per SDK" in body)
        self.assertTrue("heaviest shape" in body)
        self.assertTrue("--analyze-size" in body)

    def test_one_controller_is_recommended(self):
        self.assertTrue("Recommend one controller" in read(NETWORKS))

    def test_the_waterfall_ships_and_is_not_sold_as_an_auction(self):
        body = read(NETWORKS)
        self.assertTrue("examples/waterfall_adapter.dart" in body)
        self.assertTrue("sequential fallback, not an auction" in body)
        self.assertTrue("Real arbitration between networks needs a mediator" in body)
        adapter = read(EXAMPLES / "waterfall_adapter.dart")
        self.assertTrue("class WaterfallAdapter implements AdNetworkAdapter" in adapter)
        self.assertTrue("In the order he chose" in adapter)

    def test_the_waterfall_owns_init_and_disposal_per_network(self):
        body = read(NETWORKS)
        self.assertTrue("Init, disposal, failure and the fallback order are all his" in body)
        adapter = read(EXAMPLES / "waterfall_adapter.dart")
        self.assertTrue("One init per network, in order" in adapter)
        self.assertTrue("handle.dispose()" in adapter)

    def test_two_mediators_are_warned_against(self):
        body = read(NETWORKS)
        self.assertTrue("Warn against two mediators" in body)
        self.assertTrue("Two controllers in one app" in read(SKILL_DIR / "references" / "decisions.md"))
        self.assertTrue("Two mediators is a defect" in read(SKILL))

class ShapeCaseTest(unittest.TestCase):
    def row(self, cid):
        return [r for r in rows() if r[0] == cid][0]

    def test_the_shape_case_names_all_three_shapes(self):
        cell = self.row("N4")[3]
        self.assertTrue("one network" in cell)
        self.assertTrue("one controller" in cell)
        self.assertTrue("behind a waterfall" in cell)

    def test_the_shape_is_read_from_the_code_not_the_plan(self):
        self.assertTrue("read from the code" in self.row("N4")[3])

    def test_two_mediators_is_a_finding(self):
        self.assertTrue("two mediator SDKs" in self.row("N5")[3])

    def test_a_fake_auction_is_a_finding(self):
        self.assertTrue("pretends to be an auction" in self.row("N5")[3])

    def test_a_welded_in_network_is_a_finding(self):
        self.assertTrue("adapter file" in self.row("N6")[3])

    def test_account_state_is_a_case(self):
        cell = self.row("N7")[3]
        self.assertTrue("account problem" in cell)
        self.assertTrue("never patched in code" in cell)


if __name__ == "__main__":
    unittest.main()
