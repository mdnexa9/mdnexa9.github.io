/* ECHO20 launch price: 20% off ECHO on Gumroad for one week.
   The code ends 23 Dec 2026 23:59 PST (24 Dec 07:59 UTC).
   While it is live: [data-echo20] blocks show, [data-echo-buy] links carry
   code=ECHO20 and the discounted label, and [data-echo-price] shows the new price.
   After the deadline the page stays on the base $19 and the plain link. */
(function () {
  var END = Date.parse('2026-12-24T07:59:00Z');
  if (!END || Date.now() >= END) return;
  var nodes = document.querySelectorAll('[data-echo20]');
  for (var i = 0; i < nodes.length; i++) nodes[i].removeAttribute('hidden');
  var links = document.querySelectorAll('a[data-echo-buy]');
  for (var j = 0; j < links.length; j++) {
    var a = links[j];
    try {
      var u = new URL(a.href, location.href);
      u.searchParams.set('code', 'ECHO20');
      a.href = u.toString();
    } catch (e) {}
    var label = a.getAttribute('data-echo-text');
    if (label) a.textContent = label;
  }
  var prices = document.querySelectorAll('[data-echo-price]');
  for (var k = 0; k < prices.length; k++) {
    var txt = prices[k].getAttribute('data-echo-price');
    if (txt) prices[k].textContent = txt;
  }
})();
