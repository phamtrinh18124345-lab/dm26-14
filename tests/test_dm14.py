import itertools, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from dm14 import SequenceDB


def is_sub(p, s):
    it = iter(s)
    return all(x in it for x in p)


def test_prefixspan_matches_brute_force():
    random.seed(0)
    for _ in range(30):
        seqs = [[random.choice("abc") for _ in range(random.randint(0, 8))] for _ in range(20)]
        got = SequenceDB(seqs, items=list("abc")).mine(0.3, max_len=3)
        want = {}
        for n in (1, 2, 3):
            for p in itertools.product("abc", repeat=n):
                c = sum(is_sub(p, s) for s in seqs)
                if c >= 6:
                    want[p] = c
        assert got == want


if __name__ == "__main__":
    test_prefixspan_matches_brute_force()
    print("OK")
