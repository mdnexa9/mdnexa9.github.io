# Source of this build

This folder is the browser build of **Bitburner** served at
<https://mdnexa.online/play/bitburner/>.

* Game: Bitburner, by Daniel Y Xie and contributors.
* Upstream source: <https://github.com/bitburner-official/bitburner-src>
* Official web build: <https://bitburner-official.github.io/>
* Licence: Apache License 2.0 with the Commons Clause. The text is in
  `LICENSE.txt`; the plain Apache 2.0 text is in `Apache-2.0.txt`. The Commons
  Clause forbids selling the software; we serve it free, with no ads inside the
  game and no payment of any kind.

## What is in the folder

| File | Origin |
| --- | --- |
| `index.html` | The official web build's loader page |
| `dist/main.bundle.js` | Game code, unmodified |
| `dist/vendor.bundle.js` | Third-party libraries, unmodified |
| `dist/` (other files) | Icons and manifest of the official build, unmodified |

## Changes made here

None to the code. The files are the official build served from this folder, so
the game runs from our domain and calls no other site.

The game saves in the browser's local storage, and the options screen can
export the save to a file.

## Update

Take the newer files from the official web build, replace `index.html` and
`dist/`, keep the licence files, and check that the game still starts before you
publish.
