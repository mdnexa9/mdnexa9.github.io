#!/usr/bin/env python3
"""Vendor Pelican Ride (MIT) into play/pelican-ride/game/ with an English UI.

This is the whole, auditable record of what we changed in someone else's game.
It downloads one pinned commit of the upstream repository, copies the files the
game needs, swaps the user-facing Chinese strings for English ones, keeps the
MIT licence and a credit file next to the build, and leaves every line of game
code, art and audio otherwise untouched.

Run in GitHub Actions (see .github/workflows/vendor-pelican.yml) or locally
from the repository root:

    python .github/scripts/vendor_pelican.py

The output is a static build: no bundler, no CDN, no external request at run
time. The only dependency is the copy of three.js that upstream already ships.
"""
import hashlib
import io
import json
import pathlib
import shutil
import sys
import tarfile
import urllib.request

COMMIT = '05da7befde7e4afa98ef53cf1f280af8b100ed68'
TARBALL = 'https://codeload.github.com/liyue-aigc/pelican-ride/tar.gz/' + COMMIT
THREE_SHA256 = '3e690ac7d180b0aadf0891bea39eec643e29e2d3e75c99b18689518665f69ba6'
SLUG = 'pelican-ride'

FILES = ['index.html', 'favicon.svg', 'LICENSE']
SRC_FILES = ['audio.js', 'effects.js', 'game.js', 'meta.js', 'player.js', 'utils.js', 'world.js']
VENDOR_FILES = ['three.module.min.js']

