# Source of this build

This folder is the browser build of **OpenTTD** served at
<https://mdnexa.online/play/openttd/>.

* Game: OpenTTD, by the OpenTTD contributors. Free software under the GNU
  General Public License version 2.0. Upstream:
  <https://github.com/OpenTTD/OpenTTD>
* Browser build used: the WebAssembly port at
  <https://github.com/swords02/openttd-online>, pinned at commit
  `d9736f76d80a3677d473578d6248e65ef2239f77`, taken as published by the
  PlayChive mirror. Not an official OpenTTD release.
* Graphics: **OpenGFX 8.0** — <https://github.com/OpenTTD/OpenGFX>, GPL-2.0.
* Sound: **OpenSFX 1.0.3** — <https://github.com/OpenTTD/OpenSFX>, CC BY-SA 3.0
  for the collection.
* Music: **OpenMSX 0.4.2** — <https://github.com/OpenTTD/OpenMSX>, GPL-2.0.
* No Transport Tycoon Deluxe files are included or requested.

## What is in the folder

| File | Origin |
| --- | --- |
| `openttd.js` | The Emscripten loader and engine JavaScript of the port |
| `openttd.wasm` | The engine, compiled to WebAssembly |
| `openttd.data` | The preloaded game scripts and language files |
| `openttd-basesets.data`, `openttd-basesets.js` | OpenGFX, OpenSFX, OpenMSX, fonts and the title screen, packed for the browser |
| `lang/` | English and Egyptian Arabic language files from the same build |
| `index.html` | Written here: a canvas, a loading screen and the Module settings that tell the engine where its files are |
| `ENGINE-COPYING.txt` | GPL-2.0 text for the engine |
| `OPENGFX-LICENSE.txt`, `OPENMSX-LICENSE.txt`, `OPENSFX-LICENSE.txt` | Licence texts for the three base sets |
| `LICENSE.txt` | Short licence summary for all the parts |

The engine is GPL-2.0, so the corresponding source is the port repository and
the upstream OpenTTD repository named above. The wasm binary is the port's
unmodified build. The base sets are GPL-2.0 and CC BY-SA 3.0, which allow
redistribution with their notices kept in this folder.
