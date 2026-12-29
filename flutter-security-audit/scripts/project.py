"""Project shape: which files matter, and the cheap text access the checks use.

Standard library only. Nothing here writes to the project.
"""

import fnmatch
import os
from pathlib import Path

SKIP_DIRS = {
    ".git", "build", ".dart_tool", ".gradle", "Pods", ".idea", ".security",
    "node_modules", ".pub-cache", "DerivedData", ".symlinks",
}

TEXT_SUFFIX = {
    ".dart", ".kt", ".java", ".swift", ".m", ".mm", ".h", ".xml", ".plist",
    ".gradle", ".kts", ".pro", ".yaml", ".yml", ".json", ".properties",
    ".entitlements", ".xcconfig", ".sh", ".pbxproj", ".txt", ".md",
}

MAX_BYTES = 512 * 1024


class Project:
    def __init__(self, root):
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise ValueError("not a directory: %s" % root)
        self._files = None
        self._gitignore = None
        self.store_listing = None
        self.artifact = None

    # -- walking ---------------------------------------------------------
    def files(self):
        if self._files is None:
            found = []
            for base, dirs, names in os.walk(self.root):
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
                for name in sorted(names):
                    found.append(Path(base) / name)
            self._files = found
        return self._files

    def rel(self, path):
        try:
            return str(Path(path).resolve().relative_to(self.root))
        except ValueError:
            return str(path)

    def with_suffix(self, *suffixes):
        return [p for p in self.files() if p.suffix in suffixes]

    def named(self, name):
        return [p for p in self.files() if p.name == name]

    def dart(self):
        return [p for p in self.with_suffix(".dart")
                if not p.name.endswith((".g.dart", ".freezed.dart", ".mocks.dart"))]

    def manifests(self):
        return [p for p in self.named("AndroidManifest.xml")]

    def plists(self):
        return [p for p in self.named("Info.plist")]

    def gradles(self):
        return [p for p in self.with_suffix(".gradle", ".kts") if p.name.startswith("build")]

    def proguards(self):
        return [p for p in self.files() if p.name.startswith("proguard")]

    def pubspec(self):
        found = self.named("pubspec.yaml")
        return found[0] if found else None

    def lock(self):
        found = self.named("pubspec.lock")
        return found[0] if found else None

    def network_configs(self):
        return [p for p in self.with_suffix(".xml") if "network_security_config" in p.name]

    def ci_files(self):
        out = []
        for p in self.files():
            parts = p.parts
            if ".github" in parts and "workflows" in parts and p.suffix in (".yml", ".yaml"):
                out.append(p)
            elif p.suffix == ".sh" or p.name in ("Makefile", "Fastfile"):
                out.append(p)
        return out

    # -- reading ---------------------------------------------------------
    def text(self, path):
        try:
            if path.stat().st_size > MAX_BYTES:
                return ""
            return path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""

    def lines(self, path):
        return self.text(path).splitlines()

    # -- gitignore -------------------------------------------------------
    def gitignore(self):
        if self._gitignore is None:
            text = ""
            for p in self.named(".gitignore"):
                text += self.text(p) + "\n"
            self._gitignore = [l.strip() for l in text.splitlines()
                               if l.strip() and not l.strip().startswith("#")]
        return self._gitignore

    def ignored(self, path):
        rel = self.rel(path)
        name = Path(path).name
        for pattern in self.gitignore():
            clean = pattern.lstrip("/")
            if fnmatch.fnmatch(rel, clean) or fnmatch.fnmatch(name, clean):
                return True
            if clean.endswith("/") and rel.startswith(clean):
                return True
        return False
