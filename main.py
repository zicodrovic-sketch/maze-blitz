"""64-Maze Blitz: fastest exact shortest-path solver for batches of grid mazes.

Reads one batch from /input/<id>.in (the only file in /input) and writes one
answer per maze to /output/<id>.out: the fewest 4-directional steps from 'S'
to 'E', or -1 when unreachable.

Design (built for the 0.75 s wall cap, Python start included, on up to
250,000 cells per test):

* The whole input is read as bytes once and split with the C-level split.
* Each maze becomes one flat bytes grid. Rows keep their '\\n' separators
  and a wall row is added above and below, so every neighbour offset
  (-1, +1, -stride, +stride) always lands on a real cell and the separators
  and border rows act as walls by themselves: no bounds checks in the
  search loop at all.
* Walls are pre-marked once per maze at C speed with bytes.translate into
  a bytearray `seen` (0 = unseen, 1 = reached from S, 2 = reached from E,
  3 = wall), so the hot loop never reads the grid.
* Bidirectional breadth-first search, one layer at a time, alternating
  sides. Distances live in a single plain list of ints (list indexing
  measured faster than array('i') here); S-side cells store dist + 1
  (positive), E-side cells store -(dist + 1) (negative), which
  makes the meeting test a single sign check. The first layer in which
  the frontiers touch yields the shortest path (the minimum over every
  meeting found while that layer is expanded).
* A layer-by-layer frontier kept as a plain list with append, no deque,
  no (row, col) pairs, no sets or dicts anywhere in the search.
"""

import os
import sys

# bytes.translate table: '#' and '\n' (the walls) -> 3, everything else -> 0.
_WALL_TABLE = bytes(3 if b in (35, 10) else 0 for b in range(256))


def _solve_maze(grid, s, e, stride):
    """Shortest S->E distance in one flat padded grid, or -1."""
    n = len(grid)
    seen = bytearray(grid.translate(_WALL_TABLE))
    dist = [0] * n
    seen[s] = 1
    seen[e] = 2
    dist[s] = 1
    dist[e] = -1
    front_s = [s]
    front_e = [e]
    ds = 0
    de = 0
    while front_s and front_e:
        # ---- one layer out from S ----
        nd = ds + 1
        nd1 = nd + 1
        nxt = []
        ap = nxt.append
        best = -1
        for u in front_s:
            v = u - 1
            sv = seen[v]
            if sv == 0:
                seen[v] = 1
                dist[v] = nd1
                ap(v)
            elif sv == 2:
                c = nd - dist[v] - 1
                if best < 0 or c < best:
                    best = c
            v = u + 1
            sv = seen[v]
            if sv == 0:
                seen[v] = 1
                dist[v] = nd1
                ap(v)
            elif sv == 2:
                c = nd - dist[v] - 1
                if best < 0 or c < best:
                    best = c
            v = u - stride
            sv = seen[v]
            if sv == 0:
                seen[v] = 1
                dist[v] = nd1
                ap(v)
            elif sv == 2:
                c = nd - dist[v] - 1
                if best < 0 or c < best:
                    best = c
            v = u + stride
            sv = seen[v]
            if sv == 0:
                seen[v] = 1
                dist[v] = nd1
                ap(v)
            elif sv == 2:
                c = nd - dist[v] - 1
                if best < 0 or c < best:
                    best = c
        if best >= 0:
            return best
        if not nxt:
            return -1
        front_s = nxt
        ds = nd
        # ---- one layer out from E ----
        nd = de + 1
        nd1 = -(nd + 1)
        nxt = []
        ap = nxt.append
        best = -1
        for u in front_e:
            v = u - 1
            sv = seen[v]
            if sv == 0:
                seen[v] = 2
                dist[v] = nd1
                ap(v)
            elif sv == 1:
                c = nd + dist[v] - 1
                if best < 0 or c < best:
                    best = c
            v = u + 1
            sv = seen[v]
            if sv == 0:
                seen[v] = 2
                dist[v] = nd1
                ap(v)
            elif sv == 1:
                c = nd + dist[v] - 1
                if best < 0 or c < best:
                    best = c
            v = u - stride
            sv = seen[v]
            if sv == 0:
                seen[v] = 2
                dist[v] = nd1
                ap(v)
            elif sv == 1:
                c = nd + dist[v] - 1
                if best < 0 or c < best:
                    best = c
            v = u + stride
            sv = seen[v]
            if sv == 0:
                seen[v] = 2
                dist[v] = nd1
                ap(v)
            elif sv == 1:
                c = nd + dist[v] - 1
                if best < 0 or c < best:
                    best = c
        if best >= 0:
            return best
        if not nxt:
            return -1
        front_e = nxt
        de = nd
    return -1


def solve(data):
    """Solve a whole batch (bytes) -> list of answer strings."""
    lines = data.split(b"\n")
    t = int(lines[0])
    idx = 1
    out = []
    for _ in range(t):
        r, c = lines[idx].split()
        r = int(r)
        c = int(c)
        idx += 1
        rows = lines[idx:idx + r]
        idx += r
        stride = c + 1
        grid = b"#" * stride + b"\n".join(rows) + b"#" * stride
        s = grid.find(b"S")
        e = grid.find(b"E")
        out.append(str(_solve_maze(grid, s, e, stride)))
    return out


def main(argv):
    # Local-testing convenience only: `python3 main.py in out`.
    # Grading runs with no arguments: /input holds the single .in file.
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        in_name = None
        try:
            names = os.listdir("/input")
        except OSError:
            names = []
        for name in names:
            if name.endswith(".in"):
                in_name = name
                break
        if in_name is None:
            # No /input batch: fall back to stdin/stdout (sample check).
            sys.stdout.write("\n".join(solve(sys.stdin.buffer.read())) + "\n")
            return
        in_path = "/input/" + in_name
        out_path = "/output/" + in_name[:-3] + ".out"
        os.makedirs("/output", exist_ok=True)
    with open(in_path, "rb") as f:
        data = f.read()
    answers = solve(data)
    with open(out_path, "wb") as f:
        f.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main(sys.argv)
