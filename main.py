import os
import sys

# '.' (46), 'S' (83) and 'E' (69) become '1'; everything else ('#' and the
# line feeds between rows) becomes '0', so a whole maze block translates
# into a binary string whose bits are its open cells.  Each row keeps its
# trailing line feed as a wall bit, making the bit width C + 1 and stopping
# horizontal steps from wrapping into the neighbouring row.
BITS = bytes(49 if i in (46, 83, 69) else 48 for i in range(256))
# For the flat search the line feeds become '#' walls instead.
WALLS = bytes(35 if i == 10 else i for i in range(256))


def flat_maze(rows, cols, block):
    """Breadth-first search over a flat padded grid, one layer at a time.

    Used for corridor mazes (serpentine, spiral, perfect), where the
    answer runs to thousands of layers but each layer holds a cell or
    two: visiting cells one by one beats expanding a whole-grid bitset
    per layer.  Visited cells are overwritten with '#' so one comparison
    rejects walls and visited cells alike, and the exit counts as found
    once it has been overwritten, checked once per layer.
    """
    width = cols + 1
    grid = bytearray(b'#' * width)
    grid += block.translate(WALLS)
    grid += b'#' * width
    start = grid.find(83)
    target = grid.find(69)
    grid[start] = 35
    frontier = [start]
    dist = 0
    while frontier:
        dist += 1
        nxt = []
        append = nxt.append
        for p in frontier:
            n = p - 1
            if grid[n] != 35:
                grid[n] = 35
                append(n)
            n = p + 1
            if grid[n] != 35:
                grid[n] = 35
                append(n)
            n = p - width
            if grid[n] != 35:
                grid[n] = 35
                append(n)
            n = p + width
            if grid[n] != 35:
                grid[n] = 35
                append(n)
        if grid[target] == 35:
            return dist
        frontier = nxt
    return -1


def solve(data):
    """Answer one batch: T mazes, one shortest-path length per line."""
    if not data:
        return b''
    nl = data.find(b'\n')
    total = int(data[:nl])
    pos = nl + 1
    answers = []
    for _ in range(total):
        nl = data.find(b'\n', pos)
        header = data[pos:nl].split()
        rows = int(header[0])
        cols = int(header[1])
        pos = nl + 1
        end = pos + rows * (cols + 1)
        block = data[pos:end]
        pos = end
        width = cols + 1
        open_mask = int(block.translate(BITS), 2)
        length = len(block)
        start = 1 << (length - 1 - block.find(83))
        target = 1 << (length - 1 - block.find(69))
        remaining = open_mask ^ start
        frontier = start
        dist = 0
        result = -1
        # Bitset breadth-first search: one layer is a handful of
        # big-integer shifts and ANDs over the whole grid at once, which
        # is far faster than visiting cells while the frontier is wide.
        while frontier:
            dist += 1
            frontier = ((frontier << 1) | (frontier >> 1)
                        | (frontier << width) | (frontier >> width)) & remaining
            if frontier & target:
                result = dist
                break
            remaining ^= frontier
            if dist == 16 and rows * cols > 2000 and frontier.bit_count() <= 2:
                # A frontier still this narrow after 16 layers means a
                # corridor maze with a very long answer; the flat search
                # finishes it sooner than thousands more bitset layers.
                # (16/2 was the best of a swept grid of switch points over
                # practice, serpentine, perfect-maze, open, cave and
                # random-wall batches.)
                result = flat_maze(rows, cols, block)
                break
        answers.append(str(result))
    return ('\n'.join(answers) + '\n').encode()


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    try:
        names = sorted(name for name in os.listdir(in_dir)
                       if name.endswith('.in'))
    except OSError:
        names = []
    if not names:
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.buffer.write(solve(data))
        return
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(in_dir, name), 'rb') as handle:
            data = handle.read()
        with open(os.path.join(out_dir, name[:-3] + '.out'), 'wb') as handle:
            handle.write(solve(data))


if __name__ == '__main__':
    main()
