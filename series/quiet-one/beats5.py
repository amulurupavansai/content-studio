import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beats import Beats
B = Beats(5); at, end = B.at, B.end
SH = ['', 'One whisper', 'Then somebody', 'HEY', 'Then Grandma', 'Then everyone', 'The whole city', 'And it came down', 'Then the King', 'I saved you', 'And he leaned', 'So Wren', 'One word', 'Enough', 'And the sky', 'He took off', 'That night', 'For the first time', 'GOODNIGHT BO', 'And behind', 'something whispered']
CUTS = [0] + [round(at(p) - .06, 3) for p in SH[1:]]; CARD = B.last + .45; END = CARD + 1.95; CUTS.append(END + 1)
CARDT = ['WHO SAID', 'THAT?', 'FOLLOW FOR THE NEXT STORY']
_c = dict(zip(SH, CUTS))
SKYT = _c['And the sky'] + .1
MUSIC = [[0, _c['HEY'], 'dark'], [_c['HEY'], _c['And it came down'] - .05, 'epic'], [_c['And it came down'], _c['Then the King'] - .05, 'soft'], [_c['Then the King'], _c['One word'], 'dark'], [_c['And the sky'], _c['That night'] - .05, 'epic'], [_c['That night'], _c['And behind'] - .05, 'warm'], [_c['And behind'], END, 'dark']]
RISER = [[_c['So Wren'], _c['Enough']]]
FX = [[.1, 'heart', 1.0], [_c['One whisper'] + .1, 'low', 1.1], [_c['One whisper'] + .3, 'rumble', .8], [at('HEY'), 'yell', 1.0], [at('HEY') + .05, 'hit', .9], [_c['Then Grandma'] + .1, 'yell', .9], [_c['Then everyone'] + .05, 'yell', .7], [_c['Then everyone'] + .25, 'yell', .7], [_c['The whole city'] + .1, 'yell', .8], [_c['The whole city'] + .5, 'yell', .8], [_c['The whole city'] + .9, 'yell', .8], [_c['The whole city'] + .3, 'boom', .9], [_c['And it came down'] + .1, 'shimmer', .8], [_c['And it came down'] + .2, 'puff', .7],
      [_c['Then the King'] + .2, 'step', .8], [_c['Then the King'] + .7, 'step', .8], [_c['I saved you'] + .1, 'horn', .4], [_c['And he leaned'] + .2, 'heart', .9], [_c['So Wren'] + .2, 'slide', .4], [at('Enough'), 'hush', 1.3], [SKYT, 'boom', 2.0], [SKYT + .05, 'rumble', 1.3], [SKYT + .3, 'shimmer', 1.0], [_c['He took off'] + .4, 'hit', .6], [_c['That night'], 'shimmer', .4], [_c['For the first time'] + .2, 'slide', .3], [at('GOODNIGHT'), 'yell', .6], [_c['And behind'] + .1, 'low', .9], [B.at('Goodnight', 2), 'hush', 1.1], [B.at('Goodnight', 2) + .1, 'low', 1.3], [CARD, 'low', .9]]
