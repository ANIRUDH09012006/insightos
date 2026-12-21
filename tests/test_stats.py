import numpy as np
from insightos.stats import pearson,welch_t
def test_stats_edge_cases():
    assert pearson([1,1,1],[1,2,3])['statistic'] is None
    assert welch_t([1,2,3],[4,5,6])['p_value'] is not None


def test_inference_diagnostics_use_complete_samples():
    import pytest
    from insightos.stats import describe_test, holm_adjust

    r = describe_test('spearman', [1, 2, None, 4], [2, 3, 30, 5])
    assert r['sample_sizes'] == {'pairs': 3} and r['excluded_rows'] == 1
    assert r['effect']['value'] == pytest.approx(1)
    r = describe_test('welch_t', [1, 2, 3], [4, 5, 6, None])
    assert r['effect']['value'] == pytest.approx(-3)
    assert r['effect']['interval_95'][0] < -3 < r['effect']['interval_95'][1]
    assert holm_adjust([.03, .01, .04]) == pytest.approx([.06, .03, .06])
    with pytest.raises(ValueError):
        describe_test('spearman', [1, 2], [1])
