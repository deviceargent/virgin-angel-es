"""Headless build: finalize batches, merge, audit, patch the image.

This performs no emulator run.  It stops before touching the image if any
mechanical check fails, and it never overwrites a previous good build: the
output name is explicit (`--out`, default output/test/VA_es_full.hdi).

Usage:
    python tools/build_full.py                       # all batches -> VA_es_full
    python tools/build_full.py --out output/test/VA_es_full.hdi
    python tools/build_full.py --skip-prologue
    python tools/build_full.py --finalize-only
"""
import argparse
import hashlib
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
TOOLS = os.path.join(ROOT, 'tools')
WORK = os.path.join(ROOT, 'work')
TEST = os.path.join(ROOT, 'output', 'test')
ALL_JSON = os.path.join(WORK, 'es_blocks_all.json')


def run(name, argv, log=None, check=True):
    print('\n== %s' % name)
    print('   %s' % ' '.join(argv))
    proc = subprocess.run(argv, cwd=ROOT, text=True, encoding='utf-8',
                          errors='replace', capture_output=True)
    out = proc.stdout or ''
    err = proc.stderr or ''
    if log:
        with open(log, 'w', encoding='utf-8') as fh:
            fh.write(out)
            fh.write(err)
    tail = [l for l in out.splitlines() if l.strip()][-12:]
    for line in tail:
        print('   ' + line)
    if proc.returncode and check:
        print(err[-2000:])
        raise SystemExit('%s failed with code %d' % (name, proc.returncode))
    return proc


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest().upper()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(TEST, 'VA_es_full.hdi'))
    ap.add_argument('--skip-prologue', action='store_true')
    ap.add_argument('--finalize-only', action='store_true')
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    os.makedirs(TEST, exist_ok=True)

    run('repair mojibake', [PY, os.path.join(TOOLS, 'repair_mojibake.py'),
                            '--all'])
    run('finalize batches', [PY, os.path.join(TOOLS, 'finalize_batch.py'),
                             '--all', '--strict'])
    run('normalize terms', [PY, os.path.join(TOOLS, 'normalize_terms.py')])
    run('merge batches', [PY, os.path.join(TOOLS, 'merge_blocks.py')])
    run('audit corpus', [PY, os.path.join(TOOLS, 'audit_all.py')])
    run('preflight characters', [PY, os.path.join(TOOLS, 'preflight_chars.py')])
    if args.finalize_only:
        print('\nfinalize-only: stopping before the image build')
        return

    log = os.path.join(TEST, 'VA_es_full.build.log')
    run('build TXB image', [PY, os.path.join(TOOLS, 'import_txb.py'),
                            '--json', ALL_JSON, '--out', args.out], log=log)
    print('\nimage  %s' % args.out)
    print('sha256 %s' % sha(args.out))

    if not args.skip_prologue:
        base, ext = os.path.splitext(args.out)
        pro = base + '_prologo' + ext
        run('inject prologue', [PY, os.path.join(TOOLS, 'inject_prologue.py'),
                                '--base', args.out, '--out', pro])
        print('\nimage  %s' % pro)
        print('sha256 %s' % sha(pro))


if __name__ == '__main__':
    main()
