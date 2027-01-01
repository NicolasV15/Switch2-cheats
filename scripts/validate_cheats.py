#!/usr/bin/env python3
"""Static validator for Switch2-cheats Atmosphère cheat files.

Checks:
- Pure UTF-8 text, valid Atmosphère section syntax ([Name] / {Master})
- Every instruction line consists of 8-digit hex words
- Every instruction opcode and word length conforms to Atmosphère dmnt cheat VM
- Balanced conditional stack (1/8/C0 ... [single 21] ... 20) — rejects duplicate ELSE and unmatched blocks
- Balanced loop stack (30 ... 31) — rejects nested reuse of the same loop register and unclosed loops
- No section exceeds 1024 words (Atmosphère / MNG CHEAT_MAX_WORDS)
- Tracks loaded registers (mirroring MNG cheats.c classify()) so static main writes using any
  unloaded register (not only R0) are checked against --max-image and --max-rx branch targets
"""
import argparse
import re
import sys
from pathlib import Path

HEX8 = re.compile(r'^[0-9A-Fa-f]{8}$')
CHEAT_MAX_WORDS = 0x400


def nib(x, i):
    return (x >> (28 - 4 * i)) & 0xF


def insn_len(w, i):
    n = len(w)
    if i >= n:
        return 0
    x = w[i]
    op, t = nib(x, 0), nib(x, 1)
    if op in (0x0, 0x1):
        length = 4 if t == 8 else 3
    elif op == 0x2:
        length = 1
    elif op == 0x3:
        length = 2 if t == 0 else 1
    elif op in (0x4, 0x6):
        length = 3
    elif op in (0x5, 0x7):
        length = 2
    elif op in (0x8, 0xF):
        length = 1
    elif op == 0x9:
        length = (3 if t == 8 else 2) if nib(x, 5) else 1
    elif op == 0xA:
        o = nib(x, 5)
        length = 2 if o in (2, 4, 5) else 1
    elif op == 0xC:
        if t != 0:
            length = 1
        else:
            k = nib(x, 5)
            if k in (0, 2):
                length = 2
            elif k in (1, 3, 5):
                length = 1
            elif k == 4:
                length = 3 if nib(x, 2) == 8 else 2
            else:
                return 0
    else:
        return 0
    return length if i + length <= n else 0


def validate_file(path: Path, max_rx=None, max_image=None):
    text = path.read_text(encoding='utf-8')
    sections = []
    cur_name, cur_words = None, []
    errors = []

    for lineno, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s:
            continue
        if (s.startswith('[') and s.endswith(']')) or (s.startswith('{') and s.endswith('}')):
            if cur_name is not None:
                sections.append((cur_name, cur_words))
            cur_name, cur_words = s[1:-1], []
            continue
        if cur_name is None:
            errors.append(f'{path}:{lineno}: words before first section')
            continue
        for tok in s.split():
            if not HEX8.match(tok):
                errors.append(f'{path}:{lineno}: invalid 8-hex word {tok!r}')
            else:
                cur_words.append(int(tok, 16))
    if cur_name is not None:
        sections.append((cur_name, cur_words))

    active = 0
    for name, w in sections:
        if len(w) > CHEAT_MAX_WORDS:
            errors.append(f'{path}: [{name}] exceeds {CHEAT_MAX_WORDS} words ({len(w)})')
        # Heading sections (empty or only 20000000 / 20000001 group delimiters)
        if all((x >> 28) == 2 for x in w):
            continue
        active += 1
        i = 0
        cond_stack = []  # list of bool: whether current conditional frame has already seen 21000000 (ELSE)
        loop_stack = []  # active loop registers
        loaded = set()   # registers written so far (mirrors MNG cheats.c classify())
        while i < len(w):
            l = insn_len(w, i)
            if not l:
                errors.append(f'{path}: [{name}] malformed instruction {w[i]:08X} at word {i}')
                break
            x = w[i]
            op, t, r = nib(x, 0), nib(x, 1), nib(x, 3)
            if op in (0x1, 0x8) or (op == 0xC and t == 0):
                cond_stack.append(False)
            elif op == 0x2:
                if t == 0:
                    if not cond_stack:
                        errors.append(f'{path}: [{name}] unmatched 20000000 at word {i}')
                    else:
                        cond_stack.pop()
                elif t == 1:
                    if not cond_stack:
                        errors.append(f'{path}: [{name}] 21000000 outside conditional at word {i}')
                    elif cond_stack[-1]:
                        errors.append(f'{path}: [{name}] duplicate 21000000 (ELSE) at word {i}')
                    else:
                        cond_stack[-1] = True
                else:
                    errors.append(f'{path}: [{name}] unknown type-2 subtype {x:08X}')
            elif op == 0x3:
                if t == 0:
                    if r in loop_stack:
                        errors.append(f'{path}: [{name}] duplicate loop start for active reg {r} at word {i}')
                    else:
                        loop_stack.append(r)
                    loaded.add(r)
                else:
                    if not loop_stack or r not in loop_stack:
                        errors.append(f'{path}: [{name}] loop end without start for reg {r} at word {i}')
                    elif loop_stack[-1] != r:
                        errors.append(f'{path}: [{name}] improperly nested loop end for reg {r} (expected {loop_stack[-1]}) at word {i}')
                    else:
                        loop_stack.pop()
            elif op in (0x4, 0x5, 0x7, 0x9):
                loaded.add(r)
            elif op == 0xC and t != 0:
                loaded.update(range(16))  # conservative: restored from saved regs
            elif op == 0x0 and nib(x, 2) == 0 and r not in loaded:
                off = ((x & 0xFF) << 32) | w[i + 1]
                if max_image is not None and off + t > max_image:
                    errors.append(f'{path}: [{name}] write {off:#x}+{t} past image {max_image:#x}')
                if max_rx is not None and t >= 4 and (off & 3) == 0 and off < max_rx:
                    val = (w[i + 2] << 32 | w[i + 3]) if t == 8 else w[i + 2]
                    for j in range(t // 4):
                        word = (val >> (32 * j)) & 0xFFFFFFFF
                        if (word & 0x7C000000) == 0x14000000:
                            imm = word & 0x03FFFFFF
                            if imm & 0x02000000:
                                imm -= 0x04000000
                            dest = off + 4 * j + imm * 4
                            if dest < 0 or dest >= max_rx:
                                errors.append(f'{path}: [{name}] branch at {off+4*j:#x} leaves main_rx -> {dest:#x}')
            i += l
        if cond_stack:
            errors.append(f'{path}: [{name}] unbalanced conditionals (depth={len(cond_stack)})')
        if loop_stack:
            errors.append(f'{path}: [{name}] unclosed loops: {loop_stack}')

    return len(sections), active, errors


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('files', nargs='*', type=Path)
    ap.add_argument('--max-rx', type=lambda s: int(s, 0), default=None)
    ap.add_argument('--max-image', type=lambda s: int(s, 0), default=None)
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    files = args.files or sorted((root / 'cheats').rglob('*.txt'))
    if not files:
        print('No cheat files found.', file=sys.stderr)
        return 1
    total_err = 0
    for f in files:
        secs, active, errs = validate_file(f, max_rx=args.max_rx, max_image=args.max_image)
        if errs:
            for e in errs:
                print('FAIL:', e, file=sys.stderr)
            total_err += len(errs)
        else:
            print(f'OK: {f.relative_to(root) if f.is_relative_to(root) else f} ({secs} sections, {active} cheats)')
    return 1 if total_err else 0


if __name__ == '__main__':
    sys.exit(main())
