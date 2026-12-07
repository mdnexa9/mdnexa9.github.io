            '<b>The job:</b> every floor holds two glowing sigils. Collect both and the door lights up \u2014 then walk into it. Two sigils, one door, three floors.',
            '<b>Computer:</b> <b>WASD</b> or the arrow keys to move, <b>P</b> or <b>Esc</b> to pause, <b>R</b> to start the run again. <b>Space</b> starts from the menu, and <b>1</b> or <b>2</b> pick the difficulty.',
            '<b>Phone:</b> press anywhere on the board and drag. Your finger is the stick: the player moves away from the point you first touched, and lets go when you lift.',
            '<b>Light:</b> each guard carries a lantern. The amber cone is what he can see \u2014 it stops at walls, and the dark patches on the floor shorten it to a few steps.',
            '<b>The alarm:</b> the bar above the board fills while you are lit and drains while you are not. If it fills, you are spotted and the floor starts over, so a quick dash through a cone is survivable; standing in one is not.',
            '<b>Score:</b> 250 a sigil, a clear bonus per floor that shrinks with the time you took, and 1,500 at the end if you were never spotted. The best run is saved on your device.',
        ],
        tips=[
            'Walk behind a guard, never in front of him. His cone points where he is going, and it turns slowly \u2014 the walk back along a corridor is usually safe.',
            'Shadow is not invisibility, it is a shorter cone. A guard two steps away can still see into it, so use shadow to cross a corridor, not to stand next to a lantern.',
            'Wait at the end of a patrol. Guards pause and sweep the lantern left and right before turning around; that sweep is the only time their cone leaves the corridor you want.',
            'The alarm drains slower than it fills, so two short exposures are safer than one long one. Break line of sight early rather than late.',
            'In the gallery both sigils sit in the central shaft. Get them in one trip and you only have to cross the lit middle once.',
            'The vault has four guards on long beats. Follow one of them for a full lap before you move \u2014 the gap you want is behind the guard on the right-hand corridor.',
        ],
        faq=[
            ('Is Gloam free?', 'Yes \u2014 free, no account, no install, and it runs in the browser on a phone or a computer. Nothing is downloaded: the floors, the guards and the light are drawn and sounded in the page.'),
            ('Does it work on a phone?', 'Yes. Drag anywhere on the board and the player follows your finger like a stick, and the whole board is built for a phone held upright.'),
            ('How many floors are there?', 'Three: the cellars, the gallery and the vault. Each has two sigils and one door, and Normal and Expert change the guards\u2019 sight, speed and the alarm.'),
            ('Can a guard see through a wall?', 'No. Every lantern cone is traced against the floor tile by tile, so walls, corners and pillars genuinely block it. If you can see the guard around a corner, he cannot see you.'),
            ('What happens when I am spotted?', 'The alarm bar fills, the screen flashes red and the floor restarts with the same layout. You keep your score so far, minus a small penalty, and lose the time.'),
            ('Is the score saved?', 'The best run stays on your device, and a finished run can be posted to the board from the play screen.'),
        ],
        scores_note=('A run counts when all three floors are cleared. Post it from the play screen; the best score also stays on your device.'),
        links=[('/play/beatline/', 'Beatline'), ('/play/node-nine/', 'Node Nine'),
               ('/play/emberhold/', 'Emberhold'), ('/play/night-ward/', 'Night Ward'),
               ('/play/kart-royale/', 'Kart Royale'), ('/play/cinderwatch/', 'Cinderwatch')],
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
