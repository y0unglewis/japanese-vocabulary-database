"""Download the pinned TTS assets into ./tts_assets and install the pinned Python packages. Windows x64 or Linux x64,
64-bit Python 3.10+. Usage: python setup_tts.py   (about 100 MB; safe to re-run)"""
import hashlib, os, platform, subprocess, sys, tarfile, urllib.request
DIR = os.environ.get('TTS_DIR', 'tts_assets')
assert platform.machine().lower() in ('amd64', 'x86_64'), 'only x64 is pinned here'
win = sys.platform == 'win32'
VV = 'https://github.com/VOICEVOX'
def A(url, sha): return url.rsplit('/', 1)[1], url, sha
WHEEL = A(VV + '/voicevox_core/releases/download/0.17.2/voicevox_core-0.17.2-cp310-abi3-' + ('win_amd64.whl' if win else 'manylinux_2_34_x86_64.whl'),
          'a3737bf3fceedabc09054dec81df1060dd675893f59883294688b67692cfa73e' if win else '5b0572eee618879a5f9783415e164e27fa7ba76754b6dd008c247644c9b4cb12')
ORT = A(VV + '/onnxruntime-builder/releases/download/voicevox_onnxruntime-1.17.3/voicevox_onnxruntime-' + ('win' if win else 'linux') + '-x64-1.17.3.tgz',
        '32b07e7c6c59030434b54eb0255912510942faf193c7a14e0e1a168db5796265' if win else '72b5287fdd48dc833a9929f6e9e3826e793b54ce1202181be93f63823a222f58')
VVM = A(VV + '/voicevox_vvm/releases/download/0.17.1/0.vvm', 'ecd35374d4182cd883cba5040376f7f888cc6ba248b1c2f4cea07cdb34bb1318')
DIC = A('https://github.com/r9y9/open_jtalk/releases/download/v1.11.1/open_jtalk_dic_utf_8-1.11.tar.gz',
        'fe6ba0e43542cef98339abdffd903e062008ea170b04e7e2a35da805902f382a')
def fetch(name, url, sha):
    p = os.path.join(DIR, name)
    if not os.path.exists(p):
        print('downloading', url); urllib.request.urlretrieve(url, p + '.part'); os.replace(p + '.part', p)
    assert hashlib.sha256(open(p, 'rb').read()).hexdigest() == sha, 'checksum mismatch: ' + p
    return p
if __name__ == '__main__':
    os.makedirs(DIR, exist_ok=True)
    wheel, *_ = (fetch(*WHEEL),)
    for a in (ORT, DIC):
        with tarfile.open(fetch(*a)) as t: t.extractall(DIR)
    fetch(*VVM)
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', wheel, 'numpy==2.5.4' if sys.version_info >= (3, 12) else 'numpy', 'lameenc==1.9.0'])
    print('ready: python gen_audio.py')
