"""Shared sentence checks (apply_examples.py and validate.py)."""
import re
# verbs/adjectives whose stem changes beyond the final kana (or is usually written another way)
IRREGULAR = {'する': ['し', 'さ', 'でき'], 'くる': ['き', 'こ', 'くれ'], '来る': ['来'], 'いい': ['よ'], '行く': ['行っ']}
ENDINGS = 'うくぐすつぬぶむるい'
def marked(s):
    m = re.findall(r'<u>([^<>]+)</u>', s)
    return len(m) == 1 and bool(m[0].strip()) and not re.search(r'[<>&|\t\n]', re.sub(r'</?u>', '', s))
def forms(r):
    for k in ('expression', 'reading'):
        for x in re.split(r'[;；、]', r[k]):
            x = re.sub(r'[(（][^)）]*[)）]?', '', x).strip().lstrip('～〜').rstrip('～〜').strip()
            if x.endswith('する') and len(x) > 2: x = x[:-2]
            if x: yield x
def on_target(r):
    """Heuristic: the underlined Japanese contains the word, or the stem of an inflecting word."""
    t = re.findall(r'<u>([^<>]+)</u>', r['example_ja'])[0]
    for f in forms(r):
        parts = [x for x in re.split('[～〜]', f) if x]
        if len(parts) > 1:      # split patterns such as いくら～ても: every part, in order
            if re.search('.*'.join(map(re.escape, parts)), t): return True
            continue
        stem = f[:-1] if len(f) > 1 and f[-1] in ENDINGS else f
        if stem in t or any(t.startswith(a) for a in IRREGULAR.get(f, [])): return True
    return False
