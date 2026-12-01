import os, json, http.client
from urllib.parse import urlparse

# Squares 0..63, r=sq//8, f=sq%8. Dark squares (r+f even) are the board.
# Directions: 0 NE +9, 1 NW +7, 2 SE -7, 3 SW -9. Black moves up (0,1), White down (2,3).
STEP = []
JUMP = []
for _q in range(64):
    _r, _f = _q // 8, _q % 8
    _st = []
    _jm = []
    for _d, (_dr, _df) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        _r2, _f2 = _r + _dr, _f + _df
        _st.append(_r2 * 8 + _f2 if 0 <= _r2 < 8 and 0 <= _f2 < 8 else -1)
        _r3, _f3 = _r + 2 * _dr, _f + 2 * _df
        _jm.append((_r2 * 8 + _f2, _r3 * 8 + _f3) if 0 <= _r3 < 8 and 0 <= _f3 < 8 else (-1, -1))
    STEP.append(tuple(_st))
    JUMP.append(tuple(_jm))

PM = tuple(3 * (q // 8) + (2 if 2 <= q % 8 <= 5 else 0) for q in range(64))
PK = tuple(10 - ((abs(2 * (q // 8) - 7) + abs(2 * (q % 8) - 7)) // 2) for q in range(64))
MATE = 100000
BUDGET = 30000
MAXD = 11
TT = {}
KILL = [[None, None] for _ in range(128)]
HIST = [0] * 4096
NODES = [0]


class Abort(Exception):
    pass


def bits(bb):
    while bb:
        l = bb & -bb
        yield l.bit_length() - 1
        bb ^= l


def jump_boards(P, side, king, sq, mid, land):
    bm, bk, wm, wk = P
    if side == 0:
        if (wm >> mid) & 1:
            wm ^= 1 << mid
        else:
            wk ^= 1 << mid
        if king:
            bk = (bk ^ (1 << sq)) | (1 << land)
        else:
            bm = (bm ^ (1 << sq)) | (1 << land)
    else:
        if (bm >> mid) & 1:
            bm ^= 1 << mid
        else:
            bk ^= 1 << mid
        if king:
            wk = (wk ^ (1 << sq)) | (1 << land)
        else:
            wm = (wm ^ (1 << sq)) | (1 << land)
    return (bm, bk, wm, wk)


def crown_boards(Q, side, land):
    bm, bk, wm, wk = Q
    if side == 0:
        return (bm ^ (1 << land), bk | (1 << land), wm, wk)
    return (bm, bk, wm ^ (1 << land), wk | (1 << land))


def dfs(P, side, king, sq, path, caps, out):
    bm, bk, wm, wk = P
    foe = (wm | wk) if side == 0 else (bm | bk)
    occ = bm | bk | wm | wk
    ds = (0, 1, 2, 3) if king else ((0, 1) if side == 0 else (2, 3))
    last = 7 if side == 0 else 0
    moved = False
    for d in ds:
        mid, land = JUMP[sq][d]
        if land >= 0 and ((foe >> mid) & 1) and not ((occ >> land) & 1):
            moved = True
            Q = jump_boards(P, side, king, sq, mid, land)
            if (not king) and (land // 8 == last):
                out.append((path + (land,), caps + (mid,), True, crown_boards(Q, side, land)))
            else:
                dfs(Q, side, king, land, path + (land,), caps + (mid,), out)
    if not moved and len(path) > 1:
        out.append((path, caps, False, P))


def gen(P, side):
    bm, bk, wm, wk = P
    if side == 0:
        mm, mk, fd, last = bm, bk, (0, 1), 7
    else:
        mm, mk, fd, last = wm, wk, (2, 3), 0
    occ = bm | bk | wm | wk
    caps = []
    for sq in bits(mm | mk):
        king = (mk >> sq) & 1
        dfs(P, side, king, sq, (sq,), (), caps)
    if caps:
        return caps
    out = []
    for sq in bits(mm | mk):
        king = (mk >> sq) & 1
        ds = (0, 1, 2, 3) if king else fd
        for d in ds:
            t = STEP[sq][d]
            if t >= 0 and not ((occ >> t) & 1):
                if king:
                    # quiet king step: move king bit
                    if side == 0:
                        Q = (bm, (bk ^ (1 << sq)) | (1 << t), wm, wk)
                    else:
                        Q = (bm, bk, wm, (wk ^ (1 << sq)) | (1 << t))
                    out.append(((sq, t), (), False, Q))
                elif t // 8 == last:
                    if side == 0:
                        Q = (bm ^ (1 << sq), bk | (1 << t), wm, wk)
                    else:
                        Q = (bm, bk, wm ^ (1 << sq), wk | (1 << t))
                    out.append(((sq, t), (), True, Q))
                else:
                    if side == 0:
                        Q = ((bm ^ (1 << sq)) | (1 << t), bk, wm, wk)
                    else:
                        Q = (bm, bk, (wm ^ (1 << sq)) | (1 << t), wk)
                    out.append(((sq, t), (), False, Q))
    return out


def ev(P, side):
    bm, bk, wm, wk = P
    s = 0
    n = 0
    for q in bits(bm):
        s += 100 + PM[q]
        n += 1
    for q in bits(bk):
        s += 130 + PK[q]
        n += 1
    for q in bits(wm):
        s -= 100 + PM[63 - q]
        n += 1
    for q in bits(wk):
        s -= 130 + PK[63 - q]
        n += 1
    s += s * (24 - n) // 48
    return s if side == 0 else -s


def order(moves, P, side, ply, tt_move):
    bm, bk, wm, wk = P
    fm = wm if side == 0 else bm
    fk = wk if side == 0 else bk

    def sc(mv):
        path, caps, crown, Q = mv
        s = 0
        if path == tt_move:
            s += 100000
        if caps:
            s += 1000
            for mid in caps:
                s += 130 if ((fk >> mid) & 1) else 100
        if crown:
            s += 500
        if KILL[ply][0] == path or KILL[ply][1] == path:
            s += 4000
        s += HIST[path[0] * 64 + path[-1]]
        return s

    moves.sort(key=sc, reverse=True)
    return moves


def search(P, side, d, a, b, ply):
    NODES[0] += 1
    if NODES[0] >= BUDGET:
        raise Abort
    bm, bk, wm, wk = P
    key = bm | (bk << 64) | (wm << 128) | (wk << 192) | (side << 256)
    ent = TT.get(key)
    tt_move = None
    if ent:
        tt_move = ent[3]
        if ent[0] >= d:
            if ent[2] == 0:
                return ent[1]
            if ent[2] == 1 and ent[1] >= b:
                return ent[1]
            if ent[2] == 2 and ent[1] <= a:
                return ent[1]
    moves = gen(P, side)
    if not moves:
        return -MATE + ply
    if d <= 0 and not moves[0][1]:
        return ev(P, side)
    order(moves, P, side, ply, tt_move)
    best = -MATE * 2
    bestmv = None
    ao = a
    for i, mv in enumerate(moves):
        path, caps, crown, Q = mv
        if i == 0:
            v = -search(Q, side ^ 1, d - 1, -b, -a, ply + 1)
        else:
            v = -search(Q, side ^ 1, d - 1, -a - 1, -a, ply + 1)
            if a < v < b:
                v = -search(Q, side ^ 1, d - 1, -b, -a, ply + 1)
        if v > best:
            best = v
            bestmv = path
        if v > a:
            a = v
        if a >= b:
            if not caps:
                if KILL[ply][0] != path:
                    KILL[ply][1] = KILL[ply][0]
                    KILL[ply][0] = path
                HIST[path[0] * 64 + path[-1]] += d * d
            break
    if best >= b:
        fl = 1
    elif best <= ao:
        fl = 2
    else:
        fl = 0
    if len(TT) > 250000:
        TT.clear()
    TT[key] = (d, best, fl, bestmv)
    return best


def root(P, side, d, prev):
    moves = gen(P, side)
    order(moves, P, side, 0, prev)
    a = -MATE * 2
    b = MATE * 2
    best = -MATE * 2
    bestmv = None
    for i, mv in enumerate(moves):
        path, caps, crown, Q = mv
        if i == 0:
            v = -search(Q, side ^ 1, d - 1, -b, -a, 1)
        else:
            v = -search(Q, side ^ 1, d - 1, -a - 1, -a, 1)
            if a < v < b:
                v = -search(Q, side ^ 1, d - 1, -b, -a, 1)
        if v > best:
            best = v
            bestmv = path
        if v > a:
            a = v
    return best, bestmv


def choose(P, side, legal):
    moves = gen(P, side)
    strs = [move_str(m[0]) for m in moves]
    if legal and set(strs) != set(legal):
        import sys
        print('GEN MISMATCH mine=%s env=%s' % (sorted(strs), sorted(legal)), file=sys.stderr)
        return legal[0]
    if len(moves) == 1:
        return strs[0]
    TT.clear()
    NODES[0] = 0
    best = moves[0][0]
    for d in range(1, MAXD + 1):
        try:
            v, mv = root(P, side, d, best)
            if mv is not None:
                best = mv
        except Abort:
            break
    return move_str(best)


def move_str(path):
    return ''.join(chr(97 + q % 8) + str(q // 8 + 1) for q in path)


def parse(pos):
    s32 = pos.split()[0]
    bm = bk = wm = wk = 0
    for i, ch in enumerate(s32):
        r = i // 4
        f = 2 * (i % 4) + (r & 1)
        q = r * 8 + f
        if ch == 'b':
            bm |= 1 << q
        elif ch == 'B':
            bk |= 1 << q
        elif ch == 'w':
            wm |= 1 << q
        elif ch == 'W':
            wk |= 1 << q
    side = 0 if pos.split()[1] == 'b' else 1
    return (bm, bk, wm, wk), side


def post(conn, path, obj):
    body = json.dumps(obj).encode()
    conn.request('POST', path, body, {'Content-Type': 'application/json'})
    r = conn.getresponse()
    data = r.read()
    return r.status, json.loads(data) if data else {}


def main():
    url = urlparse(os.environ['MAKEFUN_ENV_URL'])
    conn = http.client.HTTPConnection(url.hostname, url.port or 80, timeout=30)
    while True:
        try:
            st, g = post(conn, '/game', {})
        except Exception:
            conn = http.client.HTTPConnection(url.hostname, url.port or 80, timeout=30)
            st, g = post(conn, '/game', {})
        if g.get('status') == 'done':
            break
        while g.get('status') == 'your_move':
            P, side = parse(g['position'])
            mv = choose(P, side, g.get('legal_moves') or [])
            st, g2 = post(conn, '/move', {'game': g['game'], 'move': mv})
            if st == 400:
                done = False
                for alt in g.get('legal_moves') or []:
                    st, g2 = post(conn, '/move', {'game': g['game'], 'move': alt})
                    if st != 400:
                        done = True
                        break
                if not done:
                    st, g2 = post(conn, '/game', {})
            g = g2


if __name__ == '__main__':
    main()
