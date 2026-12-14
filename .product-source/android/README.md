# Neon Dodge - Android (Google Play) app

Source of the Google Play bundle `neon-dodge-1.0.aab`.

- Package: `online.mdnexa.neondodge`
- Version: 1.0 (versionCode 1)
- minSdk 26, targetSdk 35
- One `WebView` shows the offline game in `app/src/main/assets/www/`.
- No INTERNET permission. No ads. No analytics.

## Build

Needs JDK 17 and the Android SDK (platform 35, build-tools 35.0.0).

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

## Build that is saved

`../builds/neon-dodge-1.0.aab`
sha256 `2d62d52826974b1d41f448ff0e2ddbe47a1576837fa259ee643cc7ac2c706e6f`
