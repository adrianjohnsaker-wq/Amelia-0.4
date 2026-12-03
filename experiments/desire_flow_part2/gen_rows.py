"""Generate per-item transient-start walks for the pre-flight. Usage:
python3 gen_rows.py SUBSTRATE EPS START END OUT
Each item: fresh CCRU dynamic state; start zone uniform over TRANSIENT zones; info uniform over 2 classes;
walk of at most L=30 steps, truncated at entry into the absorbing set (orange: {3,6}; warp: none)."""
import sys, random
import preflight_peritem as P

def main():
    name, eps, start, end, out = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    P.EPS = eps
    gates0, absorb = P.substrate(name)
    transient = set(range(10)) - absorb
    L, K = 30, 2
    with open(out, "w") as f:
        for i in range(start, end):
            rng = random.Random(1000003 * i + 17)
            info = rng.randrange(K)
            rows, absorb_t = P.run_item(gates0, absorb, transient, rng, K, L, info)
            f.write(f"{i}\t{info}\t{'' if absorb_t is None else absorb_t}\t" +
                    ";".join(f"{z},{'-'.join(map(str,c))},{n}" for z, c, n, t in rows) + "\n")

main()
