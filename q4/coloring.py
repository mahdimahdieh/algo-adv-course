import argparse
import csv
import os
import sys
import time


def read_graph(path):

    with open(path, newline="", encoding="utf-8") as file:
        rows = [row for row in csv.reader(file) if any(cell.strip() for cell in row)]

    header = [cell.strip().lower() for cell in rows[0]]

    edges = []
    seen = set()
    ids = set()

    for line_no, row in enumerate(rows[1:], start=2):

        
        left, right = int(row[0]), int(row[1])

        key = (min(left, right), max(left, right))

        seen.add(key)
        edges.append((left, right))
        ids.update(key)

    # keep the original order of ids, so the smallest id stays the smallest index
    index = {vertex: i for i, vertex in enumerate(sorted(ids))}
    adj = [set() for _ in ids]

    for left, right in edges:
        adj[index[left]].add(index[right])
        adj[index[right]].add(index[left])

    return adj, len(edges)


def dsatur(adj):

    n = len(adj)
    degree = [len(adj[v]) for v in range(n)]
    colors = [-1] * n

    for _ in range(n):

        best, best_key = -1, None

        for v in range(n):
            if colors[v] != -1:
                continue

            saturation = len({colors[u] for u in adj[v] if colors[u] != -1})
            key = (saturation, degree[v])

            # strict comparison keeps the smaller id on full ties
            if best_key is None or key > best_key:
                best, best_key = v, key

        used = {colors[u] for u in adj[best] if colors[u] != -1}

        color = 0
        while color in used:
            color += 1

        colors[best] = color

    return max(colors) + 1, colors


def backtracking(adj):

    n = len(adj)

    for k in range(1, n + 1):
        colors = [-1] * n

        if _search(adj, colors, k):
            return k, colors

    return n, colors


def _search(adj, colors, k):

    if -1 not in colors:
        return True

    opened = max(colors) + 1  # colors are always opened in order

    best, best_key = -1, None

    for v in range(len(adj)):
        if colors[v] != -1:
            continue

        saturation = len({colors[u] for u in adj[v] if colors[u] != -1})
        key = (saturation, len(adj[v]), -v)

        if best_key is None or key > best_key:
            best, best_key = v, key

    used = {colors[u] for u in adj[best] if colors[u] != -1}

    # trying a color above the first unused one only repeats a permutation
    for color in range(min(k, opened + 1)):

        if color in used:
            continue

        colors[best] = color

        if _search(adj, colors, k):
            return True

        colors[best] = -1

    return False


def main():

    parser = argparse.ArgumentParser(description="graph coloring: backtracking and dsatur")
    parser.add_argument("file", help="input csv with edge1 and edge2 columns")
    args = parser.parse_args()

    try:
        adj, edge_count = read_graph(args.file)
    except (ValueError, OSError) as err:
        sys.exit(f"error: {err}")

    n = len(adj)
    density = 2 * edge_count / (n * (n - 1))

    if n <= 15:
        start = time.perf_counter()
        exact_colors = backtracking(adj)[0]
        exact_ms = (time.perf_counter() - start) * 1000
    else:
        exact_colors, exact_ms = "NA", "NA"

    start = time.perf_counter()
    approx_colors = dsatur(adj)[0]
    dsatur_ms = (time.perf_counter() - start) * 1000

    results_file = "results.csv"
    write_header = not os.path.exists(results_file)

    with open(results_file, "a", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        if write_header:
            writer.writerow(["file", "vertices", "edges", "density",
                             "exact_colors", "exact_time_ms",
                             "dsatur_colors", "dsatur_time_ms"])

        writer.writerow([os.path.basename(args.file), n, edge_count, round(density, 3),
                         exact_colors, exact_ms if exact_ms == "NA" else round(exact_ms, 3),
                         approx_colors, round(dsatur_ms, 3)])

    print(f"{os.path.basename(args.file)}: vertices={n} edges={edge_count} "
          f"exact={exact_colors} dsatur={approx_colors}")


if __name__ == "__main__":
    main()
