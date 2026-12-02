"""Public challenge: a ciphertext made with the hand cipher of chapter 15 from a Latin text that is not disclosed.
The method and this program are public; the plaintext and the homophone table are not. A SHA-256 commitment to the
plaintext (with a secret salt) is published now, so the answer can be checked later and cannot be changed.
Usage: python3 -I challenge.py <data_dir> <out_dir> <ext_dir> <ext4_dir> <zl_file> <private_dir> <secret_plaintext_file>"""
import sys, os, re, json, random, hashlib, secrets
HERE = os.path.dirname(os.path.abspath(__file__))
PRIV, SECRET = sys.argv[6], sys.argv[7]
G = {'__name__': 'tests6_lib', '__file__': os.path.join(HERE, 'tests6.py')}
sys.argv = sys.argv[:6] + ['NONE']
src = open(os.path.join(HERE, 'tests6.py')).read()
exec(src[:src.index("# ---------------------------------------------------------------- F")], G)
exec(src[src.index("# ---------------------------------------------------------------- C"):src.index("if 'C' in PARTS:")], G)
exec(open(os.path.join(HERE, 'cipher_build.py')).read(), G)
OUT, EXT = G['OUT'], G['EXT']
rr = random.SystemRandom()
txt = open(SECRET, encoding='utf-8', errors='ignore').read().lower()      # the source is not named here
words = re.findall(r'[a-z]+', txt)
start = rr.randrange(0, len(words) - 1200)
plain_words = words[start:start + 1000]
plain = ''.join(plain_words).replace('j', 'i').replace('v', 'u')
make, H, owner, toks = G['build'](plain)
pls = make(True, True, seed=rr.randrange(10 ** 9))
lines = [' '.join(t) for p in pls for t in p] 
paras = ['\n'.join(' '.join(t) for t in p) for p in pls]
salt = secrets.token_hex(16)
commit = hashlib.sha256((salt + '\n' + ' '.join(plain_words)).encode('utf-8')).hexdigest()
ct = '\n\n'.join(paras)
open(os.path.join(OUT, 'challenge_ciphertext.txt'), 'w').write(
    '# Voynich-style challenge ciphertext (hand cipher of chapter 15). Paragraphs are separated by blank lines.\n'
    f'# Plaintext: 1,000 consecutive words of a public-domain Latin text written before 1600, letters only, j->i, v->u.\n'
    f'# Commitment: SHA-256(salt + "\\n" + plaintext words joined by single spaces) = {commit}\n\n' + ct + '\n')
json.dump({'salt': salt, 'plaintext_words': ' '.join(plain_words), 'source': '%s, words %d-%d' % (os.path.basename(SECRET), start, start + 1000),
           'commitment': commit, 'homophones': {t: ws for t, ws in H.items()}}, open(os.path.join(PRIV, 'challenge_answer_PRIVATE.json'), 'w'), ensure_ascii=False, indent=1)
toks_ct = [w for p in pls for t in p for w in t]
json.dump({'commitment': commit, 'cipher_words': len(toks_ct), 'lines': len(lines), 'paragraphs': len(pls), 'plain_letters': len(plain),
           'first_lines': lines[:3]}, open(os.path.join(OUT, 'challenge.json'), 'w'), indent=1)
print(commit, len(toks_ct), len(lines), len(pls), lines[:2])
