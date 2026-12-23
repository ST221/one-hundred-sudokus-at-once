# Sudoku in batches: every puzzle of the file at once, in one integer.
# A lane of 736 bits is one state of one puzzle: bit 81 * digit + cell says that the digit may still
# stand in the cell. step() works on all lanes together. Three cells in line (a triple) are looked at
# first; from triples it finds the digits with one place left in a row, column or box, the cells with
# one digit left, and the triples that hold all places of a digit in their line or box, and clears
# what these rule out. A lane that stands still is split in two on a cell with two digits left; a
# lane where a digit or a cell has nothing left is dropped.
import os

W = 736
B9 = 1 | 1 << 9 | 1 << 18
CELLS = (1 << 81) - 1


def step(x):
    """One round for all lanes: new x, groups with nothing left, cells with a choice."""
    a = x >> 1
    b = x >> 2
    o = x | a
    ht = x & a | o & b
    ho = (o | b) & h3
    a = x >> 9
    b = x >> 18
    o = x | a
    vt = x & a | o & b
    vo = (o | b) & v3
    a = x >> 81
    b = x >> 162
    o = x | a
    dt = x & a | o & b
    do = (o | b) & d3
    # er, eb: triples alone in their row, in their box; s: single places
    a = ho >> 3
    b = ho >> 6
    o = ho | a
    q = (o | b) & br
    dead = q ^ br
    er = (q ^ q & (ho & a | o & b)) * 73 & ho
    a = ho >> 9
    b = ho >> 18
    o = ho | a
    q = (o | b) & bb
    dead |= q ^ bb
    eb = (q ^ q & (ho & a | o & b)) * B9 & ho
    f = er | eb
    s = (f ^ f & ht) * 7
    a = vo >> 27
    b = vo >> 54
    o = vo | a
    q = (o | b) & bc
    dead |= q ^ bc
    f = q ^ q & (vo & a | o & b)
    ec = (f | f << 27 | f << 54) & vo
    a = vo >> 1
    b = vo >> 2
    o = vo | a
    q = (o | b) & bb
    ev = (q ^ q & (vo & a | o & b)) * 7 & vo
    f = ec | ev
    s |= (f ^ f & vt) * B9
    a = do >> 243
    b = do >> 486
    o = do | a
    q = (o | b) & bd
    dead |= q ^ bd
    w = do & a | o & b
    f = q ^ q & w
    f = (f | f << 243 | f << 486) & do
    f ^= f & dt
    s = (s | f | f << 81 | f << 162) & x
    hs = (s | s >> 1 | s >> 2) & h3
    vs = (s | s >> 9 | s >> 18) & v3
    ds = (s | s >> 81 | s >> 162) & d3
    # k: what goes
    p = eb | hs
    f = ((p | p >> 3 | p >> 6) & br) * 73
    k = f ^ f & p | hs
    p = er | hs
    f = ((p | p >> 9 | p >> 18) & bb) * B9
    k = (k | f ^ f & p) * 7
    p = ev | vs
    f = (p | p >> 27 | p >> 54) & bc
    f |= f << 27 | f << 54
    g = f ^ f & p | vs
    p = ec | vs
    f = ((p | p >> 1 | p >> 2) & bb) * 7
    k |= (g | f ^ f & p) * B9
    f = (ds | ds >> 243 | ds >> 486) & bd
    f |= f << 243 | f << 486
    k = (k | f | f << 81 | f << 162) & x
    return x ^ k ^ k & s, dead, dt & d3 | q & w


def lanes(x, n):
    x = x.to_bytes(92 * n, 'little')
    return [x[i:i + 92] for i in range(0, 92 * n, 92)]


def pack(parts):
    return int.from_bytes(b''.join(parts), 'little')


name = os.listdir('/input')[0]
count, text = open('/input/' + name, 'rb', 0).read().split(b'\n', 1)
left = total = int(count)
# the constants of all lanes there can be, cut to the lanes in use by a mask
RUN = 40  # lanes to keep busy
most = max(total, RUN)
line = CELLS // 511  # the first cell of each row
nine = ((1 << 729) - 1) // CELLS
band = 1 | 1 << 27 | 1 << 54
big = [pack([z.to_bytes(92, 'little')] * most) for z in (
    line * nine, 511 * nine, 73 * band * nine, CELLS, line * 73 * nine, 511 * band * nine,
    CELLS * (1 | 1 << 243 | 1 << 486), (1 << 735) - 1, 1 << 735, 1)]

# read: one binary number for each digit, 88 bits a puzzle
text = text.replace(b'\n', b'\n' * 7)[::-1]
gap = bytes(81)
x = 0
for d in range(9):
    z = int(text.translate(bytes.maketrans(b'0123456789\n', b'1' + b'0' * d + b'1' + b'0' * (9 - d))), 2).to_bytes(11 * total, 'little')
    x |= pack([gap.join([z[i:i + 11] for i in range(0, 11 * total, 11)])]) << 81 * d

ids = list(range(total))
answers = [None] * total
stack = []
size = 0
while left:
    n = len(ids)
    if n != size:
        size = n
        full = (1 << W * n) - 1
        br, bc, bb, bd, h3, v3, d3, low, top, _ = [z & full for z in big]
    x = step(x)[0]
    y, dead, more = step(x)
    run = []
    names = []
    split = []
    who = []
    for state, i, a, b, c in zip(lanes(y, n), ids, *[((z + low) & top).to_bytes(92 * n, 'little')[91::92] for z in (dead, x ^ y, more)]):
        if a or answers[i]:
            continue
        if not c:
            answers[i] = state
            left -= 1
        elif b:
            run.append(state)
            names.append(i)
        else:
            split.append(state)
            who.append(i)
    if split:
        # the first cell with two digits left (or any open cell), and its lowest digit
        n = len(split)
        x = pack(split)
        full = (1 << W * n) - 1
        cells, lows, tops, ones = [z & full for z in (big[3], *big[7:])]
        a = b = c = 0
        for d in range(9):
            z = x >> 81 * d & cells
            c |= b & z
            b |= a & z
            a |= z
        a = b ^ c
        a |= b & (tops ^ (a + lows) & tops) // (1 << 735) * CELLS
        a ^= a & (a | tops) - ones
        a = x & a * nine
        b = a ^ a & (a | tops) - ones
        run += lanes(x ^ a ^ b, n)
        names += who
        stack += zip(lanes(x ^ b, n), who)
    while stack and len(run) < RUN:
        state, i = stack.pop()
        if not answers[i]:
            run.append(state)
            names.append(i)
    ids = names
    x = pack(run)

# write: each of the four bits of the digits as a binary number, read as a hexadecimal one
x = pack(answers)
cells = big[3]
digits = 0
for k in 1, 2, 4, 8:
    a = 0
    for d in range(9):
        if d + 1 & k:
            a |= x >> 81 * d & cells
    a = a.to_bytes(92 * total, 'little')
    digits += k * int(bin(pack([a[i:i + 11] for i in range(0, 92 * total, 92)]))[2:], 16)
text = ('%0*x' % (88 * total, digits))[::-1]
open('/output/' + name[:-3] + '.out', 'w').write('\n'.join([text[i:i + 81] for i in range(0, 88 * total, 88)]) + '\n')
os._exit(0)
