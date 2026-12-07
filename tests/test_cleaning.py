import pandas as pd
import pytest

from src.cleaning import (
    remove_cancelled_invoices,
    drop_nonpositive_quantity,
    drop_missing_description,
    clean_data
)


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "InvoiceNo": ["536365", "C536366", "536367", "536368", "536369"],
        "Quantity": [2, 5, -1, 3, 0],
        "Description": ["Product A", "Product B", "Product C", None, "Product E"]
    })


def test_remove_cancelled_invoices(sample_df):
    result = remove_cancelled_invoices(sample_df)
    assert len(result) == 4
    assert not result["InvoiceNo"].str.startswith("C").any()


def test_drop_nonpositive_quantity(sample_df):
    result = drop_nonpositive_quantity(sample_df)
    assert (result["Quantity"] > 0).all()
    assert len(result) == 3


def test_drop_missing_description(sample_df):
    result = drop_missing_description(sample_df)
    assert result["Description"].notna().all()
    assert len(result) == 4


def test_clean_data(sample_df):
    result = clean_data(sample_df)

    assert len(result) == 1
    assert result["InvoiceNo"].iloc[0] == "536365"
    assert result["Quantity"].iloc[0] == 2
    assert result["Description"].iloc[0] == "Product A"