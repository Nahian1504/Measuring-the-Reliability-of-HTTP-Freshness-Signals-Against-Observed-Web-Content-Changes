from freshness import pairs
from freshness.demo import make_demo

def test_pairs_with_tiny_cache(cfg, con, monkeypatch):
    make_demo(cfg, con, n_sites=3, days=2)
    monkeypatch.setattr(pairs, "MINHASH_CACHE_MAX", 2)   
    n = pairs.build_pairs(cfg, con)
    assert n > 0
    assert con.execute("SELECT COUNT(*) FROM fetch_pair").fetchone()[0] == n