HTML = [
    ('<meta name="description" content="3D 沿海无尽骑行小游戏：一只鹈鹕骑着自行车，海浪、金币、成就与排行榜。Three.js + WebGL2。">',
     '<meta name="description" content="Pelican Coast Ride — a 3D endless coastal cycling game. Three.js + WebGL2.">'),
    ('<meta property="og:title" content="鹈鹕海岸骑行 · Pelican Coast Ride">',
     '<meta property="og:title" content="Pelican Coast Ride">'),
    ('<meta property="og:description" content="一只鹈鹕，一辆自行车，一条没有尽头的沿海公路。金币、成就、排行榜。">',
     '<meta property="og:description" content="One pelican, one bicycle, and a coastal road with no end.">'),
    ('<title>鹈鹕海岸骑行 · Pelican Coast Ride</title>', '<title>Pelican Coast Ride</title>'),
    ('<div id="intro-text">出发！</div>', '<div id="intro-text">GO!</div>'),
    ('>分数<', '>SCORE<'),
    ('>金币<', '>COINS<'),
    ('>距离<', '>DISTANCE<'),
    ('倍率 ×1', 'COMBO ×1'),
    ('磁铁 0s', 'MAGNET 0s'),
    ('视角 · 跟随', 'VIEW · Follow'),
    ('>暂停<', '>Pause<'),
    ('<div id="hint"><b>Shift</b> 加速撞碎 · <b>空格</b> 跳跃 · <b>C</b> 切视角 · <b>拖拽</b> 旋转 · <b>滚轮</b> 缩放 · <b>M</b> 静音</div>',
     '<div id="hint"><b>Shift</b> boost &amp; smash · <b>Space</b> jump · <b>C</b> camera · <b>drag</b> look · <b>wheel</b> zoom · <b>M</b> mute</div>'),
    ('<div class="energy-label">加速能量 <span>· 按住 Shift 或右下加速键</span></div>',
     '<div class="energy-label">BOOST ENERGY <span>· hold Shift or the boost button</span></div>'),
    ('>跳跃<', '>Jump<'),
    ('>加速<', '>Boost<'),
    ('横屏体验更佳', 'Turn your phone sideways for the widest view'),
    ('3D 沿海无尽骑行', '3D COASTAL ENDLESS RIDE'),
    ('<h1>鹈鹕海岸骑行</h1>', '<h1>Pelican Coast Ride</h1>'),
    ('<p class="sub">一只鹈鹕，一辆自行车，一条没有尽头的沿海公路。</p>',
     '<p class="sub">One pelican, one bicycle, and a coastal road with no end.</p>'),
    ('<div><b>← → / A D</b><span>左右走位，压弯避障</span></div>',
     '<div><b>← → / A D</b><span>Steer left and right, lean into the gaps</span></div>'),
    ('<div><b>Shift 加速</b><span>直接撞碎障碍，得分翻倍</span></div>',
     '<div><b>Shift boost</b><span>Smash straight through obstacles, double points</span></div>'),
    ('<div><b>空格 跳跃</b><span>腾空展翅越过障碍</span></div>',
     '<div><b>Space jump</b><span>Spread the wings and clear the road</span></div>'),
    ('<div><b>金币 / 血瓶</b><span>自动吸附，血瓶回 1 颗心</span></div>',
     '<div><b>Coins / hearts</b><span>Coins are magnetic, a bottle restores one heart</span></div>'),
    ('<div><b>C / 视角按钮</b><span>循环切换 5 种机位</span></div>',
     '<div><b>C / camera button</b><span>Cycle through 5 camera angles</span></div>'),
    ('<div><b>拖拽 + 滚轮</b><span>自由旋转视角、拉近拉远</span></div>',
     '<div><b>Drag + wheel</b><span>Spin the view freely, zoom in and out</span></div>'),
    ('<p class="tip">加速消耗能量，吃金币回能；磁铁道具扩大吸附范围。撞到障碍掉 1 颗心，3 颗心掉光本局结束。</p>',
     '<p class="tip">Boosting drains energy and collecting coins refills it. A magnet widens the pickup radius. Every obstacle you clip costs one of three hearts.</p>'),
    ('>开始骑行<', '>Start riding<'),
    ('>🏆 排行榜<', '>🏆 Leaderboard<'),
    ('>🏅 成就<', '>🏅 Achievements<'),
    ('最高分 <b id="menu-best">', 'Best <b id="menu-best">'),
    ('>暂停中<', '>PAUSED<'),
    ('<h1>歇一会儿</h1>', '<h1>Take a breath</h1>'),
    ('<p class="sub">海风还在吹，随时继续。</p>', '<p class="sub">The sea breeze is still there. Continue when you are ready.</p>'),
    ('>继续骑行<', '>Resume<'),
    ('>返回首页<', '>Main menu<'),
    ('>本局结束 · 血量耗尽<', '>RUN OVER · OUT OF HEARTS<'),
    ('<h1 id="over-title">骑得不错！</h1>', '<h1 id="over-title">Nice ride!</h1>'),
    ('>历史最高 <b id="r-best">0</b><span id="new-best" class="hidden">新纪录</span>',
     '>Best ever <b id="r-best">0</b><span id="new-best" class="hidden">NEW BEST</span>'),
    ('placeholder="留下你的名字"', 'placeholder="Your name"'),
    ('>登上排行榜<', '>Post to leaderboard<'),
    ('>再骑一次<', '>Ride again<'),
    ('<h1>海岸榜</h1>', '<h1>Coast board</h1>'),
    ('<p class="sub">本机前十名，成绩保存在浏览器里。</p>',
     '<p class="sub">Top runs from everyone playing on MD Nexa. Your own best stays on this device.</p>'),
    ('>返 回<', '>Back<'),
    ('<h1>成就</h1>', '<h1>Achievements</h1>'),
    ('已解锁 0 / 0', 'Unlocked 0 / 0'),
    ('alt="鹈鹕"', 'alt="Pelican"'),
]

GAME = [
    ("{ name: '跟随', fov: 64 }, { name: '第一人称', fov: 78 }, { name: '侧跟拍', fov: 70 },",
     "{ name: 'Follow', fov: 64 }, { name: 'First person', fov: 78 }, { name: 'Side track', fov: 70 },"),
    ("{ name: '俯视', fov: 58 }, { name: '自由', fov: 62 },",
     "{ name: 'Overhead', fov: 58 }, { name: 'Free', fov: 62 },"),
    ("ui.overTitle.textContent = isNew ? '新纪录！' : (lastFinal > best * 0.6 ? '骑得不错！' : '再来一局？');",
     "ui.overTitle.textContent = isNew ? 'New best!' : (lastFinal > best * 0.6 ? 'Nice ride!' : 'One more run?');"),
    ("'<div class=\"r-achv-title\">本局解锁成就</div>'",
     "'<div class=\"r-achv-title\">UNLOCKED THIS RUN</div>'"),
    ("|| '无名骑手'", "|| 'Racer'"),
    ("'倍率 ×'", "'COMBO ×'"),
    ("(combo > 1 ? ' · ' + combo + ' 连' : '')", "(combo > 1 ? ' · ' + combo + ' combo' : '')"),
    ("'视角 · ' + CAM_MODES[camIndex].name", "'VIEW · ' + CAM_MODES[camIndex].name"),
    ("'磁铁 ' + magnetTime.toFixed(1) + 's'", "'MAGNET ' + magnetTime.toFixed(1) + 's'"),
    ("'撞碎 +' + gain", "'SMASH +' + gain"),
    ("'磁铁!'", "'MAGNET!'"),
    ("toLocaleString('zh-CN')", "toLocaleString('en-US')"),
    ("const qualifies = boardQualifies(lastFinal);", "const qualifies = lastFinal > 0;"),
    ("""  ui.rRank.textContent = rank > 0 ? '已登上海岸榜 · 当前第 ' + rank + ' 名' : '距离上榜还差一点';
  audio.ui();""",
     """  ui.rRank.textContent = rank > 0 ? 'Saved on this device · #' + rank : 'Saved on this device';
  audio.ui();
  try {
    const arcade = window.parent && window.parent !== window ? window.parent.MDN : null;
    if (arcade && typeof arcade.postScore === 'function') {
      ui.rRank.textContent = 'Posting to the MD Nexa board…';
      arcade.postScore('pelican-ride', lastFinal, name).then(function (r) {
        ui.rRank.textContent = r && r.shared
          ? 'On the MD Nexa board · rank #' + r.rank
          : 'Saved on this device · #' + rank;
      }).catch(function () {
        ui.rRank.textContent = 'Saved on this device · #' + rank;
      });
    }
  } catch (e) { /* opened on its own: the device board is all we have */ }"""),
]

