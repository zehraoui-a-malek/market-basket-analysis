import pandas as pd
import pytest

from src.cleaning import (
    NON_PRODUCT_STOCKCODES,
    clean_data,
    drop_missing_description,
    drop_non_product_stockcodes,
    drop_nonpositive_quantity,
    remove_cancelled_invoices,
)


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "InvoiceNo": [
            "536365", "C536366", "536367", "536368",
            "536369", "536370", "536371", "536372",
        ],
        "StockCode": [
            "10001", "10002", "10003", "10004",
            "10005", "POST", "AMAZONFEE", "gift_0001_10",
        ],
        "Quantity": [2, 5, -1, 3, 0, 4, 7, 9],
        "Description": [
            "Product A", "Product B", "Product C", None,
            "Product E", "Postage", "Amazon fee", "Gift voucher",
        ],
    })


def test_remove_cancelled_invoices(sample_df):
    result = remove_cancelled_invoices(sample_df)
    assert len(result) == 7
    assert not result["InvoiceNo"].str.startswith("C").any()


def test_drop_nonpositive_quantity(sample_df):
    result = drop_nonpositive_quantity(sample_df)
    assert (result["Quantity"] > 0).all()
    assert len(result) == 6


def test_drop_missing_description(sample_df):
    result = drop_missing_description(sample_df)
    assert result["Description"].notna().all()
    assert len(result) == 7


def test_drop_non_product_stockcodes(sample_df):
    result = drop_non_product_stockcodes(sample_df)
    assert len(result) == 5
    assert set(result["StockCode"]).isdisjoint(NON_PRODUCT_STOCKCODES)
    assert not result["StockCode"].str.startswith("gift_0001_").any()


def test_clean_data(sample_df):
    result = clean_data(sample_df)

    assert len(result) == 1
    assert result["InvoiceNo"].iloc[0] == "536365"
    assert result["Quantity"].iloc[0] == 2
    assert result["Description"].iloc[0] == "Product A"
    assert result["StockCode"].iloc[0] == "10001"


def test_clean_data_removes_each_invalid_category(sample_df):
    result = clean_data(sample_df)

    assert not result["InvoiceNo"].str.startswith("C").any()
    assert (result["Quantity"] > 0).all()
    assert result["Description"].notna().all()
    assert not result["Description"].astype(str).str.strip().eq("").any()
    # Regression: stringifying Description before dropna() turns NaN into "nan".
    assert not result["Description"].astype(str).str.lower().eq("nan").any()


def test_clean_data_removes_non_product_codes(sample_df):
    result = clean_data(sample_df)
    assert set(result["StockCode"]).isdisjoint(NON_PRODUCT_STOCKCODES)
    assert not result["StockCode"].str.startswith("gift_0001_").any()


@pytest.mark.parametrize(
    "code",
    [
        "POST", "DOT", "D", "M", "m", "BANK CHARGES", "C2",
        "CRUK", "PADS", "AMAZONFEE", "B", "S", "gift_0001_10",
    ],
)
def test_individual_non_product_codes_are_removed(code):
    df = pd.DataFrame({
        "InvoiceNo": ["536365"],
        "StockCode": [code],
        "Quantity": [1],
        "Description": ["non-product row"],
    })
    assert clean_data(df).empty


def test_clean_data_forces_stockcode_to_string():
    # The raw Excel file mixes int and string StockCodes.
    df = pd.DataFrame({
        "InvoiceNo": ["536365", "536365"],
        "StockCode": [22697, "22698"],
        "Quantity": [1, 1],
        "Description": ["Product A", "Product B"],
    })
    result = clean_data(df)

    assert len(result) == 2
    assert all(isinstance(code, str) for code in result["StockCode"])
    assert set(result["StockCode"]) == {"22697", "22698"}
