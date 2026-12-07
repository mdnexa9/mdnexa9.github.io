#!/usr/bin/env python3
"""Batch 20: Beatline, our own four-lane rhythm game.

Beatline is not an import: one canvas, one script, and no audio files at all.
The chart you catch is the melody — every lane is a step of the scale, so a
clean run literally plays the lead line, while the kick, snare, hats and bass
are scheduled from the same clock underneath it.

Three tracks, two difficulties, keyboard on a computer and four big lanes on a
phone. Nothing is downloaded, nothing loops a recording.
"""

from games import EN


def page(**kw):
    g = dict(EN)
    g.update({
        'own_tag': 'New \u00b7 made by MD Nexa',
        'stage_class': '',
        'stage': '    <canvas id="c" aria-label="Beatline rhythm game board"></canvas>',
        'ov_title': 'Track cleared', 'ov_note': 'accuracy and combo', 'again': 'Play it again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'scores_label': 'Top runs',
        'scores_note': 'Score, accuracy and the longest combo all count. Post the run from the play screen.',
        'footer': ('Beatline is our own code: the chart is generated from a scale, and every '
                   'drum, bass note and lead note is synthesised in the page. No audio files, '
                   'no third-party assets.'),
        'links': [('/play/node-nine/', 'Node Nine'), ('/play/emberhold/', 'Emberhold'),
                  ('/play/night-ward/', 'Night Ward'), ('/play/kart-royale/', 'Kart Royale'),
                  ('/play/cinderwatch/', 'Cinderwatch'), ('/play/hole-city/', 'Hole City')],
    })
    g.update(kw)
    return g