META = [
    ("'初次上路'", "'First pedal'"), ("'完成第一局骑行'", "'Finish your first ride'"),
    ("'攒钱第一步'", "'First savings'"), ("'单局吃到 50 枚金币'", "'Collect 50 coins in one run'"),
    ("'金币收藏家'", "'Coin collector'"), ("'累计吃到 500 枚金币'", "'Collect 500 coins in total'"),
    ("'金币大亨'", "'Coin tycoon'"), ("'累计吃到 2000 枚金币'", "'Collect 2,000 coins in total'"),
    ("'拆除小队'", "'Demolition crew'"), ("'单局撞碎 10 个障碍'", "'Smash 10 obstacles in one run'"),
    ("'破坏狂'", "'Wrecking ball'"), ("'累计撞碎 100 个障碍'", "'Smash 100 obstacles in total'"),
    ("'磁力爱好者'", "'Magnet fan'"), ("'累计吸收 10 个磁铁道具'", "'Absorb 10 magnets in total'"),
    ("'磁力大师'", "'Magnet master'"), ("'累计吸收 50 个磁铁道具'", "'Absorb 50 magnets in total'"),
    ("'心跳急救'", "'First aid'"), ("'累计拾取 20 个血瓶'", "'Pick up 20 health bottles in total'"),
    ("'跳跃健将'", "'Jumping jack'"), ("'累计跳跃 100 次'", "'Jump 100 times in total'"),
    ("'兔子心跳'", "'Rabbit heart'"), ("'单局跳跃 20 次'", "'Jump 20 times in one run'"),
    ("'千米骑士'", "'Kilometre rider'"), ("'单局骑行 1000 米'", "'Ride 1,000 m in one run'"),
    ("'千里之行'", "'Long way round'"), ("'累计骑行 10 公里'", "'Ride 10 km in total'"),
    ("'突破四位数'", "'Four figures'"), ("'单局得分超过 1000'", "'Score over 1,000 in one run'"),
    ("'海岸传奇'", "'Coast legend'"), ("'单局得分超过 5000'", "'Score over 5,000 in one run'"),
    ("'连击之王'", "'Combo king'"), ("'单局达成 30 连击'", "'Reach a 30 combo in one run'"),
    ("'极速猎人'", "'Speed hunter'"), ("'累计加速骑行 2 分钟'", "'Boost for 2 minutes in total'"),
    ("'毫发无损'", "'Untouchable'"), ("'单局连续 500 米不受伤'", "'500 m without a scratch in one run'"),
    ("'视角探索者'", "'Camera explorer'"), ("'体验全部 5 种视角'", "'Try all 5 camera views'"),
    ("成就解锁 · ", "Achievement unlocked · "),
    ("(done ? '已解锁'", "(done ? 'Unlocked'"),
    ("head.textContent = '已解锁 '", "head.textContent = 'Unlocked '"),
    ("还没有记录<br>完成一局并保存成绩，就能登上榜单",
     "No runs yet<br>Finish a ride and post the score to get on the board"),
    (" + ' 金币 · ' + ", " + ' coins · ' + "),
    ("'最高分 '", "'Best '"),
    ("' · 成就 '", "' · Achievements '"),
    ("' · 累计 '", "' · Total '"),
    ("toLocaleString('zh-CN')", "toLocaleString('en-US')"),
]

