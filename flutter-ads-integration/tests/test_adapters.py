"""One adapter per network: the imports stay inside their own file."""

import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
EXAMPLES = SKILL_DIR / "examples"


def read(path):
    return path.read_text(encoding="utf-8")


class ImportTest(unittest.TestCase):
    ALLOWED = (
        "dart:", "package:flutter/", "package:google_mobile_ads/", "package:web/",
        "package:applovin_max/", "package:unity_ads_plugin/", "package:startapp_sdk/",
        "package:unity_levelplay_mediation/",
    )

    def test_examples_import_only_what_the_plan_adds(self):
        for page in sorted(EXAMPLES.glob("*.dart")):
            for line in read(page).splitlines():
                if not line.startswith("import "):
                    continue
                target = line.split("'")[1]
                if target.startswith(self.ALLOWED) or target.endswith(".dart"):
                    continue
                self.fail("%s imports %s" % (page.name, target))

    def test_every_route_has_an_adapter_file(self):
        adapters = {
            "mobile_ads.dart": "google_mobile_ads",
            "applovin_adapter.dart": "applovin_max",
            "unity_ads_adapter.dart": "unity_ads_plugin",
            "levelplay_adapter.dart": "unity_levelplay_mediation",
            "startio_adapter.dart": "startapp_sdk",
        }
        for name, package in adapters.items():
            body = read(EXAMPLES / name)
            self.assertIn("package:%s/" % package, body, "%s does not import %s" % (name, package))
            self.assertIn("implements AdNetworkAdapter", body, name)

    def test_a_network_stays_in_its_own_adapter(self):
        owners = {
            "google_mobile_ads": "mobile_ads.dart",
            "applovin_max": "applovin_adapter.dart",
            "unity_ads_plugin": "unity_ads_adapter.dart",
            "unity_levelplay_mediation": "levelplay_adapter.dart",
            "startapp_sdk": "startio_adapter.dart",
        }
        for package, owner in owners.items():
            for page in sorted(EXAMPLES.glob("*.dart")):
                if page.name == owner:
                    continue
                self.assertFalse("package:%s/" % package in read(page),
                                 "%s imports %s, which belongs to %s" % (page.name, package, owner))

    def test_the_dead_and_unsupported_packages_are_never_imported(self):
        for page in sorted(EXAMPLES.glob("*.dart")):
            body = read(page)
            for package in ("facebook_audience_network", "google_adsense"):
                self.assertFalse(package in body, "%s imports %s" % (page.name, package))

    def test_the_mobile_sdk_stays_out_of_the_web_adapter(self):
        self.assertFalse("google_mobile_ads" in read(EXAMPLES / "web_ads.dart"))


if __name__ == "__main__":
    unittest.main()
