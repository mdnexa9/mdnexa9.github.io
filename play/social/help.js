/* MD Nexa Arena — help page (/play/help/ and /ar/play/help/).
 * Plain answers to the common questions, plus the ways to reach us:
 * the feedback box on the community page, the contact page and email.
 */
(function () {
  'use strict';
  var D = document, S = window.MDNSocial;
  var root = D.getElementById('help-view');
  if (!root) return;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  function t(ar, en) { return AR ? ar : en; }
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function home(p) { return (AR ? '/ar' : '') + p; }

  var T = {
    eyebrow: t('MD NEXA ARENA · المساعدة', 'MD NEXA ARENA · HELP'),
    h1a: t('كيف يعمل الأركيد.', 'How the arcade works.'),
    h1b: t('أجوبة قصيرة.', 'Short answers.'),
    lead: t('كل ما تحتاج معرفته عن اللعب والنتائج والتعليقات والتحديات، وطرق التواصل معنا.', 'Everything you need to know about playing, scores, comments and challenges, and how to reach us.'),
    tagFree: t('مجاني بلا تثبيت', 'Free, no install'),
    tagAccount: t('حساب اختياري', 'Account is optional'),
    tagHelp: t('مساعدة سريعة', 'Quick help'),
    faqTitle: t('الأسئلة الشائعة', 'Common questions'),
    contactTitle: t('تواصل معنا', 'Contact us'),
    contactText: t('لم تجد جوابًا؟ أرسل لنا رسالة من نموذج المجتمع، أو راسلنا بالبريد مباشرة.', 'Did not find an answer? Send us a message from the community form, or email us directly.'),
    askBtn: t('✉️ اسأل أو اقترح', '✉️ Ask or suggest'),
    communityBtn: t('صفحة المجتمع', 'Community page'),
    contactBtn: t('صفحة التواصل', 'Contact page'),
    emailBtn: t('mdnexa9@gmail.com', 'mdnexa9@gmail.com')
  };

  var FAQ = [
    [t('هل الألعاب مجانية؟', 'Are the games free?'),
     t('نعم. كل الألعاب مجانية، تعمل في المتصفح بلا تثبيت وبلا إعلانات داخل اللعبة. الأركيد يجمع ألعاب MD Nexa وألعابًا مفتوحة المصدر.', 'Yes. Every game is free, runs in the browser with no install and no ads inside the game. The arcade holds MD Nexa games and open-source games.')],
    [t('هل أحتاج حسابًا لألعب؟', 'Do I need an account to play?'),
     t('لا. العب مباشرة. تقدّمك ونتائجك المحلية تبقى في متصفحك. الحساب الدائم (13 عامًا أو أكثر) يحفظ تقدّمك على كل أجهزتك ويُظهرك في لوحة الصدارة والتحديات والتعليقات.', 'No. Just play. Your local progress and best scores stay in your browser. A permanent account (13+) keeps progress on every device and shows you on the boards, challenges and comments.')],
    [t('كيف أشارك نتيجتي مع صديق؟', 'How do I share my score with a friend?'),
     t('بعد نهاية الجولة اضغط «شارك نتيجتك»، أو أنشئ تحديًا من صفحة التحديات. يفتح صديقك الرابط ويلعب نفس اللعبة، ومن يسجّل نتيجة أعلى يفوز.', 'Press “Share score” after a round ends, or create a challenge from the Challenges page. Your friend opens the link and plays the same game; the higher score wins.')],
    [t('ما الفرق بين رابط التحدي والتحديات المفتوحة؟', 'What is the difference between a challenge link and open challenges?'),
     t('رابط التحدي ترسله لمن تريد. التحديات المفتوحة تنشرها للاعبين المؤكدين لتجِد خصمًا بلا رابط — يظهر التحدي في صفحة المجتمع وصفحة التحديات.', 'A challenge link goes to whoever you send it to. Open challenges are listed to confirmed players so a rival can find you without a link — they appear on the community and challenges pages.')],
    [t('من يمكنه كتابة تعليق أو تقييم لعبة؟', 'Who can write a comment or rate a game?'),
     t('قراءة التعليقات للجميع. الكتابة والإعجاب لأصحاب الحسابات الدائمة فقط، والحسابات الجديدة قد تنتظر مراجعة قصيرة قبل الظهور. التقييم بالنجوم يتم مع التعليق.', 'Everyone can read comments. Writing and liking need a permanent account, and new accounts may wait for a short review. The star rating is part of the comment.')],
    [t('وجدت تعليقًا مخالفًا. ماذا أفعل؟', 'I found a bad comment. What should I do?'),
     t('اضغط «إبلاغ» تحت التعليق. يصل البلاغ إلى المشرف ويُراجع.', 'Press “Report” under the comment. It goes to the moderator for review.')],
    [t('أين نتائجي في كل لعبة؟', 'Where are my scores in each game?'),
     t('افتح صفحة اللعبة واضغط تبويب «النتائج» لترى أفضل نتيجة لكل لاعب من حسابات الأركيد. نتيجتك تُسجَّل تلقائيًا بعد كل جولة.', 'Open the game page and press the “Scores” tab to see the best score per player from Arena accounts. Your score posts by itself after each round.')],
    [t('كيف أحذف حسابي؟', 'How do I delete my account?'),
     t('من صفحة «حسابي» اختر «حذف الحساب». يُحذف الحساب والملف والنتائج والتعليقات نهائيًا.', 'From “My account” choose “Delete account”. The account, profile, scores and comments are removed for good.')]
  ];

  var html = (S && S.topBar ? S.topBar('') : '') +
    '<section class="ar-hero"><p class="ar-eyebrow"><i></i>' + esc(T.eyebrow) + '</p>' +
    '<h1 class="ar-h1">' + esc(T.h1a) + ' <span>' + esc(T.h1b) + '</span></h1>' +
    '<p class="ar-lead">' + esc(T.lead) + '</p>' +
    '<div class="ar-tags"><span>' + esc(T.tagFree) + '</span><span>' + esc(T.tagAccount) + '</span><span>' + esc(T.tagHelp) + '</span></div></section>' +
    '<section class="ar-panel"><div class="ar-panel-head"><span class="ar-stepno">?</span><div><h2 class="ar-h2" style="margin:0">' + esc(T.faqTitle) + '</h2></div></div>' +
    FAQ.map(function (x) {
      return '<details class="ar-faq"><summary>' + esc(x[0]) + '</summary><div class="ar-faq-a"><p>' + esc(x[1]) + '</p></div></details>';
    }).join('') + '</section>' +
    '<section class="ar-panel"><div class="ar-panel-head"><span class="ar-stepno">✉</span><div><h2 class="ar-h2" style="margin:0">' + esc(T.contactTitle) + '</h2>' +
    '<p class="ar-muted" style="margin:4px 0 0">' + esc(T.contactText) + '</p></div></div>' +
    '<div class="ar-form-row">' +
      '<a class="ar-btn pri" href="' + home('/play/community/') + '#ask">' + esc(T.askBtn) + '</a>' +
      '<a class="ar-btn" href="' + home('/play/community/') + '">' + esc(T.communityBtn) + '</a>' +
      '<a class="ar-btn" href="' + home('/contact/') + '">' + esc(T.contactBtn) + '</a>' +
      '<a class="ar-btn" href="mailto:mdnexa9@gmail.com">' + esc(T.emailBtn) + '</a>' +
    '</div></section>' +
    (S && S.foot ? S.foot() : '');

  root.innerHTML = html;
  if (S && S.paintTopAuth) S.paintTopAuth();
})();
