/* Trivault — five questions, the same five for everyone, every day.
 *
 * A daily trivia run: five questions, twenty seconds each, four answers and a
 * score that rewards speed. Finishing the daily keeps a streak alive, and the
 * result is a row of squares you can copy and send to a friend. Practice mode
 * draws five questions at random and never touches the streak.
 *
 * Everything is drawn per frame and every sound is synthesised with WebAudio:
 * no images, no audio files, no third-party code.
 *
 * Computer: 1-4 answer, Enter starts, R restarts.
 * Phone: tap an answer.
 */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), g = cv.getContext('2d');
  var W = 720, H = 1280;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score'),
      levelEl = document.getElementById('time'),
      bestEl = document.getElementById('best'),
      ov = document.getElementById('ov'),
      ovTitle = document.getElementById('ovTitle'),
      ovScore = document.getElementById('ovScore'),
      ovNote = document.getElementById('ovNote');

  var BEST = 'mdn:best:trivault', SAVE = 'mdn:trivault:save';
  var FONT = '"Sora","Segoe UI",system-ui,sans-serif';

  var GOLD = '#f0c26a', GOLD2 = '#b98a35', INK = '#0a0b18', PAPER = '#f4ead6';

  /* ------------------------------------------------------------------ bank */
  /* Forty years of pub-quiz questions, all of them facts that do not change. */
  var BANK = [
    ['World & places', 'Which planet is closest to the Sun?', ['Venus', 'Mercury', 'Mars', 'Earth'], 1],
    ['World & places', 'Which is the largest ocean on Earth?', ['Atlantic', 'Indian', 'Pacific', 'Arctic'], 2],
    ['World & places', 'What is the capital of Japan?', ['Osaka', 'Kyoto', 'Tokyo', 'Sapporo'], 2],
    ['World & places', 'The Eiffel Tower stands in which country?', ['Italy', 'Belgium', 'France', 'Spain'], 2],
    ['World & places', 'Which continent is Egypt part of?', ['Asia', 'Africa', 'Europe', 'Oceania'], 1],
    ['World & places', 'What is the capital of Canada?', ['Toronto', 'Vancouver', 'Montreal', 'Ottawa'], 3],
    ['World & places', 'Which country is home to the kangaroo?', ['New Zealand', 'South Africa', 'Australia', 'Argentina'], 2],
    ['World & places', 'What is the capital of Australia?', ['Sydney', 'Melbourne', 'Canberra', 'Perth'], 2],
    ['World & places', 'Which is the largest country by land area?', ['Canada', 'China', 'Russia', 'United States'], 2],
    ['World & places', 'What is the capital of Brazil?', ['Rio de Janeiro', 'Brasília', 'São Paulo', 'Salvador'], 1],
    ['World & places', 'Which sea lies between Europe and Africa?', ['Red Sea', 'Mediterranean', 'Black Sea', 'Baltic'], 1],
    ['World & places', 'Which is the largest island in the world?', ['Borneo', 'Madagascar', 'Greenland', 'New Guinea'], 2],
    ['World & places', 'What is the capital of Italy?', ['Milan', 'Naples', 'Rome', 'Turin'], 2],
    ['World & places', 'Marrakesh is a city in which country?', ['Algeria', 'Tunisia', 'Morocco', 'Libya'], 2],
    ['World & places', 'Which is the deepest ocean trench?', ['Tonga', 'Java', 'Mariana', 'Puerto Rico'], 2],
    ['World & places', 'Which continent has the most countries?', ['Asia', 'Africa', 'Europe', 'South America'], 1],
    ['World & places', 'What is the capital of Turkey?', ['Istanbul', 'Ankara', 'Izmir', 'Bursa'], 1],
    ['World & places', 'What is the capital of Germany?', ['Munich', 'Hamburg', 'Berlin', 'Cologne'], 2],
    ['World & places', 'The Great Wall was built in which country?', ['Japan', 'India', 'China', 'Mongolia'], 2],
    ['World & places', 'Which country gifted the Statue of Liberty to the United States?', ['Britain', 'France', 'Spain', 'Netherlands'], 1],
    ['World & places', 'Which is the tallest mountain above sea level?', ['K2', 'Everest', 'Kilimanjaro', 'Denali'], 1],
    ['World & places', 'Which lake is famous for being too salty to sink in?', ['Lake Baikal', 'Dead Sea', 'Caspian Sea', 'Lake Victoria'], 1],
    ['World & places', 'How many time zones does Russia span?', ['7', '9', '11', '13'], 2],
    ['World & places', 'Which country has the city of Marrakesh?', ['Egypt', 'Morocco', 'Jordan', 'Oman'], 1],

    ['Science', 'What is the chemical symbol for gold?', ['Ag', 'Au', 'Gd', 'Go'], 1],
    ['Science', 'Which gas do plants take in to grow?', ['Oxygen', 'Nitrogen', 'Carbon dioxide', 'Hydrogen'], 2],
    ['Science', 'What is H2O more commonly called?', ['Salt', 'Water', 'Ozone', 'Ammonia'], 1],
    ['Science', 'Which planet is known as the Red Planet?', ['Venus', 'Jupiter', 'Mars', 'Mercury'], 2],
    ['Science', 'What is the hardest natural substance?', ['Quartz', 'Steel', 'Diamond', 'Granite'], 2],
    ['Science', 'Which vitamin does sunlight help your body make?', ['Vitamin A', 'Vitamin B12', 'Vitamin C', 'Vitamin D'], 3],
    ['Science', 'Which is the largest planet in the solar system?', ['Saturn', 'Jupiter', 'Neptune', 'Earth'], 1],
    ['Science', 'Which metal is liquid at room temperature?', ['Lead', 'Mercury', 'Tin', 'Zinc'], 1],
    ['Science', 'Which gas makes up most of Earth\u2019s atmosphere?', ['Oxygen', 'Carbon dioxide', 'Nitrogen', 'Argon'], 2],
    ['Science', 'Which blood type is the universal donor?', ['AB positive', 'A negative', 'O negative', 'B positive'], 2],
    ['Science', 'What is the square root of 144?', ['10', '11', '12', '14'], 2],
    ['Science', 'Which is the smallest planet?', ['Mars', 'Mercury', 'Venus', 'Pluto'], 1],
    ['Science', 'Which planet is famous for its bright rings?', ['Jupiter', 'Uranus', 'Saturn', 'Neptune'], 2],
    ['Science', 'Which is the largest internal organ in the human body?', ['Heart', 'Liver', 'Lung', 'Kidney'], 1],
    ['Science', 'How many hearts does an octopus have?', ['1', '2', '3', '4'], 2],
    ['Science', 'What is the hardest working muscle in the body, by beats per day?', ['The bicep', 'The heart', 'The jaw', 'The calf'], 1],
    ['Science', 'Which element has the symbol O?', ['Osmium', 'Oxygen', 'Gold', 'Oganesson'], 1],
    ['Science', 'What is the largest species of shark?', ['Great white', 'Tiger shark', 'Whale shark', 'Hammerhead'], 2],
    ['Science', 'Which planet is closest in size to Earth?', ['Mars', 'Venus', 'Neptune', 'Mercury'], 1],
    ['Science', 'What is the study of stars and planets called?', ['Geology', 'Astronomy', 'Biology', 'Ecology'], 1],
    ['Science', 'Which part of the body pumps blood?', ['The liver', 'The lungs', 'The heart', 'The spine'], 2],
    ['Science', 'What does DNA stand for?', ['Deoxyribonucleic acid', 'Dinucleic acid', 'Double nuclear acid', 'Deoxy nitric acid'], 0],
    ['Science', 'Which gas gives fizzy drinks their bubbles?', ['Oxygen', 'Carbon dioxide', 'Nitrogen', 'Helium'], 1],
    ['Science', 'Which is the fastest land animal?', ['Lion', 'Cheetah', 'Horse', 'Greyhound'], 1],
    ['Science', 'What is the largest mammal on Earth?', ['Elephant', 'Blue whale', 'Giraffe', 'Orca'], 1],
    ['Science', 'What is the chemical symbol for sodium?', ['So', 'Sd', 'Na', 'N'], 2],
    ['Science', 'How many legs does a spider have?', ['6', '8', '10', '12'], 1],
    ['Science', 'What is the boiling point of water at sea level?', ['90 \u00b0C', '100 \u00b0C', '110 \u00b0C', '120 \u00b0C'], 1],
    ['Science', 'What is the fastest bird in a dive?', ['Eagle', 'Peregrine falcon', 'Swift', 'Albatross'], 1],
    ['Science', 'Which planet is the hottest?', ['Mercury', 'Venus', 'Mars', 'Jupiter'], 1],

    ['History', 'In which year did the Second World War end?', ['1939', '1943', '1945', '1950'], 2],
    ['History', 'Who was the first person to walk on the Moon?', ['Yuri Gagarin', 'Buzz Aldrin', 'Neil Armstrong', 'Michael Collins'], 2],
    ['History', 'Which ancient civilisation built the pyramids at Giza?', ['Romans', 'Greeks', 'Egyptians', 'Persians'], 2],
    ['History', 'The Titanic sank in which year?', ['1905', '1912', '1920', '1931'], 1],
    ['History', 'Who painted the ceiling of the Sistine Chapel?', ['Raphael', 'Michelangelo', 'Leonardo da Vinci', 'Titian'], 1],
    ['History', 'Which wall divided a German city until 1989?', ['The Iron Wall', 'The Berlin Wall', 'The East Wall', 'The Rhine Wall'], 1],
    ['History', 'The Roman Empire was ruled from which city?', ['Athens', 'Rome', 'Cairo', 'Alexandria'], 1],
    ['History', 'Who wrote the Declaration of Independence\u2019s first draft?', ['George Washington', 'Thomas Jefferson', 'Benjamin Franklin', 'John Adams'], 1],
    ['History', 'Which ship carried the Pilgrims to America in 1620?', ['Mayflower', 'Santa Maria', 'Endeavour', 'Beagle'], 0],
    ['History', 'The French Revolution began in which year?', ['1776', '1789', '1804', '1815'], 1],
    ['History', 'Who was the first president of the United States?', ['Abraham Lincoln', 'Thomas Jefferson', 'George Washington', 'John Adams'], 2],
    ['History', 'Which empire built Machu Picchu?', ['Aztec', 'Maya', 'Inca', 'Olmec'], 2],
    ['History', 'The Great Fire of London happened in which year?', ['1606', '1666', '1706', '1766'], 1],
    ['History', 'Who invented the telephone?', ['Thomas Edison', 'Nikola Tesla', 'Alexander Graham Bell', 'Guglielmo Marconi'], 2],
    ['History', 'Which country was ruled by the pharaohs?', ['Greece', 'Egypt', 'Turkey', 'Iraq'], 1],
    ['History', 'The first modern Olympic Games were held in which city?', ['Paris', 'Athens', 'London', 'Rome'], 1],
    ['History', 'Who painted the Mona Lisa?', ['Vincent van Gogh', 'Pablo Picasso', 'Leonardo da Vinci', 'Claude Monet'], 2],
    ['History', 'Which war was fought between the North and South of the United States?', ['Revolutionary War', 'Civil War', 'World War I', 'War of 1812'], 1],

    ['Film & music', 'Who wrote the play Romeo and Juliet?', ['Charles Dickens', 'William Shakespeare', 'Jane Austen', 'Oscar Wilde'], 1],
    ['Film & music', 'Who composed the Ninth Symphony?', ['Mozart', 'Bach', 'Beethoven', 'Chopin'], 2],
    ['Film & music', 'Which instrument has 88 keys?', ['Organ', 'Piano', 'Accordion', 'Harpsichord'], 1],
    ['Film & music', 'How many strings does a standard guitar have?', ['4', '5', '6', '7'], 2],
    ['Film & music', 'Which instrument is Yo-Yo Ma famous for playing?', ['Violin', 'Cello', 'Viola', 'Double bass'], 1],
    ['Film & music', 'Who wrote the novel 1984?', ['Aldous Huxley', 'George Orwell', 'Ray Bradbury', 'H. G. Wells'], 1],
    ['Film & music', 'Which film studio created Mickey Mouse?', ['Warner Bros.', 'Disney', 'Paramount', 'Universal'], 1],
    ['Film & music', 'Who directed Jaws?', ['George Lucas', 'Steven Spielberg', 'Martin Scorsese', 'Ridley Scott'], 1],
    ['Film & music', 'Which band recorded Abbey Road?', ['The Rolling Stones', 'The Beatles', 'The Who', 'Pink Floyd'], 1],
    ['Film & music', 'Who wrote The Little Prince?', ['Jules Verne', 'Antoine de Saint-Exup\u00e9ry', 'Victor Hugo', 'Albert Camus'], 1],
    ['Film & music', 'Which colour is the door to the Wizard of Oz\u2019s Emerald City?', ['Red', 'Green', 'Blue', 'Gold'], 1],
    ['Film & music', 'How many Oscars categories are there for acting?', ['2', '3', '4', '5'], 2],
    ['Film & music', 'Who played Jack in Titanic?', ['Brad Pitt', 'Leonardo DiCaprio', 'Tom Cruise', 'Johnny Depp'], 1],
    ['Film & music', 'Which composer was deaf later in life?', ['Mozart', 'Beethoven', 'Liszt', 'Vivaldi'], 1],
    ['Film & music', 'What does a conductor use to lead an orchestra?', ['A pen', 'A baton', 'A cane', 'A wand'], 1],
    ['Film & music', 'Which animated film features the song Let It Go?', ['Moana', 'Frozen', 'Tangled', 'Encanto'], 1],
    ['Film & music', 'Who wrote the Harry Potter books?', ['J. R. R. Tolkien', 'J. K. Rowling', 'Philip Pullman', 'Roald Dahl'], 1],

    ['Sport', 'How many minutes are in a full football match?', ['60', '80', '90', '100'], 2],
    ['Sport', 'How many players from one basketball team are on court?', ['4', '5', '6', '7'], 1],
    ['Sport', 'Which sport uses a shuttlecock?', ['Tennis', 'Badminton', 'Squash', 'Table tennis'], 1],
    ['Sport', 'How many squares are on a chessboard?', ['36', '49', '64', '81'], 2],
    ['Sport', 'How many players from one volleyball team are on court?', ['5', '6', '7', '8'], 1],
    ['Sport', 'In which sport would you perform a slam dunk?', ['Tennis', 'Basketball', 'Volleyball', 'Handball'], 1],
    ['Sport', 'How often are the summer Olympic Games normally held?', ['Every 2 years', 'Every 3 years', 'Every 4 years', 'Every 5 years'], 2],
    ['Sport', 'Which country won the first football World Cup in 1930?', ['Brazil', 'Italy', 'Uruguay', 'Argentina'], 2],
    ['Sport', 'What is the maximum break in a standard snooker frame?', ['147', '155', '160', '180'], 0],
    ['Sport', 'How many players are in a rugby union team on the field?', ['11', '13', '15', '18'], 2],
    ['Sport', 'In tennis, what is a score of zero called?', ['Nil', 'Love', 'Duck', 'Blank'], 1],
    ['Sport', 'Which sport is played at Wimbledon?', ['Golf', 'Tennis', 'Cricket', 'Rowing'], 1],
    ['Sport', 'How long is an Olympic swimming pool?', ['25 m', '40 m', '50 m', '100 m'], 2],
    ['Sport', 'Which piece moves in an L shape in chess?', ['Bishop', 'Rook', 'Knight', 'Queen'], 2],
    ['Sport', 'How many holes are on a standard golf course?', ['9', '12', '18', '24'], 2],

    ['Food', 'What is the main ingredient in guacamole?', ['Tomato', 'Avocado', 'Cucumber', 'Pea'], 1],
    ['Food', 'Sushi is traditionally from which country?', ['China', 'Korea', 'Japan', 'Thailand'], 2],
    ['Food', 'Which spice is the most expensive by weight?', ['Vanilla', 'Saffron', 'Cardamom', 'Cinnamon'], 1],
    ['Food', 'What kind of fruit is a Granny Smith?', ['Pear', 'Apple', 'Plum', 'Peach'], 1],
    ['Food', 'Which drink is made from fermented grapes?', ['Beer', 'Wine', 'Cider', 'Mead'], 1],
    ['Food', 'What is the main flour used in Italian pasta?', ['Rice flour', 'Semolina', 'Corn flour', 'Rye flour'], 1],
    ['Food', 'Which nut is used to make marzipan?', ['Walnut', 'Almond', 'Hazelnut', 'Cashew'], 1],
    ['Food', 'Which country is paella from?', ['Portugal', 'Spain', 'Greece', 'Mexico'], 1],
    ['Food', 'What gives hot chilli its heat?', ['Capsaicin', 'Caffeine', 'Curcumin', 'Tannin'], 0],
    ['Food', 'Which vegetable is used to make sauerkraut?', ['Cabbage', 'Onion', 'Leek', 'Turnip'], 0],
    ['Food', 'What is the main ingredient of hummus?', ['Lentil', 'Chickpea', 'Bean', 'Pea'], 1],
    ['Food', 'Which fruit has the most vitamin C per 100 g?', ['Orange', 'Guava', 'Apple', 'Banana'], 1],

    ['Tech', 'What does CPU stand for?', ['Central Process Unit', 'Central Processing Unit', 'Computer Personal Unit', 'Control Program Utility'], 1],
    ['Tech', 'What does HTTP stand for?', ['HyperText Transfer Protocol', 'High Transfer Text Protocol', 'Hyper Terminal Text Process', 'Host Transfer Text Protocol'], 0],
    ['Tech', 'Which company makes the iPhone?', ['Samsung', 'Google', 'Apple', 'Nokia'], 2],
    ['Tech', 'What does WWW stand for?', ['World Wide Web', 'Wide World Web', 'Web Wide World', 'World Web Wide'], 0],
    ['Tech', 'What does GPS stand for?', ['Global Position System', 'Global Positioning System', 'General Position Service', 'Geo Point System'], 1],
    ['Tech', 'Which binary digit means on?', ['0', '1', '2', '9'], 1],
    ['Tech', 'What does AI stand for?', ['Automatic Input', 'Artificial Intelligence', 'Applied Interface', 'Advanced Internet'], 1],
    ['Tech', 'How many bytes are in a kilobyte in the usual decimal sense?', ['100', '512', '1000', '1024'], 2],
    ['Tech', 'Who is credited with writing the first computer program?', ['Alan Turing', 'Ada Lovelace', 'Charles Babbage', 'Grace Hopper'], 1],
    ['Tech', 'Which language is used to style web pages?', ['HTML', 'CSS', 'SQL', 'C++'], 1],
    ['Tech', 'What does USB stand for?', ['Universal Serial Bus', 'United System Bus', 'Universal System Board', 'User Serial Bridge'], 0],
    ['Tech', 'What is the name of the first web browser released widely in 1993?', ['Chrome', 'Mosaic', 'Firefox', 'Safari'], 1],
    ['Tech', 'Which company created the Android operating system?', ['Apple', 'Microsoft', 'Google', 'IBM'], 2],
    ['Tech', 'How many bits are in a byte?', ['4', '8', '16', '32'], 1]
  ];

  /* ------------------------------------------------------------------ save */
  var save = { streak: 0, best: 0, days: 0, last: '', lastScore: 0, history: {} };
  try { var raw = localStorage.getItem(SAVE); if (raw) save = Object.assign(save, JSON.parse(raw)); } catch (e) {}
  try { save.best = parseInt(localStorage.getItem(BEST) || '0', 10) || save.best || 0; } catch (e) {}

  function persist() {
    try { localStorage.setItem(SAVE, JSON.stringify(save)); } catch (e) {}
    try { localStorage.setItem(BEST, String(save.best)); } catch (e) {}
  }

  function dayKey(d) {
    d = d || new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }
  function yesterdayKey() {
    var d = new Date(); d.setDate(d.getDate() - 1); return dayKey(d);
  }
  function today() { return dayKey(); }

  function seedFrom(str) {
    var h = 2166136261;
    for (var i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  function rngFor(seed) {
    var s = seed >>> 0;
    return function () {
      s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0;
      return s / 4294967296;
    };
  }

  /* The daily set is the same in every timezone: seed it with the UTC date, so
     two friends in different countries still compare the same five answers. */
  function utcKey() {
    var d = new Date();
    return d.getUTCFullYear() + '-' + String(d.getUTCMonth() + 1).padStart(2, '0') + '-' + String(d.getUTCDate()).padStart(2, '0');
  }

  function pickDaily() {
    var rnd = rngFor(seedFrom('trivault:' + utcKey()));
    var idx = [], used = {};
    while (idx.length < 5) {
      var n = Math.floor(rnd() * BANK.length);
      if (!used[n]) { used[n] = 1; idx.push(n); }
    }
    return idx;
  }

  /* ---------------------------------------------------------------- state */
  var screen = 'menu';       // menu | play | done
  var mode = 'daily';
  var run = null;
  var buttons = [];
  var t = 0, bgT = 0;
  var revealTimer = 0, correctFlash = 0;

  function start(which) {
    mode = which;
    var idx = which === 'daily' ? pickDaily() : randomFive();
    run = {
      picks: idx, i: 0, score: 0, correct: 0, marks: [],
      tLeft: 20, answered: -1, locked: false, started: today(), shakeT: 0
    };
    screen = 'play';
    ov.classList.add('hide');
    updateHud();
    K.tone(420, 0.1, { type: 'triangle', to: 720, vol: 0.3 });
  }

  function randomFive() {
    var pool = BANK.map(function (_, i) { return i; });
    var out = [];
    for (var i = 0; i < 5; i++) out.push(pool.splice(Math.floor(Math.random() * pool.length), 1)[0]);
    return out;
  }

  function updateHud() {
    scoreEl.textContent = run ? String(run.score) : '0';
    levelEl.textContent = run ? (Math.min(run.i + 1, 5) + '/5') : '—';
    bestEl.textContent = save.best ? String(save.best) : '0';
  }

  function current() { return BANK[run.picks[run.i]]; }

  function answer(k) {
    if (!run || run.locked || screen !== 'play') return;
    var q = current();
    run.locked = true;
    run.answered = k;
    var right = k === q[3];
    var gained = 0;
    if (right) {
      var speed = Math.round(run.tLeft * 10);
      gained = Math.round((100 + speed) * (1 + run.correct * 0.15));
      run.score += gained;
      run.correct++;
      correctFlash = 0.5;
      K.fx('perfect');
      K.burst(360, 820, 26, { color: GOLD, speed: 7, life: 0.7 });
    } else {
      run.shakeT = 0.35;
      K.fx('hit');
    }
    run.marks.push(right ? 'ok' : 'no');
    if (gained) K.pop(360, 780, '+' + gained, GOLD, 34);
    run.lastGain = gained;
    revealTimer = 1.35;
    updateHud();
  }

  function next() {
    run.locked = false;
    run.answered = -1;
    run.i++;
    run.tLeft = 20;
    if (run.i >= 5) finish();
    else updateHud();
  }

  function finish() {
    screen = 'done';
    var perfect = run.correct === 5;
    if (mode === 'daily') {
      if (save.last !== today()) {
        save.streak = save.last === yesterdayKey() ? (save.streak || 0) + 1 : 1;
        save.days = (save.days || 0) + 1;
        save.last = today();
        save.lastScore = run.score;
        save.history[today()] = run.marks.join('');
      }
    }
    if (run.score > save.best) save.best = run.score;
    persist();
    updateHud();

    ovTitle.textContent = perfect ? 'Flawless vault' : run.correct >= 3 ? 'The vault opens' : 'The vault stays shut';
    ovScore.textContent = String(run.score);
    ovNote.textContent = run.correct + ' of 5 correct' + (mode === 'daily' ? ' \u00b7 daily run' : ' \u00b7 practice');
    showShare();
    ov.classList.remove('hide');
    K.tone(perfect ? 880 : 520, 0.2, { type: 'triangle', vol: 0.3 });
    K.tone(perfect ? 1320 : 660, 0.3, { type: 'triangle', vol: 0.2 });
  }

  var shareEl = null;
  function showShare() {
    if (!shareEl) {
      shareEl = document.createElement('div');
      shareEl.id = 'tvShare';
      shareEl.style.cssText = 'margin:4px 0 2px;font:600 13px/1.5 ui-monospace,Menlo,monospace;color:#cfc7b4;white-space:pre;letter-spacing:2px';
      var host = ov.querySelector('.postwrap');
      if (host) ov.insertBefore(shareEl, host); else ov.appendChild(shareEl);
    }
    var row = run.marks.map(function (m) { return m === 'ok' ? '\ud83d\udfe9' : '\ud83d\udfe5'; }).join('');
    shareEl.textContent = row + '  ' + run.correct + '/5';
    if (!shareEl.nextSibling || shareEl.dataset.wired !== '1') {
      shareEl.dataset.wired = '1';
      shareEl.style.cursor = 'pointer';
      shareEl.title = 'Tap to copy the result';
      shareEl.addEventListener('click', copyResult);
    }
  }

  function copyResult() {
    var row = run.marks.map(function (m) { return m === 'ok' ? '\ud83d\udfe9' : '\ud83d\udfe5'; }).join('');
    var txt = 'TRIVAULT ' + utcKey() + '\n' + row + ' ' + run.correct + '/5 \u00b7 ' + run.score +
      '\nStreak ' + save.streak + '\nhttps://mdnexa.online/play/trivault/';
    var done = function () { K.pop(360, 1180, 'copied', '#8ef0c0', 22); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(done, fallback);
    else fallback();
    function fallback() {
      try {
        var ta = document.createElement('textarea');
        ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.select(); document.execCommand('copy'); document.body.removeChild(ta); done();
      } catch (e) {}
    }
  }

  /* ----------------------------------------------------------------- input */
  function pos(ev) {
    var r = cv.getBoundingClientRect();
    return { x: (ev.clientX - r.left) * W / r.width, y: (ev.clientY - r.top) * H / r.height };
  }
  function hit(p) {
    for (var i = buttons.length - 1; i >= 0; i--) {
      var b = buttons[i];
      if (p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h) return b;
    }
    return null;
  }

  cv.addEventListener('pointerdown', function (ev) {
    ev.preventDefault();
    var p = pos(ev), b = hit(p);
    if (!b) return;
    if (b.disabled) return;
    K.tone(300, 0.05, { type: 'square', vol: 0.14 });
    b.fn();
  }, { passive: false });

  window.addEventListener('keydown', function (ev) {
    if (screen === 'menu') {
      if (ev.key === 'Enter' || ev.key === '1') start('daily');
      if (ev.key === '2') start('practice');
    } else if (screen === 'play') {
      var n = parseInt(ev.key, 10);
      if (n >= 1 && n <= 4) answer(n - 1);
    } else if (screen === 'done') {
      if (ev.key === 'Enter' || ev.key.toLowerCase() === 'r') start('daily');
    }
  });

  document.getElementById('again').addEventListener('click', function () { start(mode === 'practice' ? 'practice' : 'daily'); });

  /* ---------------------------------------------------------------- drawing */
  function rrect(x, y, w, h, r) {
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
  }

  function wrap(text, maxW, font) {
    g.font = font;
    var words = text.split(' '), lines = [], line = '';
    for (var i = 0; i < words.length; i++) {
      var test = line ? line + ' ' + words[i] : words[i];
      if (g.measureText(test).width > maxW && line) { lines.push(line); line = words[i]; }
      else line = test;
    }
    if (line) lines.push(line);
    return lines;
  }

  function bg() {
    var grd = g.createLinearGradient(0, 0, 0, H);
    grd.addColorStop(0, '#141024');
    grd.addColorStop(0.55, '#0d0b18');
    grd.addColorStop(1, '#08070f');
    g.fillStyle = grd; g.fillRect(0, 0, W, H);

    /* slow gold motes */
    for (var i = 0; i < 34; i++) {
      var a = (i * 2.39 + bgT * (0.05 + (i % 5) * 0.012)) % 1;
      var x = ((i * 173) % W) + Math.sin(bgT * 0.3 + i) * 14;
      var y = (1 - a) * H;
      g.globalAlpha = 0.10 + 0.22 * Math.abs(Math.sin(bgT * 0.8 + i));
      g.fillStyle = GOLD;
      g.beginPath(); g.arc(x, y, 1.4 + (i % 3) * 0.7, 0, 6.2832); g.fill();
    }
    g.globalAlpha = 1;

    /* vault door ghost */
    g.save();
    g.translate(W / 2, 470);
    g.globalAlpha = 0.10;
    for (var r = 250; r > 40; r -= 26) {
      g.strokeStyle = GOLD; g.lineWidth = 2;
      g.beginPath(); g.arc(0, 0, r, 0, 6.2832); g.stroke();
    }
    for (var k = 0; k < 12; k++) {
      g.save(); g.rotate(k / 12 * 6.2832);
      g.fillStyle = GOLD; g.fillRect(-3, -258, 6, 26);
      g.restore();
    }
    g.globalAlpha = 0.16;
    g.strokeStyle = GOLD; g.lineWidth = 8;
    g.beginPath(); g.arc(0, 0, 120, -0.4 + Math.sin(bgT * 0.25) * 0.5, 2.2 + Math.sin(bgT * 0.25) * 0.5); g.stroke();
    g.restore();
  }

  function button(x, y, w, h, label, fn, opt) {
    opt = opt || {};
    var b = { x: x, y: y, w: w, h: h, fn: fn, disabled: !!opt.disabled };
    buttons.push(b);
    g.save();
    if (opt.primary) {
      var grd = g.createLinearGradient(x, y, x + w, y + h);
      grd.addColorStop(0, '#f6d48a'); grd.addColorStop(1, '#d9a34a');
      g.fillStyle = grd;
      g.shadowColor = 'rgba(240,194,106,.35)'; g.shadowBlur = 26;
      rrect(x, y, w, h, 18); g.fill();
      g.shadowBlur = 0;
      g.fillStyle = '#241a08';
    } else {
      g.fillStyle = 'rgba(255,255,255,.045)';
      g.strokeStyle = 'rgba(240,210,150,.28)'; g.lineWidth = 2;
      rrect(x, y, w, h, 18); g.fill(); g.stroke();
      g.fillStyle = PAPER;
    }
    g.font = '800 ' + (opt.size || 30) + 'px ' + FONT;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.globalAlpha = b.disabled ? 0.4 : 1;
    g.fillText(label, x + w / 2, y + h / 2 + 1);
    g.restore();
    return b;
  }

  function drawMenu() {
    buttons = [];
    g.textAlign = 'center';
    g.fillStyle = GOLD;
    g.font = '800 20px ' + FONT;
    g.letterSpacing = '6px';
    g.fillText('MD NEXA ARCADE', W / 2, 96);

    /* title plate */
    g.save();
    g.translate(W / 2, 300);
    g.rotate(-0.02);
    g.fillStyle = 'rgba(244,234,214,.96)';
    rrect(-286, -96, 572, 176, 16); g.fill();
    g.strokeStyle = GOLD2; g.lineWidth = 3; rrect(-286, -96, 572, 176, 16); g.stroke();
    g.fillStyle = '#1a1408';
    g.font = '900 84px ' + FONT;
    g.fillText('TRIVAULT', 0, 14);
    g.fillStyle = '#7a5b1e';
    g.font = '700 21px ' + FONT;
    g.fillText('FIVE QUESTIONS  \u00b7  ONE SCORE  \u00b7  EVERY DAY', 0, 58);
    g.restore();

    g.fillStyle = PAPER;
    g.font = '600 26px ' + FONT;
    g.globalAlpha = 0.85;
    g.fillText('The same five questions for everyone,', W / 2, 500);
    g.fillText('all over the world, until midnight UTC.', W / 2, 538);
    g.globalAlpha = 1;

    if (mode === 'daily' || true) {
      var doneToday = save.last === today();
      button(96, 618, 528, 92, doneToday ? 'Play today again' : 'Daily run', function () { start('daily'); }, { primary: true });
      button(96, 730, 528, 84, 'Practice \u00b7 random five', function () { start('practice'); }, { size: 26 });
    }

    /* stats */
    g.save();
    g.fillStyle = 'rgba(255,255,255,.04)';
    g.strokeStyle = 'rgba(240,210,150,.22)'; g.lineWidth = 2;
    rrect(96, 862, 528, 148, 20); g.fill(); g.stroke();
    var stats = [
      ['Streak', save.streak ? save.streak + '\ud83d\udd25' : '0'],
      ['Best', String(save.best || 0)],
      ['Days', String(save.days || 0)]
    ];
    for (var i = 0; i < 3; i++) {
      var cx = 96 + 88 + i * 176;
      g.textAlign = 'center';
      g.fillStyle = GOLD; g.font = '900 40px ' + FONT;
      g.fillText(stats[i][1], cx, 928);
      g.fillStyle = '#9a937f'; g.font = '700 17px ' + FONT;
      g.fillText(stats[i][0].toUpperCase(), cx, 964);
    }
    g.restore();

    g.textAlign = 'center';
    g.fillStyle = '#6f6a5c';
    g.font = '600 19px ' + FONT;
    g.fillText('Five categories \u00b7 four answers \u00b7 twenty seconds each', W / 2, 1080);
    g.fillStyle = '#5a564a';
    g.font = '600 18px ' + FONT;
    g.fillText('No account, no install. The streak lives on this device.', W / 2, 1112);
    g.textAlign = 'left';
  }

  function drawPlay() {
    buttons = [];
    var q = current();
    var cat = q[0];

    /* category chip */
    g.textAlign = 'center';
    g.fillStyle = 'rgba(240,194,106,.12)';
    g.strokeStyle = 'rgba(240,194,106,.4)'; g.lineWidth = 1.5;
    var cw = 300;
    rrect(W / 2 - cw / 2, 150, cw, 44, 22); g.fill(); g.stroke();
    g.fillStyle = GOLD; g.font = '800 20px ' + FONT;
    g.fillText(cat.toUpperCase(), W / 2, 179);

    /* question number dots */
    for (var i = 0; i < 5; i++) {
      var cx = W / 2 - 64 + i * 32;
      g.beginPath(); g.arc(cx, 228, 7, 0, 6.2832);
      if (i < run.i) {
        g.fillStyle = run.marks[i] === 'ok' ? '#63d68c' : '#e2506a';
      } else if (i === run.i) {
        g.fillStyle = GOLD;
      } else {
        g.fillStyle = 'rgba(255,255,255,.16)';
      }
      g.fill();
    }

    /* question card */
    g.save();
    g.fillStyle = 'rgba(244,234,214,.97)';
    g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 30; g.shadowOffsetY = 12;
    rrect(64, 268, W - 128, 330, 22); g.fill();
    g.restore();
    g.save();
    rrect(64, 268, W - 128, 330, 22); g.clip();
    g.fillStyle = 'rgba(185,138,53,.10)';
    g.fillRect(64, 268, W - 128, 10);
    g.restore();

    var lines = wrap(q[1], W - 190, '800 38px ' + FONT);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#191307';
    g.font = '800 38px ' + FONT;
    var startY = 268 + 330 / 2 - (lines.length - 1) * 26;
    for (var L = 0; L < lines.length; L++) g.fillText(lines[L], W / 2, startY + L * 52);

    /* timer */
    var frac = Math.max(0, run.tLeft / 20);
    g.fillStyle = 'rgba(255,255,255,.08)';
    rrect(64, 618, W - 128, 12, 6); g.fill();
    g.fillStyle = frac > 0.35 ? GOLD : '#e2506a';
    rrect(64, 618, Math.max(10, (W - 128) * frac), 12, 6); g.fill();

    /* answers */
    var labels = ['1', '2', '3', '4'];
    for (var a = 0; a < 4; a++) {
      var y = 668 + a * 118;
      var state = 'idle';
      if (run.answered >= 0) {
        if (a === q[3]) state = 'right';
        else if (a === run.answered) state = 'wrong';
        else state = 'dim';
      }
      var bx = 64, bw = W - 128, bh = 96;
      g.save();
      if (state === 'right') {
        g.fillStyle = 'rgba(99,214,140,.20)';
        g.strokeStyle = '#63d68c'; g.lineWidth = 3;
      } else if (state === 'wrong') {
        g.fillStyle = 'rgba(226,80,106,.20)';
        g.strokeStyle = '#e2506a'; g.lineWidth = 3;
      } else {
        g.fillStyle = 'rgba(255,255,255,.05)';
        g.strokeStyle = 'rgba(255,255,255,.14)'; g.lineWidth = 2;
      }
      rrect(bx, y, bw, bh, 16); g.fill(); g.stroke();

      g.textAlign = 'left'; g.textBaseline = 'middle';
      g.fillStyle = state === 'right' ? '#8ff0b4' : state === 'wrong' ? '#ff98aa' : 'rgba(240,234,220,.45)';
      g.font = '800 22px ' + FONT;
      g.fillText(labels[a], bx + 30, y + bh / 2);

      g.fillStyle = state === 'dim' ? 'rgba(240,234,220,.35)' : PAPER;
      g.font = '700 29px ' + FONT;
      g.fillText(q[2][a], bx + 66, y + bh / 2 + 1);
      g.restore();

      (function (k) {
        buttons.push({ x: bx, y: y, w: bw, h: bh, fn: function () { answer(k); } });
      })(a);
    }

    scoreEl.textContent = String(run.score);
    levelEl.textContent = (run.i + 1) + '/5';
    bestEl.textContent = String(save.best || 0);
    g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    g.fillStyle = '#6f6a5c'; g.font = '600 18px ' + FONT;
    g.fillText(mode === 'daily' ? 'Daily run \u00b7 same five for everyone' : 'Practice \u00b7 does not change the streak', W / 2, 1208);
    g.textAlign = 'left';
  }

  function drawDone() {
    /* The DOM overlay carries the score and the share row; this is the quiet
       screen behind it, so nothing important lives only here. */
    g.textAlign = 'center';
    g.fillStyle = GOLD; g.font = '900 52px ' + FONT;
    g.fillText(run.correct === 5 ? 'PERFECT' : run.correct >= 3 ? 'OPENED' : 'SEALED', W / 2, 420);
    g.fillStyle = PAPER; g.font = '700 26px ' + FONT;
    g.fillText(run.correct + ' of 5', W / 2, 472);
    g.textAlign = 'left';
  }

  /* ------------------------------------------------------------------ loop */
  var last = 0;
  function frame(now) {
    var dt = Math.min(0.05, (now - last) / 1000 || 0.016);
    last = now;
    t += dt; bgT += dt;

    if (screen === 'play' && run) {
      if (!run.locked) {
        run.tLeft -= dt;
        if (run.tLeft <= 0) { run.tLeft = 0; answer(-1); }
      } else if (revealTimer > 0) {
        revealTimer -= dt;
        if (revealTimer <= 0) next();
      }
      if (run.shakeT > 0) run.shakeT -= dt;
    }
    if (correctFlash > 0) correctFlash -= dt;

    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, W, H);
    g.save();
    if (run && run.shakeT > 0) g.translate((Math.random() - 0.5) * 10, (Math.random() - 0.5) * 6);
    bg();
    if (screen === 'menu') drawMenu();
    else if (screen === 'play') drawPlay();
    else drawDone();
    g.restore();

    if (K) { K.update(dt); K.draw(g); }
    requestAnimationFrame(frame);
  }

  K.wireSound();
  updateHud();
  requestAnimationFrame(frame);

  /* A small, honest test surface: the same calls a person makes. */
  window.MDN = {
    start: start,
    answer: answer,
    state: function () {
      return {
        screen: screen, mode: mode, q: run ? run.i : -1,
        score: run ? run.score : 0, correct: run ? run.correct : 0,
        marks: run ? run.marks.slice() : [], streak: save.streak,
        best: save.best, locked: run ? run.locked : false
      };
    },
    question: function () { return run ? current() : null; },
    skip: function () { if (run && !run.locked) answer(-1); }
  };
})();
