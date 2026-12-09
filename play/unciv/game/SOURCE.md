# Source of this build

This folder is the official browser build of **Unciv** served at
<https://mdnexa.online/play/unciv/>.

* Game: Unciv, by Yair Morgenstern and contributors.
* Upstream source: <https://github.com/yairm210/Unciv>
* Build: the project's own web target (libGDX + TeaVM), published by the
  project at <https://yairm210.github.io/Unciv/web/>
* Licence: Mozilla Public License 2.0. The text is in `LICENSE.txt`.

## What is in the folder

| File | Origin |
| --- | --- |
| `index.html` | The project's web loader page |
| `app.js` | The compiled game (TeaVM output, unmodified) |
| `assets/` | Textures, sounds, rulesets and translations, unmodified |
| `scripts/` | Loader scripts of the web target |
| `SOURCE_COMMIT`, `dependencies.lock.properties` | The commit and dependency pins of this build |

## Changes made here

None. The files come from the project's own published web build, so the game
runs from our domain and calls no other site.

The game saves in the browser's local storage.

## Update

Download the newer published web build, replace everything except the licence
files, keep `SOURCE_COMMIT`, and check that a new game starts before you
publish.
