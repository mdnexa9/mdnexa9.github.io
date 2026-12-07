set -euo pipefail
python3 .github/patch24.py
python3 arcade_games/build_all.py > /tmp/build_all.log 2>&1 || { echo "BUILD_ALL FAILED"; tail -50 /tmp/build_all.log; exit 1; }
python3 tools/build_catalog.py > /tmp/build_catalog.log 2>&1 || { echo "BUILD_CATALOG FAILED"; tail -50 /tmp/build_catalog.log; exit 1; }
tail -2 /tmp/build_all.log
tail -22 /tmp/build_catalog.log
for slug in trivault foundry rampart inklands doubloon riftjump kiosk; do
  test -s play/$slug/index.html
  test -s play/$slug/play/index.html
done
for cat in trivia tower territory merge runner tycoon; do grep -q "data-cat=\"$cat\"" play/index.html; done
python -m pip install --quiet pillow
python3 .github/covers24.py play/covers
ls -l play/covers/trivault.jpg play/covers/kiosk.jpg
python3 .github/scripts/pp_sitemap_dates.py
git config user.name "MD Nexa Bot"
git config user.email "mdnexa9@gmail.com"
git add -A
    git status --short | head -40
git add -A
if git diff --cached --quiet; then echo "nothing new to commit"; exit 0; fi
git commit -m "Arcade batch 24: seven new games, seven new kinds [import-bot]"
for i in 1 2 3 4 5; do
  git pull --rebase --autostash origin main || true
  if git push; then echo pushed; exit 0; fi
  sleep $((i * 3))
done
exit 1
