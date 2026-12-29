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

    def test_a_network_stays_in_its_own_files(self):
        # One adapter file per network, plus one file per format beside it. A
        # package is imported only by files carrying that network's prefix.
        owners = {
            "google_mobile_ads": "mobile_",
            "applovin_max": "applovin_",
            "unity_ads_plugin": "unity_ads_",
            "unity_levelplay_mediation": "levelplay_",
            "startapp_sdk": "startio_",
        }
        for package, prefix in owners.items():
            for page in sorted(EXAMPLES.glob("*.dart")):
                if page.name.startswith(prefix):
                    continue
                self.assertFalse("package:%s/" % package in read(page),
                                 "%s imports %s, which belongs to the %s files"
                                 % (page.name, package, prefix))

    def test_every_format_has_a_file_beside_its_adapter(self):
        expected = {
            "mobile_": ("mobile_ads.dart", ("mobile_banner.dart", "mobile_native.dart",
                                            "mobile_fullscreen.dart")),
            "applovin_": ("applovin_adapter.dart", ("applovin_banner.dart", "applovin_native.dart",
                                                    "applovin_fullscreen.dart")),
            "startio_": ("startio_adapter.dart", ("startio_banner.dart", "startio_native.dart",
                                                  "startio_fullscreen.dart")),
            "levelplay_": ("levelplay_adapter.dart", ("levelplay_banner.dart", "levelplay_native.dart",
                                                      "levelplay_fullscreen.dart")),
        }
        for prefix, (adapter, formats) in expected.items():
            body = read(EXAMPLES / adapter)
            self.assertIn("implements AdNetworkAdapter", body, adapter)
            for name in formats:
                self.assertTrue((EXAMPLES / name).exists(), "missing %s" % name)
                self.assertIn("import '%s'" % name, body, "%s does not route to %s" % (adapter, name))

    def test_the_dead_and_unsupported_packages_are_never_imported(self):
        for page in sorted(EXAMPLES.glob("*.dart")):
            body = read(page)
            for package in ("facebook_audience_network", "google_adsense"):
                self.assertFalse(package in body, "%s imports %s" % (page.name, package))

    def test_the_mobile_sdk_stays_out_of_the_web_adapter(self):
        self.assertFalse("google_mobile_ads" in read(EXAMPLES / "web_ads.dart"))


if __name__ == "__main__":
    unittest.main()
