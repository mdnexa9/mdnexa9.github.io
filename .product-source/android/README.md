# Neon Dodge - Android (Google Play) app

Source of the Google Play bundle `neon-dodge-1.0.1.aab`.

- Package: `online.mdnexa.neondodge`
- Version: 1.0.1 (versionCode 2)
- minSdk 26, targetSdk 36
- One `WebView` shows the offline game in `app/src/main/assets/www/`.
- No INTERNET permission. No ads. No analytics.

## Build

Needs JDK 17 and the Android SDK (platform 36, build-tools 36.0.0).

Play rejects any new bundle that does not target API 36 (Android 16), so
`compileSdk` and `targetSdk` must stay at 36. AGP 8.7.3 is older than that
platform, so `gradle.properties` needs
`android.suppressUnsupportedCompileSdk=36`.

```sh
cp local.properties.txt local.properties   # then edit sdk.dir
export KEYSTORE=/path/to/keystore.jks
export KS_PASS=...                         # store password, not in this repo
export KS_ALIAS=neondodge
gradle -p . bundleRelease
```

Output: `app/build/outputs/bundle/release/app-release.aab`

## Signing key

The upload keystore `keystore.jks` and its password file are **not** in this
public repo. They are in the private repo `mdnexa9/mdnexa-play-keys`.
Keep the key safe: Play rejects every future update signed with another key.

## Builds that are saved

`../builds/neon-dodge-1.0.1.aab` (the one on Google Play)
sha256 `5a812d60b38127911bc0b4547fd2365fbee44835f663808d38f688f56c4dfb83`

`../builds/neon-dodge-1.0.aab` (first build, rejected by Play: targetSdk 35)
sha256 `2d62d52826974b1d41f448ff0e2ddbe47a1576837fa259ee643cc7ac2c706e6f`
