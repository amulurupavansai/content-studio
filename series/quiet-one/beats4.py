import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beats import Beats
B = Beats(4); at, end = B.at, B.end
SH = ['', 'The King ran', 'Somebody whispered', 'And it got bigger', 'Because quiet', "So what's", "I didn't think", 'I was just scared', 'So I screamed', 'AAAAAH', 'And the snow slowed', 'Like it hit', 'My whole life', "It's not weak", 'So I kept going', 'STOP STOP STOP', 'It was working', 'The whole mountain', 'Then my voice', 'One more try', 'and it would']
CUTS = [0] + [round(at(p) - .06, 3) for p in SH[1:]]; CARD = B.last + .45; END = CARD + 1.95; CUTS.append(END + 1)
CARDT = ['ONE WHISPER', 'AND IT FALLS', 'FOLLOW FOR THE END']
_c = dict(zip(SH, CUTS))
STOPS = [at('STOP', k) for k in (1, 2, 3)]
MUSIC = [[0, _c["So what's"] - .05, 'epic'], [_c["So what's"], _c['So I screamed'], 'soft'], [_c['And the snow slowed'], _c['My whole life'] - .05, 'epic'], [_c['My whole life'], _c['So I kept going'] - .05, 'soft'], [_c['So I kept going'], _c['Then my voice'] - .05, 'epic'], [_c['One more try'], END, 'dark']]
RISER = [[_c['I was just scared'], _c['AAAAAH']]]
FX = [[.05, 'rumble', 1.6], [.9, 'rocks', .8], [_c['The King ran'] + .1, 'step', .6], [_c['The King ran'] + .4, 'step', .6], [_c['The King ran'] + .7, 'step', .6], [at('Please'), 'hush', 1.0], [_c['And it got bigger'] + .05, 'boom', 1.5], [_c['And it got bigger'] + .1, 'rumble', 1.5], [_c["So what's"], 'swish', .4], [_c['I was just scared'], 'heart', 1.0], [at('AAAAAH'), 'yell', 1.0], [at('AAAAAH') + .45, 'yell', .9], [at('AAAAAH') + .05, 'hit', .8],
      [_c['And the snow slowed'] + .2, 'slide', .8], [_c['Like it hit'] + .1, 'puff', 1.2], [_c['Like it hit'] + .15, 'low', .9], [_c['My whole life'] + .2, 'laugh', .4], [_c["It's not weak"], 'hit', .6], [at("It's soft"), 'shimmer', .5]] + [[s, 'yell', .9] for s in STOPS] + [[s + .15, 'puff', 1.0] for s in STOPS] + [[s + .1, 'hit', .6] for s in STOPS] + [[_c['It was working'] + .1, 'shimmer', .6], [_c['The whole mountain'] + .1, 'low', 1.2], [_c['The whole mountain'] + .2, 'rumble', .7], [at('cracked'), 'tick', .9], [at('cracked') + .05, 'hit', .7], [_c['One more try'] + .1, 'heart', 1.0], [_c['One more try'] + 1.0, 'heart', 1.1], [_c['One more try'] + 1.9, 'heart', 1.2], [CARD, 'low', .9]]
