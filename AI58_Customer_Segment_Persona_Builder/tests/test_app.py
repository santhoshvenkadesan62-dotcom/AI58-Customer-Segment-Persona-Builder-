import pandas as pd
import pytest
from app import validate_data, score_rfm, segment_summary, REQUIRED

def sample_df():
    return pd.DataFrame({
        "customer_id": ["A", "B"],
        "city_tier": ["Tier 1", "Tier 2"],
        "last_purchase_date": ["2026-12-01", "2026-01-01"],
        "orders_12m": [10, 0],
        "spend_12m": [20000, 0],
        "top_category": ["Fashion", "Grocery"],
    })

def test_validates_required_columns():
    assert list(validate_data(sample_df()).columns) == list(sample_df().columns)

def test_missing_column_rejected():
    with pytest.raises(ValueError, match="Missing required columns"):
        validate_data(sample_df().drop(columns=["city_tier"]))

def test_zero_orders_get_low_frequency_score():
    scored = score_rfm(validate_data(sample_df()), today="2026-12-18")
    assert int(scored.loc[1, "F"]) == 1

def test_summary_has_four_segments():
    scored = score_rfm(validate_data(sample_df()), today="2026-12-18")
    assert len(segment_summary(scored)) == 4
