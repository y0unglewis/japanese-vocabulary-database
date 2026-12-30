"""JMdict glosses (offline, jamdict-data) for words given as arguments."""
import sys
from jamdict import Jamdict
jam = Jamdict()
for w in sys.argv[1:]:
    es = jam.lookup(w, strict_lookup=True, lookup_chars=False, lookup_ne=False).entries
    for e in es[:3]:
        print(w, '|', '/'.join(k.text for k in e.kana_forms)[:30], '|', ' ; '.join(', '.join(g.text for g in s.gloss[:4]) for s in e.senses[:7]))
