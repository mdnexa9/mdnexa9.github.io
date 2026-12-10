# Source of this build

This folder is the browser build of **DOOM** (the free Freedoom episode) served
at <https://mdnexa.online/play/doom/>.

* Engine: Chocolate Doom, by the Chocolate Doom team. The engine is free
  software under the GNU General Public License v2.0. Upstream:
  <https://github.com/chocolate-doom/chocolate-doom>
* Browser build used: <https://github.com/danborden1/doom-web> — Chocolate Doom
  compiled to WebAssembly with Emscripten, plus a loader page with touch
  controls. Not an official Chocolate Doom release.
* Game data: **Freedoom: Phase 1** 0.13.0, by the Freedoom project.
  <https://github.com/freedoom/freedoom> — the art, levels, monsters and sounds
  are under the BSD 3-Clause licence. The licence text is in
  `FREEDOOM-COPYING.txt`, the credits in `FREEDOOM-CREDITS.txt`.
* No id Software game files are included. Doom is a trademark of id Software;
  this page hosts the free Freedoom data only.

## What is in the folder

| File | Origin |
| --- | --- |
| `websockets-doom.js`, `websockets-doom.wasm` | The Emscripten build from `danborden1/doom-web`, unmodified |
| `freedoom1.wad` | Freedoom Phase 1, 0.13.0, unmodified |
| `default.cfg` | The build's default key and screen settings |
| `index.html` | The loader page: a canvas, a start button, a boot log and the on-screen pad for touch |
| `COPYING`, `GPL-2.0.txt` | The GNU General Public License v2.0, for the engine |
| `LICENSE.txt` | Short licence summary for the two parts |

The engine is GPL-2.0, so the full source of the engine used here is the
`danborden1/doom-web` repository above; the wasm binary is its unmodified
build. Freedoom data is BSD 3-Clause, which allows redistribution with the
copyright notice kept in `FREEDOOM-COPYING.txt`.
