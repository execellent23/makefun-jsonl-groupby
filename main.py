import os
import re
import sys

# Only status exactly "ok" counts; the amount is exact decimal text.
_pat = re.compile(rb'\{"category":"([^"]+)","status":"ok","amount":([0-9]+(?:\.[0-9]{1,2})?)\}')


def _read():
    # Grading runs read /input/<id>.in; local checks pipe stdin instead.
    in_dir = '/input'
    try:
        files = sorted(f for f in os.listdir(in_dir) if f.endswith('.in'))
    except OSError:
        files = []
    if files:
        name = files[0]
        stem = name[:-3]
        with open(os.path.join(in_dir, name), 'rb') as fh:
            payload = fh.read()
        return payload, stem
    return sys.stdin.buffer.read(), None


def _write(data, stem):
    # Mirror the input mode: file out under /output, else stdout.
    if stem is None:
        sys.stdout.buffer.write(data)
        return
    out_dir = '/output'
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, stem + '.out')
    with open(path, 'wb') as fh:
        fh.write(data)


def _amount_cents(text):
    # Exact decimal text to whole cents; no floats anywhere.
    dot = text.find(b'.')
    if dot < 0:
        return int(text) * 100
    whole = int(text[:dot])
    frac = text[dot + 1:]
    if len(frac) == 1:
        return whole * 100 + int(frac) * 10
    return whole * 100 + int(frac)


def main():
    data, stem = _read()
    counts = {}
    cents = {}
    for match in _pat.finditer(data):
        category = match.group(1)
        cents_value = _amount_cents(match.group(2))
        if category in counts:
            counts[category] += 1
            cents[category] += cents_value
        else:
            counts[category] = 1
            cents[category] = cents_value
    lines = []
    for category in sorted(counts):
        total_cents = cents[category]
        dollars = str(total_cents // 100).encode()
        remainder = total_cents % 100
        if remainder < 10:
            remainder_text = b'0' + str(remainder).encode()
        else:
            remainder_text = str(remainder).encode()
        row = category + b' ' + str(counts[category]).encode() + b' ' + dollars + b'.' + remainder_text
        lines.append(row)
    body = b'\n'.join(lines)
    if lines:
        body += b'\n'
    _write(body, stem)


if __name__ == '__main__':
    main()
