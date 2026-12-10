import numpy as np

from colorsim import srgb_to_oklab, oklab_to_srgb, analyze, compare, transfer


def test_reference_values():
    # Reference values from Ottosson's OkLab post.
    lab = srgb_to_oklab(np.array([[1.0, 1.0, 1.0], [1.0, 0.0, 0.0]]))
    np.testing.assert_allclose(lab[0], [1.0, 0.0, 0.0], atol=1e-4)
    np.testing.assert_allclose(lab[1], [0.62796, 0.22486, 0.12585], atol=1e-4)


def test_roundtrip():
    rgb = np.random.default_rng(1).random((64, 64, 3))
    np.testing.assert_allclose(oklab_to_srgb(srgb_to_oklab(rgb)), rgb, atol=1e-5)  # published matrices are rounded to 10 digits


def test_identical_images_score_100():
    rgb = np.random.default_rng(2).random((32, 32, 3))
    _, s = analyze(rgb)
    m = compare(s, s)
    assert m["distance"] == 0 and m["score"] == 100


def test_meanstd_transfer_matches_stats():
    rng = np.random.default_rng(3)
    src = rng.random((64, 64, 3)) * 0.5
    tgt = 0.4 + rng.random((64, 64, 3)) * 0.5
    src_lab, _ = analyze(src)
    tgt_lab, tgt_stats = analyze(tgt)
    out = transfer(src_lab, tgt_lab, "meanstd", 1.0)
    np.testing.assert_allclose(out.reshape(-1, 3).mean(0), tgt_stats.mean, atol=1e-6)
    np.testing.assert_allclose(out.reshape(-1, 3).std(0), tgt_stats.std, atol=1e-6)
    np.testing.assert_allclose(transfer(src_lab, tgt_lab, "meanstd", 0.0), src_lab)


def test_ciede2000_sharma_reference():
    # Pairs 1, 7 and 17 from Sharma, Wu & Dalal (2005), Table 1.
    from colorsim.spaces import ciede2000
    lab1 = np.array([[50.0, 2.6772, -79.7751], [50.0, 0.0, 0.0], [50.0, 2.5, 0.0]])
    lab2 = np.array([[50.0, 0.0, -82.7485], [50.0, -1.0, 2.0], [73.0, 25.0, -18.0]])
    np.testing.assert_allclose(ciede2000(lab1, lab2), [2.0425, 2.3669, 27.1492], atol=1e-4)


def test_cielab_white():
    from colorsim.spaces import srgb_to_cielab
    np.testing.assert_allclose(srgb_to_cielab(np.ones(3)), [100, 0, 0], atol=1e-2)


def test_metrics_identity_and_order():
    from colorsim.similarity import signature, METRICS, palette_emd_de2000, component_features
    rng = np.random.default_rng(0)
    base = rng.random((64, 96, 3)) * 0.6 + 0.2
    near = np.clip(base + [0.03, 0.0, -0.02], 0, 1)
    far = np.clip(base[..., ::-1] * 0.5, 0, 1)
    for space in ("rgb", "cielab", "oklab"):
        s0, s1, s2 = (signature(x, space) for x in (base, near, far))
        for name, f in METRICS.items():
            assert f(s0, s0) < 1e-9, (name, space)
            assert f(s0, s1) < f(s0, s2), (name, space)
        if space == "cielab":
            assert palette_emd_de2000(s0, s1) < palette_emd_de2000(s0, s2)
        if space == "oklab":
            assert all(v < 1e-9 for v in component_features(s0, s0).values())


def test_chroma_weight():
    from colorsim.similarity import signature, sliced_w, hist_intersection
    rng = np.random.default_rng(5)
    base = rng.random((48, 64, 3)) * 0.6 + 0.2
    lighter = np.clip(base * 1.15, 0, 1)                    # mostly a lightness change
    tinted = np.clip(base + [0.04, -0.02, -0.04], 0, 1)     # mostly a color change
    sig = lambda x, k: signature(x, "oklab", chroma_weight=k)
    # With a large chroma weight the color change must count relatively more.
    r1 = sliced_w(sig(base, 1), sig(tinted, 1)) / sliced_w(sig(base, 1), sig(lighter, 1))
    r6 = sliced_w(sig(base, 6), sig(tinted, 6)) / sliced_w(sig(base, 6), sig(lighter, 6))
    assert r6 > r1
    # The histogram ignores the weight.
    assert hist_intersection(sig(base, 1), sig(tinted, 1)) == hist_intersection(sig(base, 6), sig(tinted, 6))


def test_tonal_and_cast_representations():
    from colorsim.similarity import signature, OPPONENT_METRICS, neutral_cast, mean_std
    rng = np.random.default_rng(9)
    base = np.clip(rng.normal(0.5, 0.15, (60, 80, 1)) + rng.normal(0, 0.02, (60, 80, 3)), 0, 1)
    near = np.clip(base * 1.02, 0, 1)
    far = np.clip(base * 0.5 + [0.3, 0.0, 0.2], 0, 1)
    for space in ("cielab", "oklab"):
        s0, s1, s2 = (signature(x, space) for x in (base, near, far))
        for name, f in OPPONENT_METRICS.items():
            assert f(s0, s0) < 1e-12, (name, space)
            assert f(s0, s1) < f(s0, s2), (name, space)

    # A big saturated object is content; a subtle global tint is a grade.
    content = base.copy()
    # 30% of the frame is a red wall with natural shading (so it spans the tonal ranges)
    content[:, :24] = np.clip(base[:, :24, :1] * [1.7, 0.25, 0.25], 0, 1)
    tint = np.clip(base + [-0.03, 0.01, 0.03], 0, 1)        # slight cool grade
    s0, sc, st = (signature(x, "oklab") for x in (base, content, tint))
    assert neutral_cast(s0, sc) < neutral_cast(s0, st)      # cast ignores the wall, sees the grade
    assert mean_std(s0, sc) > mean_std(s0, st)              # the mean is dragged by the wall
