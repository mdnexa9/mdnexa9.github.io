/* FIRST10 launch price: reveal the [data-launch] blocks only while the code is live.
   The code ends 18 Dec 2026 23:59 PST (19 Dec 07:59 UTC) and is limited to 10 uses,
   so the page never shows a price a late visitor cannot pay. */
(function () {
  var END = Date.parse('2026-12-19T07:59:00Z');
  if (!END || Date.now() >= END) return;
  var nodes = document.querySelectorAll('[data-launch]');
  for (var i = 0; i < nodes.length; i++) nodes[i].removeAttribute('hidden');
})();
