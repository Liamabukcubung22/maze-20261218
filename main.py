import os

# Byte translation tables.
# CELL: wall/newline -> 1 (blocked), open -> 0.
CELL = bytes(1 if i in (35, 10) else 0 for i in range(256))
# OPEN: wall/newline -> 0, open -> 1; ASCII01 then turns that into b'0'/b'1'
# so int(..., 2) packs the whole maze into one big-int bit mask.
OPEN = bytes(0 if i in (35, 10) else 1 for i in range(256))
ASCII01 = bytes(48 + i if i < 2 else i for i in range(256))


def solve_cell(data, width, start, exit_):
    """Level-by-level BFS over a padded bytearray grid.

    The raw maze bytes already use '\\n' as the row separator, so with
    stride width = cols + 1 the newline column is a wall column; one extra
    wall row top and bottom makes every neighbour index safe with no
    bounds checks.  Visited cells are marked 1, same as walls.
    """
    grid = bytearray(b"\x01" * width + data.translate(CELL) + b"\x01" * width)
    start += width
    exit_ += width
    grid[start] = 1
    cur = [start]
    nxt = []
    dist = 0
    while cur:
        append = nxt.append
        ndist = dist + 1
        for i in cur:
            n = i - 1
            if not grid[n]:
                if n == exit_:
                    return ndist
                grid[n] = 1
                append(n)
            n = i + 1
            if not grid[n]:
                if n == exit_:
                    return ndist
                grid[n] = 1
                append(n)
            n = i - width
            if not grid[n]:
                if n == exit_:
                    return ndist
                grid[n] = 1
                append(n)
            n = i + width
            if not grid[n]:
                if n == exit_:
                    return ndist
                grid[n] = 1
                append(n)
        cur, nxt = nxt, cur
        nxt.clear()
        dist = ndist
    return -1


def solve_bitset(data, width, start, exit_, manhattan):
    """Bit-parallel BFS: the whole frontier is one Python big int.

    One level is four shifts and a few boolean ops on the packed grid,
    done in C.  That wins big on open/random grids (path length close to
    the Manhattan distance, frontier wide) and loses badly on corridor
    mazes (path length huge, frontier a few cells), so this aborts --
    returning None -- when the frontier stays narrow or the level count
    runs far past the Manhattan distance; the caller then runs the cell
    BFS instead.  The wasted work before an abort is bounded by the
    128-level frontier check.
    """
    size = len(data)
    mask = int(data.translate(OPEN).translate(ASCII01), 2)
    frontier = 1 << (size - 1 - start)
    exit_bit = 1 << (size - 1 - exit_)
    remaining = mask ^ frontier
    cap = 3 * manhattan + 1000
    check_at = 128
    dist = 0
    while frontier:
        if frontier & exit_bit:
            return dist
        frontier = (
            (frontier << 1) | (frontier >> 1)
            | (frontier << width) | (frontier >> width)
        ) & remaining
        remaining ^= frontier
        dist += 1
        if dist == check_at:
            # Narrow-frontier abort only early on: near the exit the
            # frontier of a healthy open-grid search shrinks too.
            if frontier and (
                dist > cap or (dist <= 512 and frontier.bit_count() < 20)
            ):
                return None
            check_at += 128
    return -1


def solve(data):
    if not data.endswith(b"\n"):
        data += b"\n"
    cols = data.index(10)
    width = cols + 1
    start = data.index(83)  # 'S'
    exit_ = data.index(69)  # 'E'
    rows = len(data) // width
    open_cells = rows * cols - data.count(35)  # '#'
    if open_cells * 100 >= 58 * rows * cols:
        sr, sc = divmod(start, width)
        er, ec = divmod(exit_, width)
        manhattan = abs(sr - er) + abs(sc - ec)
        # Bitset cost grows with levels x grid bits; cell BFS with open
        # cells.  Past this product (long thin grids) cell BFS wins.
        if manhattan * len(data) > 600_000_000:
            return solve_cell(data, width, start, exit_)
        answer = solve_bitset(data, width, start, exit_, manhattan)
        if answer is not None:
            return answer
    return solve_cell(data, width, start, exit_)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = []
    for maze in data.split(b"\n\n"):
        maze = maze.strip(b"\n")
        if maze:
            answers.append(str(solve(maze)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
