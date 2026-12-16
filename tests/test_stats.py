import numpy as np
from insightos.stats import pearson,welch_t
def test_stats_edge_cases():
    assert pearson([1,1,1],[1,2,3])['statistic'] is None
    assert welch_t([1,2,3],[4,5,6])['p_value'] is not None
