"""A small Flutter project on disk, for the detection script's tests."""

from pathlib import Path

PUBSPEC = """name: demo
environment:
  sdk: ">=3.0.0 <4.0.0"
  flutter: ">=3.16.0"
dependencies:
  flutter:
    sdk: flutter
  http: ^1.2.0
  shared_preferences: ^2.2.0
dev_dependencies:
  patrol: ^3.0.0
flutter:
  assets:
    - assets/images/
  fonts:
    - family: Cairo
      fonts:
        - asset: assets/fonts/Cairo.ttf
"""

SCREEN = """import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
const apiKey = 'AIzaSyA1234567890abcdefghijklmnopqrstuv';
class HomeScreen extends StatelessWidget {
  Widget build(BuildContext context) => Text('Welcome');
}
"""

DUP = "".join("final line%02d = computeSomethingWithAParameter(line%02d);\n" % (i, i) for i in range(9))

GRADLE = """android {
    defaultConfig {
        applicationId "com.example.demo"
        minSdk 21
        targetSdk 34
    }
    productFlavors {
        dev {
        }
        prod {
        }
    }
    buildTypes {
        release {
            signingConfig signingConfigs.debug
        }
    }
}
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build_project(root):
    write(root / "pubspec.yaml", PUBSPEC)
    write(root / "android" / "app" / "build.gradle", GRADLE)
    write(root / "ios" / "Podfile", "platform :ios, '13.0'\n")
    write(root / "lib" / "main.dart", "void main() => runApp(App());\n")
    write(root / "lib" / "main_dev.dart", "void main() => runApp(App());\n")
    write(root / "lib" / "features" / "home" / "home_screen.dart", SCREEN)
    write(root / "lib" / "core" / "dup_a.dart", DUP)
    write(root / "lib" / "core" / "dup_b.dart", DUP)
    write(root / "test" / "home_test.dart", "void main() { testWidgets('x', (t) async {}); }\n")
    write(root / "test" / "unit_test.dart", "void main() { test('y', () {}); }\n")
    write(root / "integration_test" / "app_test.dart", "void main() { testWidgets('z', (t) async {}); }\n")
    write(root / "l10n.yaml", "template-arb-file: app_en.arb\n")
    write(root / "l10n" / "app_en.arb", '{"hello": "Hello", "bye": "Bye"}')
    write(root / "l10n" / "app_ar.arb", '{"hello": "marhaba"}')
    write(root / ".github" / "workflows" / "release.yml", "run: flutter build appbundle --release\n")
