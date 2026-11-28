import base64
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class NewIdentityTests(unittest.TestCase):
    def test_new_package_identity_rewrites_only_identity_fields(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "android-rebuild"
            source = root / "src/org/similora/app"
            source.mkdir(parents=True)
            (root / "AndroidManifest.xml").write_text(
                '<manifest xmlns:android="http://schemas.android.com/apk/res/android" '
                'package="org.similora.app" android:versionCode="9" android:versionName="2.0.8">'
                '<application><activity android:name=".MainActivity"/><provider android:name=".UpdateFileProvider" android:authorities="org.similora.app.updates"/></application></manifest>'
            )
            (source / "UpdateConfig.java").write_text("package org.similora.app;")
            (source / "AppUpdates.java").write_text(
                'if(!"org.similora.app".equals(p.getString("packageName"))) throw new SecurityException();'
            )
            script = root / "new_identity.py"
            script.write_bytes((Path(__file__).resolve().parents[1] / "android-rebuild/new_identity.py").read_bytes())
            public_key = base64.b64encode(b"x" * 300).decode()
            subprocess.run([
                sys.executable, str(script),
                "--package", "app.similora.mobile",
                "--version", "3.0.0",
                "--version-code", "1",
                "--certificate-sha256", "a" * 64,
                "--manifest-public-key", public_key,
            ], cwd=root, check=True)
            manifest = (root / "AndroidManifest.xml").read_text()
            self.assertIn('package="app.similora.mobile"', manifest)
            self.assertIn('android:versionCode="1"', manifest)
            self.assertIn('android:versionName="3.0.0"', manifest)
            self.assertIn('android:authorities="app.similora.mobile.updates"', manifest)
            self.assertIn('android:name="org.similora.app.MainActivity"', manifest)
            self.assertIn('android:name="org.similora.app.UpdateFileProvider"', manifest)
            cfg = json.loads((root / "release-config.json").read_text())
            self.assertEqual(cfg["packageName"], "app.similora.mobile")
            self.assertEqual(cfg["apkCertificateSha256"], "a" * 64)
            update_config = (source / "UpdateConfig.java").read_text()
            self.assertIn('PACKAGE_NAME = "app.similora.mobile"', update_config)
            self.assertIn(public_key, update_config)
            updates = (source / "AppUpdates.java").read_text()
            self.assertIn('!UpdateConfig.PACKAGE_NAME.equals(p.getString("packageName"))', updates)
            self.assertNotIn('!"org.similora.app".equals', updates)

    def test_rejects_invalid_package(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "android-rebuild"
            (root / "src/org/similora/app").mkdir(parents=True)
            script = root / "new_identity.py"
            script.write_bytes((Path(__file__).resolve().parents[1] / "android-rebuild/new_identity.py").read_bytes())
            result = subprocess.run([
                sys.executable, str(script),
                "--package", "not-valid",
                "--version", "3.0.0",
                "--version-code", "1",
                "--certificate-sha256", "a" * 64,
                "--manifest-public-key", base64.b64encode(b"x" * 300).decode(),
            ], cwd=root, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Invalid Android package ID", result.stderr)


if __name__ == "__main__":
    unittest.main()
