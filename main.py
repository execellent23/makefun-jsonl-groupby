import os
import re
import sys

# Only status exactly "ok" counts; the amount is exact decimal text.
_pat = re.compile(rb'\{"category":"([^"]+)","status":"ok","amount":([0-9]+(?:\.[0-9]{1,2})?)\}')


def _read():
    try:
        names = [n for n in os.listdir('/input') if n.endswith('.in')]
    except Exception:
        names = []
    if names:
        stem = os.path.splitext(names[0])[0]
        with open(os.path.join('/input', names[0]), 'rb') as fh:
            return fh.read(), stem
    return sys.stdin.buffer.read(), None


def _write(data, stem):
    if stem is not None:
        os.makedirs('/output', exist_ok=True)
        with open(os.path.join('/output', stem + '.out'), 'wb') as fh:
            fh.write(data)
    else:
        sys.stdout.buffer.write(data)


def main():
    data, stem = _read()
    counts = {}
    cents = {}
    for m in _pat.finditer(data):
        cat, amt = m.group(1), m.group(2)
        dot = amt.find(b'.')
        if dot < 0:
            c = int(amt) * 100
        else:
            frac = amt[dot + 1:]
            c = int(amt[:dot]) * 100 + int(frac) * (10 if len(frac) == 1 else 1)
        if cat in counts:
            counts[cat] += 1
            cents[cat] += c
        else:
            counts[cat] = 1
            cents[cat] = c
    out = []
    for cat in sorted(counts):
        total = cents[cat]
        out.append(cat + b' ' + str(counts[cat]).encode() + b' ' +
                   str(total // 100).encode() + b'.' +
                   (b'0' + str(total % 100).encode() if total % 100 < 10 else str(total % 100).encode()))
    _write(b'\n'.join(out) + (b'\n' if out else b''), stem)


if __name__ == '__main__':
    main()
