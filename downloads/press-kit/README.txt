The Press Kit v1.0 — a press page in one file, English and Arabic
MD Nexa · support: mdnexa9@gmail.com

WHAT THIS IS
One press kit page in a single HTML file. Open press-kit.html in any browser.
No build step, no framework, no network request, no account. It prints.

WHAT IS IN THE ZIP
  press-kit.html        the page, filled with a sample game. Edit the text.
  press-checklist.html  42 checks, printable, one page.
  README.txt            this file.
  LICENSE.txt           what you may do with it.

THE FOUR PARTS A WRITER NEEDS
  1  Fact sheet    release date, platforms, price, developer, contact
  2  Description   one sentence, one paragraph, one long text
  3  Images        logo, icon, key art, three captions screenshots
  4  Contact       a real inbox and a link to the full asset ZIP

HOW TO EDIT
Every visible string carries two attributes:
  data-en="English text"   data-ar="Arabic text"
Change the text inside the quotes. The language buttons swap them, and they
set dir="rtl" for Arabic, so the page flips on its own.

To change the look, edit the variables at the top of the <style> block:
  --ink --muted --line --panel --bg --accent
Delete the <style> block and the page still reads; it just looks plain.

To drop in an image, replace a placeholder box with:
  <img src="logo.png" width="1024" height="1024" alt="Game logo">

To remove Arabic entirely, keep the English attributes and delete the .lang
buttons and the <script> at the bottom. Nothing else depends on them.

WHAT TO REPLACE FIRST
  1  The game name and the one-line description in the hero.
  2  Every row in the fact sheet. Dates and price must be exact.
  3  The three screenshots: 1920x1080, from the running build.
  4  The video links: a 16:9 trailer, a 2:3 portrait cut, one raw clip.
  5  The contact block: a real inbox, a review build, one ZIP link.
  6  Delete the quotes section if you have no real quotes. An empty box
     reads worse than no box.

LICENCE
See LICENSE.txt. Use it on any number of games, including client work.
Do not resell or republish the file itself.

REFUND
30 days. Reply to the Gumroad receipt. You keep the files.
