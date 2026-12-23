# Sudoku in batches: every puzzle of the file at once, in nine integers.
# X[3 * i + j] holds cell (i, j) of every box: ten bits a cell (nine digits, one spare), three boxes
# of a band in 32 bits, three bands in a lane of 96 bits, one lane for each state of a puzzle.
# A round rules out digits by rows, by columns, then in boxes. When a quarter of the lanes stand still,
# finished and impossible lanes go, and lanes that stand still are split in two on one cell.
import os
from _codecs import charmap_build, charmap_decode, charmap_encode

num = int.from_bytes


def lock(s, first, a, b, c, d, e, f, g, h, i):
    """s: from box to box along the lines; first: the first of these boxes; a to i: cells line by line.
    Gives for each line the digits that may stay in each box and those that must be there."""
    m = 1 | 1 << s | 1 << 2 * s
    p = []
    for x in a | b | c, d | e | f, g | h | i:
        # digits with one box left in the line
        y = x >> s
        z = x >> 2 * s
        p += x, ((x ^ y ^ z ^ x & y & z) & first) * m & x
    a, p, b, q, c, r = p
    p, q, r = q | r, p | r, p | q
    a = (a | p) ^ p
    b = (b | q) ^ q
    c = (c | r) ^ r
    for x, y in (a, b | c), (b, a | c), (c, a | b):
        # digits with one line left in the box: no other box of the line may have them
        p = (x | y) ^ y
        y = ((p | p >> s | p >> 2 * s) & first) * m
        yield (x | y) ^ y | p, p


def gather(parts):
    """The nine integers, one after the other in bytes, put together from pieces of others."""
    return b''.join([b[p + o * z:q + o * z] for o in range(9) for b, p, q, z in parts])


def main():
    name = os.listdir('/input')[0]
    total, data = open('/input/' + name, 'rb', 0).read().split(b'\n', 1)
    left = total = int(total)
    # a digit is one bit, an empty cell all nine
    code = '\0' + '\ufffe' * 47 + '\u01ff\1\2\4\10\20\40\100\200\u0100'
    data = charmap_decode(data.replace(b'\n', b''), 'strict', code)[0]
    places = [i + j for i in (0, 9, 18) for j in (0, 1, 2)]
    w = 0
    for t in 6, 3, 0:
        w = w << 10 | num(''.join([data[i + t::27] for i in places]).encode('utf-32-le'), 'little')
    # a part: bytes, from, to, length of each of the nine integers in them
    parts = [(w.to_bytes(108 * total, 'little'), 0, 12 * total, 12 * total)]
    ids = range(total)
    answers = [None] * total
    stack = []
    n = 0
    while left:
        if n != len(ids):
            n = len(ids)
            Z = 12 * n
            L, top, rows, cols = [num(z * n, 'little') for z in (
                b'\1\4\x10\0' * 3, bytes(11) + b'\x80', b'\xff\1\0\0' * 3, b'\xff\xfd\xf7\x1f' + bytes(8))]
            low = top - (top >> 95)
            F = L * 511
            G = L << 9
        w = gather(parts)
        X = [num(w[i:i + Z], 'little') for i in range(0, 9 * Z, Z)]
        while 1:
            a, b, c, d, e, f, g, h, i = X
            (r, u), (s, v), (t, w) = lock(10, rows, *X)
            a &= r
            b &= r
            c &= r
            d &= s
            e &= s
            f &= s
            g &= t
            h &= t
            i &= t
            q = [*lock(32, cols, a, d, g, b, e, h, c, f, i)]
            it = iter((a, b, c, d, e, f, g, h, i))
            S = 0
            Y = []
            for s in u, v, w:
                for k, l in q:
                    j = next(it) & k
                    # a digit that must be in this row and this column of the box takes the cell
                    k = j & l & s
                    j = j & ((k + F & G) >> 9) + F | k
                    # k: the cell if it has one digit, else nothing
                    k = j & (((j + F & j) + F & G) >> 9) + F
                    S |= k
                    Y.append((j, k))
            it = X
            X = [(j | S) ^ S | k for j, k in Y]
            t = 0
            for j, k in zip(X, it):
                t |= j ^ k
            t = (t & low) + low & top
            if t.bit_count() * 4 <= n * 3:
                break
        # t, dead, some: lanes that still move, that lack something, that have an open cell
        dead = 0
        for s, y, w in (10, rows, X), (32, cols, X[::3] + X[1::3] + X[2::3]):
            for k in 0, 3, 6:
                x = w[k] | w[k + 1] | w[k + 2]
                x |= x >> s | x >> 2 * s
                dead |= (x | y) ^ x
        E = T = S = 0
        for x in X:
            S |= x
            y = x + F
            dead |= y & G ^ G
            x &= y
            y = x + F
            E = E >> 1 | y & G
            T = T >> 1 | (y ^ (x & y) + F) & G
        dead |= S ^ F
        dead = (dead & low) + low & top
        some = E + low & top
        z = (some | dead | t) ^ (dead | t)
        flags = [x.to_bytes(Z, 'little')[11::12] + b'1' for x in (dead, some, z)]
        # where to split: a cell with two digits left, else any open one; M gets its lowest digit, N the rest
        t = T + low & top
        t -= t >> 95
        E = ((E | t) ^ t | T) & z - (z >> 95)
        E ^= E & (E | top) - (top >> 95)
        M = N = b''
        for x in X:
            E >>= 1
            y = x & (E & L) * 511
            x ^= y & y + F
            M += x.to_bytes(Z, 'little')
            N += (x ^ y).to_bytes(Z, 'little')
        parts = []
        run = []
        l = o = 0
        for a, b, c, k in zip(*flags, [*ids, 0]):
            if a or answers[k] or not b:
                if o < l:
                    parts.append((M, o, l, Z))
                o = l + 12
                if not a and not answers[k]:
                    answers[k] = M, l, o, Z
                    left -= 1
            else:
                run.append(k)
                if c:
                    stack.append((N, l, l + 12, Z, k))
            l += 12
        while stack and len(run) < 70:
            *a, k = stack.pop()
            if not answers[k]:
                parts.append(a)
                run.append(k)
        ids = run

    # write: back from one bit to a digit, cell by cell of a box
    x = num(gather(answers), 'little')
    n = 3 * total
    out = bytearray(27 * n)
    for t in 0, 3, 6:
        w = (x & num(b'\xff\3\0\0' * (9 * n), 'little')).to_bytes(36 * n, 'little').decode('utf-32-le')
        w = charmap_encode(w, 'strict', charmap_build(code))[0]
        x >>= 10
        k = 0
        for i in places:
            out[i + t::27] = w[k:k + n]
            k += n
    open('/output/' + name[:-3] + '.out', 'wb').write(b'\n'.join([out[i:i + 81] for i in range(0, 27 * n, 81)]) + b'\n')
    os._exit(0)


main()
