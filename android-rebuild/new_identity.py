#!/usr/bin/env python3
"""Apply the one-time, explicitly reviewed Similora package/signing identity."""
import argparse, base64, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--package", required=True)
parser.add_argument("--version", required=True)
parser.add_argument("--version-code", required=True, type=int)
parser.add_argument("--certificate-sha256", required=True)
parser.add_argument("--manifest-public-key", required=True)
a = parser.parse_args()

if not re.fullmatch(r"[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*){2,}", a.package):
    raise SystemExit("Invalid Android package ID")
if a.version_code != 1:
    raise SystemExit("First release of a new package identity must start at versionCode 1")
if not re.fullmatch(r"[0-9a-f]{64}", a.certificate_sha256):
    raise SystemExit("Invalid certificate SHA-256")
try:
    key = base64.b64decode(a.manifest_public_key, validate=True)
except Exception as e:
    raise SystemExit("Invalid update public key") from e
if len(key) < 256:
    raise SystemExit("Update public key is unexpectedly short")

manifest = ROOT / "AndroidManifest.xml"
s = manifest.read_text()
# This generator is deliberately one-shot. Never rotate an installed app's keys on a rerun.
if 'package="org.similora.app"' not in s:
    raise SystemExit("A new identity is already initialized; do not generate replacement keys again")
existing_config = ROOT / "release-config.json"
if existing_config.exists() and json.loads(existing_config.read_text()).get("packageName") != "org.similora.app":
    raise SystemExit("A new signing identity is already initialized; use the existing owner keys")
s, n1 = re.subn(r'(<manifest\b[^>]*\bpackage=")[^"]+(")', lambda m: m.group(1) + a.package + m.group(2), s, count=1)
if n1 != 1:
    raise SystemExit("Could not update Android manifest package")
s, n2 = re.subn(r'android:versionCode="[^"]+"', 'android:versionCode="' + str(a.version_code) + '"', s, count=1)
s, n3 = re.subn(r'android:versionName="[^"]+"', 'android:versionName="' + a.version + '"', s, count=1)
s, n4 = re.subn(r'android:authorities="[^"]+"', 'android:authorities="' + a.package + '.updates"', s, count=1)
# Manifest-relative component names would resolve against the new application ID.
# The Java source package intentionally remains org.similora.app.
n5 = s.count('android:name=".MainActivity"')
s = s.replace('android:name=".MainActivity"', 'android:name="org.similora.app.MainActivity"', 1)
n6 = s.count('android:name=".UpdateFileProvider"')
s = s.replace('android:name=".UpdateFileProvider"', 'android:name="org.similora.app.UpdateFileProvider"', 1)
if (n2, n3, n4, n5, n6) != (1, 1, 1, 1, 1):
    raise SystemExit("Could not update manifest version, provider authority or component classes")
manifest.write_text(s)

cfg = {
    "packageName": a.package,
    "versionCode": a.version_code,
    "versionName": a.version,
    "repository": "devil01529/similora-update",
    "apkCertificateSha256": a.certificate_sha256,
    "manifestPublicKey": a.manifest_public_key,
}
(ROOT / "release-config.json").write_text(json.dumps(cfg, indent=2) + "\n")
java = f'''package org.similora.app;
public final class UpdateConfig {{
 public static final String REPOSITORY = "devil01529/similora-update";
 public static final String PACKAGE_NAME = "{a.package}";
 public static final String PUBLIC_KEY = "{a.manifest_public_key}";
 public static final String CERTIFICATE = "{a.certificate_sha256}";
 private UpdateConfig(){{}}
}}
'''
(ROOT / "src/org/similora/app/UpdateConfig.java").write_text(java)
updates = ROOT / "src/org/similora/app/AppUpdates.java"
u = updates.read_text()
u, count = re.subn(r'!"org\.similora\.app"\.equals\(p\.getString\("packageName"\)\)', '!UpdateConfig.PACKAGE_NAME.equals(p.getString("packageName"))', u, count=1)
if count != 1:
    raise SystemExit("AppUpdates package identity guard not found; refusing partial identity migration")
updates.write_text(u)
print("Prepared new identity:", a.package, a.version, "certificate", a.certificate_sha256)
