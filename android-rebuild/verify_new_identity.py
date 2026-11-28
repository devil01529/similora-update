#!/usr/bin/env python3
"""Static and cryptographic release checks for the first Similora identity."""
import base64, hashlib, json, re, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parent
cfg=json.loads((root/"release-config.json").read_text())
manifest=(root/"AndroidManifest.xml").read_text()
updates=(root/"src/org/similora/app/AppUpdates.java").read_text()
assert cfg["packageName"]=="app.similora.mobile"
assert cfg["versionCode"]==1 and cfg["versionName"]=="3.0.0"
assert re.search(r'<manifest[^>]*package="app\.similora\.mobile"',manifest)
assert 'android:authorities="app.similora.mobile.updates"' in manifest
assert 'android:name="org.similora.app.MainActivity"' in manifest
assert 'android:name="org.similora.app.UpdateFileProvider"' in manifest
assert 'UpdateConfig.PACKAGE_NAME.equals(p.getString("packageName"))' in updates
assert cfg["packageName"] in (root/"src/org/similora/app/UpdateConfig.java").read_text()
envelope=json.loads((root/"similora-update.json").read_text())
payload=base64.b64decode(envelope["payload"],validate=True)
data=json.loads(payload)
assert data["packageName"]==cfg["packageName"]
assert data["repository"]==cfg["repository"]
assert data["versionCode"]==cfg["versionCode"] and data["versionName"]==cfg["versionName"]
apk=root/"build"/("Similora-"+cfg["versionName"]+".apk")
assert apk.is_file() and apk.stat().st_size==data["size"]
assert hashlib.sha256(apk.read_bytes()).hexdigest()==data["sha256"]
assert data["apkUrl"].endswith("/v3.0.0/"+apk.name)
print("New identity static checks and APK hash/metadata checks passed.")
