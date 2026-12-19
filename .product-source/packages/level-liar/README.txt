Level Liar — a 100-room trap platformer in one HTML file
MD Nexa · support: mdnexa9@gmail.com

WHAT THIS IS
One file, index.html (about 120 KB). Open it in any modern browser and the game
runs. No server, no build step, no npm, no account, no tracking, no network
call. It works offline, on a desktop and on a phone.

THE GAME
Every room shows you one thing and does another: the floor collapses, spikes
drop from the ceiling, the exit slides away and some signs lie. There are 100
rooms in ten chapters, a room select, a pause menu and a death counter per run.
Every jump is one full jump, so a tap and a long press give the same arc.

Controls
  Left / Right or A / D   move
  Space or Up             jump
  R                       restart the room
  Phone                   on-screen pad: left, right, jump
  Esc / P                 pause menu

HOW TO EDIT
The game is plain HTML, CSS and JavaScript inside index.html. The room list is
the LEVELS array in the script near the bottom of the file (search for
"const LEVELS"); each room is a small block of text that draws walls, spikes,
the door and the trick it plays. The colours sit in the :root block at the top
of the <style> tag. Save the file and reload the page.

LICENCE
See LICENSE.txt. Use the game in your own apps and sites, including paid ones.
Do not resell or republish the game file itself.

Play it free: https://mdnexa.online/play/level-liar/
