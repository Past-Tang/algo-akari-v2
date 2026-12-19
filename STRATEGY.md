# Strategy Note: Exact Bitboard Propagation & Clue-Guided MRV Search

1. **Zero-Overhead Process Runtime**: Uses built-in C `posix`/`nt` file descriptor syscalls, `gc.disable()`, and `_exit(0)` to eliminate `.py` standard library import compilation and shutdown overhead per container.
2. **Single-Integer Bitboard Line-of-Sight**: Maps all white cells (`<= 625` on `25x25` boards) onto a single Python `int` bitmask, precomputing symmetric row/column visibility masks `vis[u]` so placing a bulb updates illumination (`lit |= vis[u]`) and mutual-exclusion (`avail &= ~vis[u]`) in two C bitwise operations, while candidate lighters for any dark cell `u` are obtained via `vis[u] & avail`.
3. **Fixed-Point Constraint Propagation & MRV Branching**: Iterates numbered-clue saturation/exhaustion, 1-of-2 diagonal corner elimination, and unique-lighter dark-cell forcing to a fixed point, then branches on the most constrained dark cell prioritizing candidate positions adjacent to numbered clues.
