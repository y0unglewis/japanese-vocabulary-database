"""Two steps, on Windows x64 or Linux x64 with Python 3.10+, internet access and ffmpeg on PATH.
  python run_v060.py readings   downloads the pinned engine, writes sentence_readings.tsv and sentence_review_focus.tsv
     -> review every reading; put fixes in sentence_overrides.tsv (guid, find, replace, reason); run this step again
  python run_v060.py audio      synthesizes (checkpoint every 100), builds v0.6.0, validates. Safe to rerun."""
import importlib.util, json, os, subprocess, sys, time, zipfile
os.environ['PYTHONUTF8'] = '1'   # Japanese output on Windows consoles
run = lambda *a: subprocess.run([sys.executable, *a], check=True)
def configure():
    C = json.load(open('config.json', encoding='utf-8'))
    if C['version'] == '0.6.0': return
    prev = 'ocean-and-ember-jlpt-n4-v0.5.0.apkg'
    C.update(version='0.6.0', previous_release_apkg=prev, output_apkg='ocean-and-ember-jlpt-n4-v0.6.0.apkg', build_mod=max(int(time.time()), C['build_mod'] + 1))
    json.dump(C, open('config.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
step = sys.argv[1] if len(sys.argv) > 1 else ''
if step == 'readings':
    run('setup_tts.py'); run('gen_sentences.py', '--readings'); run('review_readings.py')
    if not os.path.exists('sentence_overrides.tsv'): open('sentence_overrides.tsv', 'w', encoding='utf-8').write('guid\tfind\treplace\treason\n')
elif step == 'audio':
    run('setup_tts.py')
    for n in (100, 200, 300, 400, 500, 600, 668):
        run('gen_sentences.py', '--upto', str(n))
        if n < 668: run('checkpoint.py', f'../Ocean_Ember_N4_v0_6_0_audio_{n}_Checkpoint.zip')
    run('gen_sentences.py', '--finalize'); configure(); run('build_v060.py')
    log = ''
    for script in (['validate_v060.py', 'ocean-and-ember-jlpt-n4-v0.6.0.apkg'], ['validate_v060_backend.py']):
        if script[0] == 'validate_v060_backend.py' and not importlib.util.find_spec('anki'):
            log += 'Anki backend tests NOT RUN: anki is not installed (pip install anki==26.11)\n'; continue
        p = subprocess.run([sys.executable, *script], capture_output=True, text=True, encoding='utf-8', errors='replace')
        log += f'$ {" ".join(script)}  (exit {p.returncode})\n{p.stdout}{p.stderr[-2000:]}\n'
    note = open('NOTICE.md', encoding='utf-8').read()
    if '## Sentence audio' not in note:
        open('NOTICE.md', 'a', encoding='utf-8').write('\n## Sentence audio (v0.6.0)\n- Credit: **VOICEVOX:四国めたん**. Same engine, voice model, speaker and terms as the vocabulary audio above.\n')
    open('test_results_v0.6.0.txt', 'w', encoding='utf-8').write(log); print(log)
    run('checkpoint.py', '../Ocean_Ember_N4_v0_6_0_Checkpoint.zip')
    print('Read test_results_v0.6.0.txt before using the APKG.')
else:
    sys.exit(__doc__)
