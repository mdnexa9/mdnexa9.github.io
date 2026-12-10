# Source of this build

This folder is the browser build of **Shattered Pixel Dungeon** served at
<https://mdnexa.online/play/shattered-pixel-dungeon/>.

* Game: Shattered Pixel Dungeon, by Evan Debenham (00-Evan).
* Upstream source: <https://github.com/00-Evan/shattered-pixel-dungeon>
* Browser port used: <https://github.com/glassesmonkey/shattered-pixel-dungeon-web>
  (a libGDX/TeaVM target added on top of the upstream source; it is not an
  official release of the game).
* Licence: GNU General Public License v3.0. The licence text is in
  `LICENSE.txt`, the GPL text in `GPL-3.0.txt`.

## What is in the folder

| File | Origin |
| --- | --- |
| `app.js` | Compiled from the port repository (TeaVM output, unmodified) |
| `assets/` | The game assets of the upstream project, unmodified |
| `index.html` | Written here: the port's loader page with a viewport tag and a canvas that fits the screen |

## Changes made here

Only `index.html` differs from the port's own loader. The JavaScript and the
assets are byte-for-byte the files the port serves. Nothing calls another site:
the whole game is in this folder.

The game saves in the browser's local storage. No account, no network calls to
us.

## Update

Replace `app.js` and `assets/` with the files of a newer port build, keep the
licence files, and check that the game still starts before you publish.