GAMES = [

    # ----------------------------------------------------------------- BEATLINE
    page(
        slug='beatline', title='Beatline',
        genre=['Rhythm', 'Music', 'Timing'],
        accent='#ff5fd2', accent2='#38e8ff',
        kicker='Rhythm \u00b7 four lanes \u00b7 three tracks',
        meta_title='Beatline \u2014 a free rhythm game in the browser | MD Nexa',
        desc=('Beatline is a free four-lane rhythm game that runs in the browser: three tracks, '
              'two difficulties, and every note you hit is a note you hear, because the chart is '
              'the melody. Keyboard on a computer, four big lanes on a phone, no install, no '
              'account, nothing to download.'),
        og_title='Beatline \u2014 four lanes, and your keys are the melody',
        og_desc='Three tracks, two difficulties, and music synthesised live: hit the line on time and you play the lead.',
        h1='Beatline',
        tagline='Four lanes, one clock. The chart is the melody, so you are not matching the song \u2014 you are playing it.',
        meta=['1 player', 'Keyboard &amp; touch', 'Rhythm \u00b7 3 tracks, 2 difficulties'],
        hero=('Beatline is a rhythm game built to be played with two hands and nothing else. Four '
              'lanes run down the board, notes fall towards a line near the bottom, and every lane '
              'is a step of the scale \u2014 low lanes are the low notes, high lanes are the high '
              'ones. That single rule is the whole design: when you hit a note on time you hear it, '
              'so a clean run plays the lead melody of the track, and a sloppy one sounds like '
              'one. Underneath it, the kick, the snare, the hats and the bass are scheduled from '
              'the same clock, which means the music never drifts from the chart no matter what the '
              'frame rate does. Three tracks cover the range: Cold Start is a slow boot at 96 BPM '
              'with a forgiving chart, Neon Corridor runs at 126 BPM with syncopated figures, and '
              'Overdrive at 148 BPM is sixteenth runs and two-note chords at once. Each one has a '
              'normal chart and a hard one, so the same track is a different job the second time. '
              'The signal bar is the only way to fail: a perfect hit pushes it up a little, a miss '
              'takes a big bite out of it, and if it empties the track drops. Everything else is '
              'scored, not punished \u2014 the run ends with a letter grade built from your accuracy '
              'and your longest combo, not from how long you lasted.'),
        hud=[('Score', 'score'), ('Combo', 'time'), ('Accuracy', 'best')],
        hint=('Computer: D F J K or the arrow keys, Space to start, P to pause. Phone: tap the lane '
              'you want to hit. Perfect is \u00b155 ms, great is \u00b1100, and a note that passes the '
              'line unhit is a miss.'),
        howto=[
            '<b>The line:</b> notes fall down the four lanes towards the bright line near the bottom. Hit each lane as its note crosses the line, not before it arrives.',
            '<b>Computer:</b> <b>D</b> <b>F</b> <b>J</b> <b>K</b> for the four lanes, or the arrow keys. <b>Space</b> starts the selected track, <b>P</b> or <b>Esc</b> pauses (the music really does stop), <b>R</b> goes back to the menu.',
            '<b>Phone:</b> tap anywhere down a lane, not just on the button, so your thumb does not have to find a small target. Chords are two lanes at once \u2014 two thumbs, or slide across.',
            '<b>Timing:</b> within 55 milliseconds is <b>PERFECT</b>, within 100 is <b>GREAT</b>, within 165 is <b>GOOD</b>. Past that the note passes and counts as a miss.',
            '<b>Signal:</b> the bar under the lanes is the only way to fail a track. Hits push it up, a miss takes a serious bite, and an empty bar ends the run.',
            '<b>Score:</b> a combo multiplies every hit up to four times, and a finished run adds a bonus for the longest combo and the signal you kept. The grade at the end is your accuracy: S at 97%, A at 93%, B at 85%.',
        ],
        tips=[
            'Watch the line, not the notes. Your eyes should sit just above the hit line; the notes above it are only there to tell you what is coming.',
            'Two lanes at the same time means a chord: D and K together if it is the outer pair, F and J if it is the inner one. Do not try to slide a thumb across a chord on a phone.',
            'Accuracy multiplies more than speed does. Ten perfects are worth more than twenty panicked goods, and the multiplier rewards both.',
            'On a phone, hold the device with two thumbs and keep each thumb over its half of the board. The lane itself is the button; the printed letters are only there for keyboard players.',
            'Cold Start is the one to learn the timing on: 96 BPM, wide windows in practice, and almost no chords. Then move to Neon Corridor with the same hands.',
            'If a track drops, the difficulty is the problem, not your reflexes: switch to normal on the same song and the chart loses the sixteenth runs and most of the chords.',
        ],
        faq=[
            ('Is Beatline free?', 'Yes \u2014 free, no account, no install, and it runs in the browser on a phone or a computer. There is no audio file to download: the music is synthesised as you play.'),
            ('Does it work on a phone?', 'Yes. Four lanes, each tappable anywhere down its length, and the board is built for a phone held upright. Headphones help a lot, since the whole game is timing.'),
            ('How many tracks are there?', 'Three: Cold Start at 96 BPM, Neon Corridor at 126 BPM and Overdrive at 148 BPM. Each one has a normal and a hard chart, so there are six charts to clear.'),
            ('Why does the music stop when I pause?', 'Because the music is being generated on the same clock as the chart. Pausing suspends the audio clock itself, so the notes are exactly where you left them when you come back.'),
            ('How do I fail?', 'Only by emptying the signal bar, which drops when you miss notes. There is no timer and no health bar to top up: clean play keeps it high.'),
            ('Is the score saved?', 'The best score stays on your device, and you can post a finished run to the board from the play screen.'),
        ],
        scores_note=('Score, accuracy and the longest combo all count. Post the run from the play screen; the best score also stays on your device.'),
        links=[('/play/node-nine/', 'Node Nine'), ('/play/emberhold/', 'Emberhold'),
               ('/play/night-ward/', 'Night Ward'), ('/play/kart-royale/', 'Kart Royale'),
               ('/play/cinderwatch/', 'Cinderwatch'), ('/play/hole-city/', 'Hole City')],
    ),

]


def apply(build):
    """Append the batch after the other game files have filled build.GAMES."""
    have = {g['slug'] for g in build.GAMES}
    for game in GAMES:
        if game['slug'] in have:
            for g in build.GAMES:
                if g['slug'] == game['slug']:
                    g.update(game)
                    break
        else:
            build.GAMES.append(dict(game))
