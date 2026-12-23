# Sudoku in batches: every puzzle of the file at once, in one integer.
# A lane of 736 bits is one state of one puzzle: bit 81 * digit + cell says that the digit may still
# stand in the cell. half(), single() and clear() work on all lanes together. Three cells in line (a
# triple) are looked at first; from triples they find the digits with one place left in a row, column
# or box, the cells with one digit left, and the triples that hold all places of a digit in their line
# or box, and clear what these rule out. A lane that stands still is split in two on a cell with two
# digits left; a lane where a digit or a cell has nothing left is dropped.
# On long integers | and ^ cost a third of &, and a shift or a product twice as much as &.
import os

W = 736
B9 = 1 | 1 << 9 | 1 << 18
CELLS = (1 << 81) - 1


def count(x, k):
    """At least one, at least two of x and its neighbours k and 2 * k places up."""
    a = x >> k
    b = x >> 2 * k
    return x | a | b, (x ^ a) & (x ^ b) ^ x


def fold(x, k):
    return x | x >> k | x >> 2 * k


def spread(x, k):
    return x | x << k | x << 2 * k


def half(x, s, i, j, k, tri, row, box, line, block, start):
    """Half a round for all lanes, along the rows or along the columns.

    s: places known to be right. i, j, k: from cell to cell in a triple, from triple to triple in a
    line, and in a box; tri, row and box repeat a bit over these; line, block, start: first cells of
    lines, boxes and triples. Returns the new x and s, and the groups with nothing left.
    """
    t, two = count(x, i)
    t &= start
    # triples that hold every place of their digit in the line, in the box
    q, w = count(t, j)
    q &= line
    dead = q ^ line
    inline = (q ^ q & w) * row & t
    q, w = count(t, k)
    q &= block
    dead |= q ^ block
    inbox = (q ^ q & w) * box & t
    a = inline | inbox
    s |= (a ^ a & two) * tri & x
    # what s and these triples rule out goes
    t = fold(s, i) & start
    p = inbox | t
    f = (fold(p, j) & line) * row
    g = f ^ f & p | t
    p = inline | t
    f = (fold(p, k) & block) * box
    return x ^ x & (g | f ^ f & p) * tri | s, s, dead


def single(x):
    """The cells with one digit left, those with none, those with a choice."""
    t, two = count(x, 81)
    t &= d3
    q, w = count(t, 243)
    q &= cells
    w &= q
    f = spread(q ^ w, 243) & t
    return spread(f ^ f & two, 81) & x, q ^ cells, two & d3 | w


def clear(x, s):
    """Nothing else can stand where s stands."""
    return x ^ x & spread(spread(fold(fold(s, 81) & d3, 243) & cells, 243), 81) | s


def tally(x, i, j, start, first):
    """Which groups of nine hold at least one, two, three: i, j from place to place and triple to triple."""
    t, p = count(x, i)
    t &= start
    any1, two = count(t, j)
    p = fold(p & start, j)
    return any1 & first, (p | two) & first, (fold(x & x >> i & x >> 2 * i & start, j) | t & t >> j & t >> 2 * j | p & two) & first


def flags(x):
    """One byte a lane: 0 where the lane is 0."""
    return ((x + low) & top).to_bytes(92 * n, 'little')[91::92]


def lanes(x):
    x = x.to_bytes(92 * n, 'little')
    return [x[i:i + 92] for i in range(0, 92 * n, 92)]


def pack(parts):
    return int.from_bytes(b''.join(parts), 'little')


def cut():
    """The constants for n lanes."""
    full = (1 << W * n) - 1
    return [z & full for z in big]


name = os.listdir('/input')[0]
total, text = open('/input/' + name, 'rb', 0).read().split(b'\n', 1)
left = total = int(total)
RUN = 40  # lanes to keep busy
line = CELLS // 511  # the first cell of each row
nine = ((1 << 729) - 1) // CELLS
band = 1 | 1 << 27 | 1 << 54
big = [pack([z.to_bytes(92, 'little')] * max(total, RUN)) for z in (
    line * nine, 511 * nine, 73 * band * nine, CELLS, line * 73 * nine, 511 * band * nine,
    CELLS * (1 | 1 << 243 | 1 << 486), (1 << 735) - 1, 1 << 735, 1)]

# read: one binary number for each digit, 88 bits a puzzle
text = text.replace(b'\n', b'\n' * 7)[::-1]
x = 0
for d in range(9):
    z = int(text.translate(bytes.maketrans(b'0123456789\n', b'1' + b'0' * d + b'1' + b'0' * (9 - d))), 2).to_bytes(11 * total, 'little')
    x |= pack([bytes(81).join([z[i:i + 11] for i in range(0, 11 * total, 11)])]) << 81 * d

ids = range(total)
answers = [None] * total
stack = []
while left:
    n = len(ids)
    br, bc, bb, cells, h3, v3, d3, low, top, ones = cut()
    while 1:
        s, dead, more = single(x)
        y, s, a = half(x, s, 1, 3, 9, 7, 73, B9, br, bb, h3)
        y, s, b = half(y, s, 9, 27, 1, B9, band, 7, bc, bb, v3)
        y = clear(y, s)
        # one byte a lane, 0 where it stands still: with few of those go on at once
        still = flags(x ^ y)
        if still.count(0) * 5 >= n:
            break
        x = y
    run = []
    split = []
    for lane, a, b, c in zip(zip(lanes(y), ids), flags(dead | a | b), still, flags(more)):
        state, i = lane
        if a or answers[i]:
            continue
        if b:
            run.append(lane)
        elif c:
            split.append(lane)
        else:
            answers[i] = state
            left -= 1
    if split:
        # a cell with two digits left, best where neither has a third place in the row, else where one
        # has none, else any open cell; the first of these, and its lowest digit
        n = len(split)
        states, ids = zip(*split)
        x = pack(states)
        br, _, _, cells, h3, _, d3, low, top, ones = cut()
        _, b, c = tally(x, 81, 243, d3, cells)
        c ^= b
        p, q, _ = tally(x ^ x & tally(x, 1, 3, h3, br)[2] * 511, 81, 243, d3, cells)
        a = 0
        for z in q & c, p & c, c, b:
            a |= z & ((top ^ (a + low) & top) >> 735) * CELLS
        a ^= a & (a | top) - ones
        a = x & a * nine
        b = a ^ a & (a | top) - ones
        run += zip(lanes(x ^ a ^ b), ids)
        stack += zip(lanes(x ^ b), ids)
    while stack and len(run) < RUN:
        lane = stack.pop()
        if not answers[lane[1]]:
            run.append(lane)
    x = pack([state for state, _ in run])
    ids = [i for _, i in run]

# write: each of the four bits of the digits as a binary number, read as a hexadecimal one
x = pack(answers)
digits = 0
for k in 1, 2, 4, 8:
    a = 0
    for d in range(9):
        if d + 1 & k:
            a |= x >> 81 * d & big[3]
    a = a.to_bytes(92 * total, 'little')
    digits += k * int(bin(pack([a[i:i + 11] for i in range(0, 92 * total, 92)]))[2:], 16)
text = ('%0*x' % (88 * total, digits))[::-1]
open('/output/' + name[:-3] + '.out', 'w').write('\n'.join([text[i:i + 81] for i in range(0, 88 * total, 88)]) + '\n')
os._exit(0)
