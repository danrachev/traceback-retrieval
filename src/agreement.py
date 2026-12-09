# cohen's kappa between two judges' qrels files, on the pairs both judged
# usage (from the repo root):  python src/agreement.py <qrels judge 1> <qrels judge 2>
import sys

from evaluate import read_qrels


def main():
    a, b = read_qrels(sys.argv[1]), read_qrels(sys.argv[2])
    table = [[0, 0, 0] for _ in range(3)]  # rows: judge 1's grade, columns: judge 2's grade
    for q in a:
        for t in a[q]:
            if t in b.get(q, {}):
                table[a[q][t]][b[q][t]] += 1
    n = sum(map(sum, table))
    observed = sum(table[g][g] for g in range(3)) / n
    expected = sum(sum(table[g]) * sum(row[g] for row in table) for g in range(3)) / n ** 2
    kappa = (observed - expected) / (1 - expected)

    print(f"{n} pairs judged by both")
    print(f"raw agreement: {observed:.3f}")
    print(f"cohen's kappa: {kappa:.3f}\n")
    print("judge 1 \\ judge 2      0      1      2")
    for g in range(3):
        print(f"{g:>17}" + "".join(f"{c:>7}" for c in table[g]))


if __name__ == "__main__":
    main()
