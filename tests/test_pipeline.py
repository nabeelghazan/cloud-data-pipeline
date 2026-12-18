import os
import pandas as pd


def test_metrics_file_exists():
    assert os.path.exists("data/behaviour_metrics.csv"), "behaviour_metrics.csv missing"


def test_no_duplicate_customers():
    df = pd.read_csv("data/behaviour_metrics.csv")
    assert df["customer_id"].is_unique, "Duplicate customer_id rows detected"


def test_customer_101_spend_is_not_double_counted():
    df = pd.read_csv("data/behaviour_metrics.csv")
    row = df[df["customer_id"] == 101].iloc[0]
    assert round(float(row["amount_spent"]), 2) == 71.00
    assert int(row["num_positive_reviews"]) == 2
    assert int(row["num_reviews"]) == 2
