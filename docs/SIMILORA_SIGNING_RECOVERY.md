# Similora 2.x signing recovery and dual-control release process

**Scope:** preserve only the new Android application, package `org.similora.app`, currently documented as Similora 2.0.8 (version code 9).

## Current verified state

- The public repository contains the Android source/build scripts, the public APK certificate fingerprint and the public update-metadata verification key.
- The private Android keystore (`similora-release.p12`), its password and the update-metadata private key (`update-private.pem`) are not present in the checked repository files.
- The current build instructions say those files were in a private workspace, but the workspace files have not been recovered or verified.
- The existing published 2.0.8 APK is already signed. Its certificate SHA-256 is recorded in `android-rebuild/release-config.json`.
- A public certificate or public update key cannot recreate either private key.

**No replacement keys have been generated, no signing secrets have been configured, and no APK has been published by this recovery change.**

## Hard stop before any release

Do not create replacement signing keys and do not run a release build for distribution until the original files are recovered and their identities verified.

If the original Android keystore is permanently lost, Android will reject an APK signed with a replacement certificate as an update to existing `org.similora.app` installations. The safe fallback is a separately named package (new app identity), with a documented user migration path. Do not uninstall the currently installed Similora 2.x app or clear its data.

If only the update-metadata private key is lost but the original Android keystore is recovered, a carefully tested app update signed with the original Android keystore can install a new metadata trust key. This must be implemented and reviewed as a dedicated transition release; it is not performed by this workflow.

## Recovery search

Check the original build workspace and any available snapshots/backups, prior development computer, encrypted external drives, cloud backups and password manager. Search for:

- `similora-release.p12`
- `store-password`
- `update-private.pem`
- any encrypted archive containing those files

Do not upload the private files to this repository, paste them into chat, or attach them to a public issue/release.

## Dual-control storage model

After the original keys have been recovered and verified:

1. **Owner copy:** keep an encrypted offline archive under the owner's control, separate from GitHub. Include the Android keystore, its password file and the update metadata private key. Use a strong unique archive passphrase; store that passphrase separately in a password manager. Keep a second encrypted copy on a different offline medium.
2. **Automation copy:** configure the following GitHub Actions repository secrets in Settings → Secrets and variables → Actions:
   - `ANDROID_KEYSTORE_BASE64` — base64 encoding of the original `similora-release.p12`
   - `ANDROID_KEYSTORE_PASSWORD` — original keystore password
   - `ANDROID_KEY_ALIAS` — must be `similora` for the current build script
   - `UPDATE_PRIVATE_KEY_PEM` — complete original PEM private key
3. Never put secret values in workflow YAML, repository files, artifacts, logs, release assets, or chat. GitHub Actions secrets are encrypted at rest and exposed to workflows only when explicitly referenced; restrict who can edit workflows and repository settings.
4. Do not delete the owner copy after configuring GitHub. Automation is not a backup.

## Safe first automation run

Run **Actions → Similora signing identity check → Run workflow** only after the original keys have been recovered and the four secrets configured.

This workflow is intentionally a non-publishing identity check:
- it reconstructs the signing files only in the ephemeral runner;
- it rebuilds the current baseline app from the pinned source/assets;
- it verifies the APK certificate against the committed expected SHA-256;
- it verifies that the recovered update private key matches the committed public verification key;
- it uploads only the signed APK and checksum as a short-lived workflow artifact;
- it does not create a GitHub Release, change update metadata, or activate an update.

The baseline build has the same version code as the already-published 2.0.8 APK. It is for identity validation only and must not be distributed as an update.

## Before enabling version releases

A separate reviewed change must:
- increment both Android manifest and release-config version values;
- run build, regression, backup/restore and physical-device upgrade tests;
- verify the APK package, certificate, version, metadata signature, APK size and SHA-256;
- create a draft release first;
- require a human approval before publication and before activating the signed update manifest;
- preserve the legacy app's separate release channel and latest-release endpoint;
- retain the owner-encrypted key archive and a tested restore procedure.

The existing prepared-APK publishing workflow is not a substitute for rebuilding from source with the original private keys. Do not use it to publish a replacement-signed APK.
