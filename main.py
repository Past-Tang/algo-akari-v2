# v2: Zero-stdlib-py-import 625-bit integer bitboard Akari (Light Up) solver.
import gc

gc.disable()
try:
    from posix import (
        environ as _env,
        listdir as _listdir,
        open as _open,
        read as _read,
        write as _write,
        close as _close,
        _exit,
        O_RDONLY as _ORD,
        O_WRONLY as _OWR,
        O_CREAT as _OCR,
        O_TRUNC as _OTR,
    )
    _OB = 0
except ImportError:
    from nt import (
        environ as _env,
        listdir as _listdir,
        open as _open,
        read as _read,
        write as _write,
        close as _close,
        _exit,
        O_RDONLY as _ORD,
        O_WRONLY as _OWR,
        O_CREAT as _OCR,
        O_TRUNC as _OTR,
        O_BINARY as _OB,
    )


def solve_akari(raw):
    lines = raw.splitlines()
    hdr = lines[0].split()
    rows = int(hdr[0])
    cols = int(hdr[1])
    grid = [bytearray(lines[r + 1][:cols]) for r in range(rows)]

    cell_id = [[-1] * cols for _ in range(rows)]
    id_pos = []
    pos_app = id_pos.append
    vis = []
    vis_ext = vis.extend

    for r in range(rows):
        row = grid[r]
        cid_row = cell_id[r]
        r_sh = r << 8
        c = 0
        while c < cols:
            if row[c] == 46:
                u0 = len(id_pos)
                c0 = c
                while c < cols and row[c] == 46:
                    uid = len(id_pos)
                    cid_row[c] = uid
                    pos_app(r_sh | c)
                    c += 1
                cnt_seg = c - c0
                mask = ((1 << cnt_seg) - 1) << u0
                vis_ext([mask] * cnt_seg)
            else:
                c += 1

    n_white = len(id_pos)
    if n_white == 0:
        return b"\n".join(bytes(r) for r in grid) + b"\n"

    all_white = (1 << n_white) - 1

    for c in range(cols):
        r = 0
        while r < rows:
            if cell_id[r][c] >= 0:
                mask = 0
                r0 = r
                while r < rows and cell_id[r][c] >= 0:
                    mask |= 1 << cell_id[r][c]
                    r += 1
                if r - r0 > 1:
                    for rr in range(r0, r):
                        vis[cell_id[rr][c]] |= mask
            else:
                r += 1

    clues = []
    cell_clues = [0] * n_white
    clue_touch = 0
    init_ban = 0
    init_force = 0

    for r in range(rows):
        row = grid[r]
        cid_r = cell_id[r]
        for c in range(cols):
            ch = row[c]
            if 48 <= ch <= 52:
                num = ch - 48
                adj = 0
                if r > 0 and cell_id[r - 1][c] >= 0:
                    adj |= 1 << cell_id[r - 1][c]
                if r + 1 < rows and cell_id[r + 1][c] >= 0:
                    adj |= 1 << cell_id[r + 1][c]
                if c > 0 and cid_r[c - 1] >= 0:
                    adj |= 1 << cid_r[c - 1]
                if c + 1 < cols and cid_r[c + 1] >= 0:
                    adj |= 1 << cid_r[c + 1]
                if num == 0:
                    init_ban |= adj
                elif adj.bit_count() == num:
                    init_force |= adj
                else:
                    ci = len(clues)
                    clues.append((adj, num))
                    clue_touch |= adj
                    cbit = 1 << ci
                    tmp = adj
                    while tmp:
                        b = tmp & -tmp
                        tmp ^= b
                        cell_clues[b.bit_length() - 1] |= cbit

    n_clues = len(clues)
    init_c_mask = (1 << n_clues) - 1
    vis_t = tuple(vis)
    cc_t = tuple(cell_clues)
    clues_t = tuple(clues)

    def propagate(b_mask, l_mask, a_mask, c_mask, f_queue, ban_mask):
        if ban_mask < 0:
            dirty_u = all_white
            dirty_c = c_mask
        else:
            dirty_u = 0
            dirty_c = 0
            if ban_mask:
                rem = a_mask & ban_mask
                a_mask ^= rem
                while rem:
                    rb = rem & -rem
                    rem ^= rb
                    idx = rb.bit_length() - 1
                    dirty_u |= vis_t[idx]
                    dirty_c |= cc_t[idx]

        while True:
            prev_a = a_mask
            while f_queue:
                lsb = f_queue & -f_queue
                f_queue ^= lsb
                if not (a_mask & lsb):
                    if not (b_mask & lsb):
                        return None
                    continue
                vu = vis_t[lsb.bit_length() - 1]
                if b_mask & vu:
                    return None
                b_mask |= lsb
                l_mask |= vu
                a_mask &= ~vu

            if prev_a != a_mask:
                removed = prev_a ^ a_mask
                rc = removed & clue_touch
                while rc:
                    rb = rc & -rc
                    rc ^= rb
                    dirty_c |= cc_t[rb.bit_length() - 1]
                if dirty_u != all_white:
                    while removed:
                        rb = removed & -removed
                        removed ^= rb
                        dirty_u |= vis_t[rb.bit_length() - 1]

            cm = dirty_c & c_mask
            dirty_c = 0
            if cm:
                prev_a = a_mask
                while cm:
                    c_bit = cm & -cm
                    cm ^= c_bit
                    adj, req = clues_t[c_bit.bit_length() - 1]
                    need = req - (b_mask & adj).bit_count()
                    if need < 0:
                        return None
                    rem_adj = a_mask & adj
                    cnt = rem_adj.bit_count()
                    if cnt < need:
                        return None
                    if need == 0:
                        a_mask &= ~rem_adj
                        c_mask ^= c_bit
                    elif cnt == need:
                        f_queue |= rem_adj
                        c_mask ^= c_bit
                    elif cnt == need + 1:
                        s1 = s2 = 0
                        ra = rem_adj
                        while ra:
                            nb = ra & -ra
                            ra ^= nb
                            vm = vis_t[nb.bit_length() - 1]
                            s2 |= s1 & vm
                            s1 |= vm
                        a_mask &= ~(s2 & ~rem_adj)
                if prev_a != a_mask:
                    removed = prev_a ^ a_mask
                    rc = removed & clue_touch
                    while rc:
                        rb = rc & -rc
                        rc ^= rb
                        dirty_c |= cc_t[rb.bit_length() - 1]
                    if dirty_u != all_white:
                        while removed:
                            rb = removed & -removed
                            removed ^= rb
                            dirty_u |= vis_t[rb.bit_length() - 1]

            if f_queue or (dirty_c & c_mask):
                continue

            dirty_u &= all_white ^ l_mask
            if not dirty_u:
                return b_mask, l_mask, a_mask, c_mask

            scan = dirty_u
            dirty_u = 0
            while scan:
                lsb = scan & -scan
                scan ^= lsb
                cands = vis_t[lsb.bit_length() - 1] & a_mask
                if not cands:
                    return None
                if not (cands & (cands - 1)):
                    f_queue |= cands

            if not f_queue:
                return b_mask, l_mask, a_mask, c_mask

    init_state = propagate(0, 0, all_white & ~init_ban, init_c_mask, init_force, -1)
    if init_state is None:
        return b""

    def search(b_mask, l_mask, a_mask, c_mask):
        unlit = all_white ^ l_mask
        if not unlit and not c_mask:
            return b_mask

        best_cands = 0
        best_cnt = 9999
        if c_mask:
            cm = c_mask
            while cm:
                c_bit = cm & -cm
                cm ^= c_bit
                adj, req = clues_t[c_bit.bit_length() - 1]
                rem_adj = a_mask & adj
                if not rem_adj:
                    return None
                t = rem_adj & (rem_adj - 1)
                if t and not (t & (t - 1)):
                    best_cnt = 2
                    best_cands = rem_adj
                    break
                need = req - (b_mask & adj).bit_count()
                cnt = rem_adj.bit_count()
                if cnt < need or need < 0:
                    return None
                ways = cnt if (need == 1 or need == cnt - 1) else 6
                if ways < best_cnt:
                    best_cnt = ways
                    best_cands = rem_adj

        if best_cnt > 2 and unlit:
            scan = unlit
            while scan:
                lsb = scan & -scan
                scan ^= lsb
                cands = vis_t[lsb.bit_length() - 1] & a_mask
                if not cands:
                    return None
                cnt = cands.bit_count()
                if cnt < best_cnt:
                    best_cnt = cnt
                    best_cands = cands
                    if cnt == 2:
                        break

        pick = best_cands & -best_cands
        rem_bc = best_cands ^ pick
        if rem_bc:
            best_gain = (vis_t[pick.bit_length() - 1] & unlit).bit_count()
            while rem_bc:
                cb = rem_bc & -rem_bc
                rem_bc ^= cb
                gain = (vis_t[cb.bit_length() - 1] & unlit).bit_count()
                if gain > best_gain:
                    best_gain = gain
                    pick = cb

        nxt = propagate(b_mask, l_mask, a_mask, c_mask, pick, 0)
        if nxt is not None:
            res = search(nxt[0], nxt[1], nxt[2], nxt[3])
            if res is not None:
                return res
        nxt2 = propagate(b_mask, l_mask, a_mask, c_mask, 0, pick)
        if nxt2 is not None:
            return search(nxt2[0], nxt2[1], nxt2[2], nxt2[3])
        return None

    ans = search(init_state[0], init_state[1], init_state[2], init_state[3])
    if ans is not None:
        while ans:
            lsb = ans & -ans
            ans ^= lsb
            rc_pk = id_pos[lsb.bit_length() - 1]
            grid[rc_pk >> 8][rc_pk & 255] = 42  # '*'

    return b"\n".join(bytes(r) for r in grid) + b"\n"


def main():
    eg = _env.get
    in_dir = eg("MAKEFUN_INPUT_DIR") or eg(b"MAKEFUN_INPUT_DIR") or "/input"
    out_dir = eg("MAKEFUN_OUTPUT_DIR") or eg(b"MAKEFUN_OUTPUT_DIR") or "/output"
    if isinstance(in_dir, bytes):
        in_dir = in_dir.decode()
    if isinstance(out_dir, bytes):
        out_dir = out_dir.decode()

    fname = _listdir(in_dir)[0]
    fd = _open(in_dir + "/" + fname, _ORD | _OB)
    raw = _read(fd, 4096)
    _close(fd)

    out_bytes = solve_akari(raw)
    stem = fname[:-3] if fname.endswith(".in") else fname
    ofd = _open(
        out_dir + "/" + stem + ".out",
        _OWR | _OCR | _OTR | _OB,
        0o644,
    )
    _write(ofd, out_bytes)
    _close(ofd)
    _exit(0)


if __name__ == "__main__":
    main()
