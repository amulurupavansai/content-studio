import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beats import Beats
B = Beats(2); at, end = B.at, B.end
SH = ['', 'With a sigh', 'I asked her how', 'I was five', 'She split', 'by saying', 'But the King', 'He says HE', 'And he just heard', 'So everyone', 'Whoever cracks', 'One by one', 'Then it was', 'Her hands', 'If she whispers', 'So I stepped', 'And I did', 'IT WAS ME']
CUTS = [0] + [round(at(p) - .06, 3) for p in SH[1:]]; CARD = B.last + .45; END = CARD + 1.95; CUTS.append(END + 1)
CARDT = ['CAN BO', 'WHISPER?', 'FOLLOW FOR PART 3']
D1, D2, D3 = (at('Ding', k) for k in (1, 2, 3)); SPLITT = at('mountain') + .05
_c = dict(zip(SH, CUTS))
MUSIC = [[0, _c['I was five'], 'dark'], [_c['I was five'], _c['She split'], 'soft'], [_c['She split'], _c['But the King'] - .05, 'epic'], [_c['But the King'], _c['So everyone'] - .05, 'dark'], [_c['So everyone'], _c['So I stepped'] - .05, 'dark'], [_c['So I stepped'], _c['IT WAS ME'] - .1, 'warm'], [_c['IT WAS ME'], END, 'epic']]
RISER = [[_c['If she whispers'], _c['So I stepped']]]
FX = [[.1, 'glass', .6], [.7, 'glass', .35], [at('sigh'), 'sigh', .7], [at('wrote'), 'scratch', .8], [at('I was five'), 'tick', .5], [at('I said'), 'tick', .5], [at('goodnight'), 'tick', .5], [SPLITT, 'boom', 1.8], [SPLITT + .05, 'rocks', 1.0], [SPLITT + .1, 'rumble', 1.1], [at('by saying'), 'shimmer', .5],
      [_c['But the King'], 'horn', .5], [_c['But the King'] + .1, 'low', .8], [at('He says HE') + .5, 'hit', .6], [_c['And he just heard'] + .1, 'panes', .35], [at('windows', 1), 'glass', .5], [_c['So everyone'] + .1, 'bell', .7], [_c['Whoever cracks'], 'low', 1.0], [D1, 'hush', .8], [D2, 'hush', .8], [D3, 'hush', .8], [D1 + .12, 'bell', .8], [D2 + .12, 'bell', .8], [D3 + .12, 'bell', .8],
      [_c['Then it was'], 'step', .6], [_c['Her hands'] + .1, 'heart', .9], [_c['If she whispers'] + .1, 'heart', 1.0], [_c['If she whispers'] + .9, 'heart', 1.1], [_c['So I stepped'] + .25, 'step', .7], [_c['So I stepped'] + .6, 'step', .6], [_c['And I did'] + .6, 'slide', .35], [at('IT WAS ME'), 'yell', .6], [at('IT WAS ME') + .1, 'hit', .9], [CARD, 'low', .9]]
