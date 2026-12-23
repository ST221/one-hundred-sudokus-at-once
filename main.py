# Sudoku in batches: every puzzle of the file at once, in one integer.
# A lane of 736 bits is one state of one puzzle: bit 81 * digit + cell says that the digit may still
# stand in the cell. half(), single() and clear() work on all lanes together. Three cells in line (a triple) are looked at
# first; from triples it finds the digits with one place left in a row, column or box, the cells with
# one digit left, and the triples that hold all places of a digit in their line or box, and clears
# what these rule out. A lane that stands still is split in two on a cell with two digits left; a
# lane where a digit or a cell has nothing left is dropped.
import os

W = 736
B9 = 1 | 1 << 9 | 1 << 18
CELLS = (1 << 81) - 1


def half(x, s, i, j, k, tri, row, box, line, block, start):
    """Half a round for all lanes, along the rows or along the columns.

    s: places known to be right. i, j, k: from cell to cell in a triple, from triple to triple in a
    line, and in a box; tri, row and box repeat a bit over these; line, block, start: first cells of
    lines, boxes and triples. Returns the new x and s, and the groups with nothing left.
    """
    a = x >> i
    b = x >> 2 * i
    o = x | a
    two = x & a | o & b
    t = (o | b) & start
    # triples that hold every place of their digit in the line, in the box
    a = t >> j
    b = t >> 2 * j
    o = t | a
    q = (o | b) & line
    dead = q ^ line
    inline = (q ^ q & (t & a | o & b)) * row & t
    a = t >> k
    b = t >> 2 * k
    o = t | a
    q = (o | b) & block
    dead |= q ^ block
    inbox = (q ^ q & (t & a | o & b)) * box & t
    a = inline | inbox
    s |= (a ^ a & two) * tri & x
    # what s and these triples rule out goes
    t = (s | s >> i | s >> 2 * i) & start
    p = inbox | t
    f = ((p | p >> j | p >> 2 * j) & line) * row
    g = f ^ f & p | t
    p = inline | t
    f = ((p | p >> k | p >> 2 * k) & block) * box
    g = (g | f ^ f & p) * tri & x
    return x ^ g ^ g & s, s, dead


def single(x):
    """The cells with one digit left, those with none, those with a choice."""
    a = x >> 81
    b = x >> 162
    o = x | a
    two = x & a | o & b
    t = (o | b) & d3
    a = t >> 243
    b = t >> 486
    o = t | a
    q = (o | b) & cells
    w = t & a | o & b
    f = q ^ q & w
    f = (f | f << 243 | f << 486) & t
    f ^= f & two
    return (f | f << 81 | f << 162) & x, q ^ cells, two & d3 | q & w


def clear(x, s):
    """Nothing else can stand where s stands."""
    f = (s | s >> 81 | s >> 162) & d3
    f = (f | f >> 243 | f >> 486) & cells
    f |= f << 243 | f << 486
    return x & (f | f << 81 | f << 162) ^ x | s


def tally(x, i, j, start, first):
    """Which groups of nine hold at least one, two, three: i, j from place to place and triple to triple."""
    a = x >> i
    b = x >> 2 * i
    o = x | a
    q = x & a
    t = (o | b) & start
    p = (q | o & b) & start
    q = q & b & start
    a = t >> j
    b = t >> 2 * j
    o = t | a
    two = t & a | o & b
    p |= p >> j | p >> 2 * j
    return (o | b) & first, (p | two) & first, (q | q >> j | q >> 2 * j | t & a & b | p & two) & first


def flags(x):
    """One byte a lane: 0 where the lane is 0."""
    return ((x + low) & top).to_bytes(92 * n, 'little')[91::92]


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
        br, bc, bb, cells, h3, v3, d3, low, top, _ = [z & full for z in big]
        across = 1, 3, 9, 7, 73, B9, br, bb, h3
        down = 9, 27, 1, B9, band, 7, bc, bb, v3
    s, dead, more = single(x)
    y, s, a = half(x, s, *across)
    y, s, b = half(y, s, *down)
    y = clear(y, s)
    dead |= a | b
    # one byte a lane, 0 where it stands still: with few of those go on at once
    still = flags(x ^ y)
    if still.count(0) * 5 < n:
        x = y
        continue
    run = []
    names = []
    split = []
    who = []
    for state, i, a, b, c in zip(lanes(y, n), ids, flags(dead), still, flags(more)):
        if a or answers[i]:
            continue
        if b:
            run.append(state)
            names.append(i)
        elif not c:
            answers[i] = state
            left -= 1
        else:
            split.append(state)
            who.append(i)
    if split:
        # a cell with two digits left, best where neither has a third place in the row, else where one
        # has none, else any open cell; the first of these, and its lowest digit
        m = len(split)
        x = pack(split)
        full = (1 << W * m) - 1
        r, _, _, every, h, _, d, lows, tops, ones = [z & full for z in big[0:]]
        _, b, c = tally(x, 81, 243, d, every)
        c ^= b
        p, q, _ = tally(x ^ x & tally(x, 1, 3, h, r)[2] * 511, 81, 243, d, every)
        a = 0
        for z in q & c, p & c, c, b:
            a |= z & ((tops ^ (a + lows) & tops) >> 735) * CELLS
        a ^= a & (a | tops) - ones
        a = x & a * nine
        b = a ^ a & (a | tops) - ones
        run += lanes(x ^ a ^ b, m)
        names += who
        stack += zip(lanes(x ^ b, m), who)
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
