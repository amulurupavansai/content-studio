import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beats import Beats
B = Beats(3); at, end = B.at, B.end
SH = ['', 'Then whisper', "Here's the problem", "I can't whisper", 'I never could', 'I leaned in', 'HELLO', "It didn't even", 'The whole city', 'But the King', 'He sent', 'Then he bent', 'I never split', 'I just found', 'And took', "But I've been", 'He turned', 'And he whispered', 'Fall', 'For one second', 'Then the other']
CUTS = [0] + [round(at(p) - .06, 3) for p in SH[1:]]; CARD = B.last + .45; END = CARD + 1.95; CUTS.append(END + 1)
CARDT = ['WHO CAN', 'STOP IT?', 'FOLLOW FOR PART 4']
_c = dict(zip(SH, CUTS))
FALLT = _c['Then the other'] + .15
MUSIC = [[0, _c["Here's the problem"] - .05, 'dark'], [_c["Here's the problem"], _c['HELLO'], 'warm'], [_c['The whole city'], _c['But the King'] - .05, 'warm'], [_c['But the King'], _c['I just found'], 'dark'], [_c['I just found'], _c["But I've been"] - .05, 'soft'], [_c["But I've been"], _c['Fall'], 'dark'], [_c['Then the other'], END, 'epic']]
RISER = [[_c['He turned'], _c['Fall']]]
FX = [[.1, 'low', .9], [_c['Then whisper'] + .1, 'hit', .6], [_c["Here's the problem"], 'swish', .4], [_c['I never could'] + .1, 'yell', .7], [_c['I leaned in'] + .2, 'step', .5], [at('HELLO'), 'yell', .9], [at('HELLO') + .08, 'hit', .5], [_c["It didn't even"] + .5, 'tick', .6], [_c["It didn't even"] + .9, 'tick', .4], [_c['The whole city'] + .1, 'laugh', 1.0], [_c['But the King'] + .05, 'low', .8],
      [_c['He sent'] + .2, 'swish', .5], [_c['Then he bent'] + .1, 'step', .7], [_c['I never split'] + .2, 'heart', .8], [_c['I just found'] + .05, 'shimmer', .5], [_c['And took'] + .45, 'hit', .7], [_c["But I've been"] + .35, 'hush', .8], [_c["But I've been"] + .55, 'boom', 1.1], [_c["But I've been"] + .6, 'rocks', 1.0], [_c['He turned'] + .1, 'step', .6], [at('Fall'), 'hush', 1.3], [at('Fall') + .1, 'low', 1.2], [at('nothing') + .1, 'heart', .9], [FALLT, 'boom', 1.9], [FALLT + .05, 'rocks', 1.1], [FALLT + .1, 'rumble', 1.5], [FALLT + 1.3, 'rumble', 1.5], [CARD, 'low', .9]]
