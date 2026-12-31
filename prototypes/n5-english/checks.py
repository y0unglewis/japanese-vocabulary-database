"""Shared sentence checks (apply_examples.py and validate.py)."""
import re
IRREGULAR = {'する': 'し', 'くる': 'きこ', 'いい': 'よ'}
def marked(s):
    m = re.findall(r'<u>([^<>]+)</u>', s)
    return len(m) == 1 and bool(m[0].strip()) and not re.search(r'[<>|\t\n]', re.sub(r'</?u>', '', s))
def on_target(r):
    """Heuristic: underlined Japanese starts like the expression or reading (or an irregular stem)."""
    t = re.findall(r'<u>([^<>]+)</u>', r['example_ja'])[0]
    starts = set()
    for k in ('expression', 'reading'):
        for x in re.split(r'[;；]', r[k]):
            x = x.strip().lstrip('～〜(（')
            if x:
                starts.add(x[0]); starts.update(IRREGULAR.get(x, ''))
    return t[0] in starts