CREDITS = """Pelican Ride (Pelican Coast Ride)
Copyright (c) 2026 liyue-aigc
MIT License — the full text is in LICENSE next to this file.
Source: https://github.com/liyue-aigc/pelican-ride (commit %s)

Modifications by MD Nexa (December 2026): the user interface was translated
from Chinese to English, and a posted run is also sent to the shared MD Nexa
arcade leaderboard. The game code, art and audio are unchanged. Every asset is
generated in code; the build makes no external request at run time.
""" % COMMIT[:7]

ENTRY = {
    "title": "Pelican Coast Ride",
    "slug": SLUG,
    "url": "/play/pelican-ride/",
    "license": "MIT",
    "license_full": "MIT",
    "repo": "https://github.com/liyue-aigc/pelican-ride",
    "author": "liyue-aigc",
    "category": "racing",
    "score": 4.6,
    "blurb": ("A complete 3D game hosted here: a pelican on a bicycle down an endless coastal road, "
              "with coins, jumps, boosts, five cameras and 19 achievements."),
    "own": False,
}


def catalogue(root):
    """Put the game on the arcade index in play/games.json, once."""
    path = root / 'play' / 'games.json'
    games = json.loads(path.read_text(encoding='utf-8'))
    if any(g.get('slug') == SLUG for g in games):
        return False
    at = sum(1 for g in games if g.get('own'))
    games.insert(at, dict(ENTRY))
    path.write_text(json.dumps(games, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return True


def repo_root():
    here = pathlib.Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        if (parent / 'play' / 'games.json').is_file():
            return parent
    raise SystemExit('repository root not found')


def source(root):
    """A checkout of the pinned commit, downloaded if it is not already here."""
    local = root / '_vendor' / 'liyue-aigc_pelican-ride'
    if (local / 'src' / 'game.js').is_file():
        return local
    print('downloading', TARBALL)
    with urllib.request.urlopen(TARBALL, timeout=120) as r:
        blob = r.read()
    with tarfile.open(fileobj=io.BytesIO(blob), mode='r:gz') as tar:
        tar.extractall(root / '_vendor')
    got = sorted((root / '_vendor').glob('pelican-ride-*'))
    if not got:
        raise SystemExit('unexpected tarball layout')
    got[0].rename(local)
    return local


def patch(path, pairs):
    text = path.read_text(encoding='utf-8')
    for old, new in pairs:
        if old not in text:
            raise SystemExit('missing in %s: %r' % (path, old[:80]))
        text = text.replace(old, new)
    path.write_text(text, encoding='utf-8')


def main():
    root = repo_root()
    src = source(root)
    dst = root / 'play' / SLUG / 'game'
    if dst.exists():
        shutil.rmtree(dst)
    (dst / 'src').mkdir(parents=True)
    (dst / 'vendor').mkdir()

    for name in FILES:
        shutil.copy2(src / name, dst / name)
    for name in SRC_FILES:
        shutil.copy2(src / 'src' / name, dst / 'src' / name)
    for name in VENDOR_FILES:
        shutil.copy2(src / 'vendor' / name, dst / 'vendor' / name)

    three = dst / 'vendor' / 'three.module.min.js'
    got = hashlib.sha256(three.read_bytes()).hexdigest()
    if got != THREE_SHA256:
        raise SystemExit('three.js checksum mismatch: ' + got)

    patch(dst / 'index.html', HTML)
    patch(dst / 'src' / 'game.js', GAME)
    patch(dst / 'src' / 'meta.js', META)
    (dst / 'CREDITS.txt').write_text(CREDITS, encoding='utf-8')
    listed = catalogue(root)

    left = [p.name for p in [dst / 'index.html', dst / 'src' / 'game.js', dst / 'src' / 'meta.js']
            if any('\u4e00' <= ch <= '\u9fff' and line.strip() and not line.strip().startswith(('//', '/*', '*', '<!--'))
                   for line in p.read_text(encoding='utf-8').splitlines()
                   for ch in line)]
    print('vendored', SLUG, 'from', COMMIT[:7], 'into', dst)
    print('catalogue entry added:', listed)
    print('files:', sum(1 for _ in dst.rglob('*') if _.is_file()))
    if left:
        print('WARNING: untranslated UI in', left)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
