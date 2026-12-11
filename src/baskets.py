import pandas as pd
from mlxtend.preprocessing import TransactionEncoder

from .cleaning import clean_data


def build_baskets(df, threshold_frequency=10):
    """Return one list of distinct product codes per invoice.

    Products are kept only when they appear in more than
    ``threshold_frequency`` distinct invoices (not raw line-item rows).
    """
    invoice_counts = df.groupby("StockCode")["InvoiceNo"].nunique()
    frequent_products = invoice_counts[invoice_counts > threshold_frequency].index

    filtered_df = df[df["StockCode"].isin(frequent_products)]
    product_lists = (
        filtered_df.drop_duplicates(subset=["InvoiceNo", "StockCode"])
        .groupby("InvoiceNo")["StockCode"]
        .agg(list)
        .tolist()
    )
    return product_lists


def encode_transactions(product_lists):
    """One-hot encode baskets with mlxtend's TransactionEncoder.

    Returns a labelled pandas DataFrame (columns come from ``te.columns_``),
    not the raw unlabelled numpy array.
    """
    te = TransactionEncoder()
    te_array = te.fit(product_lists).transform(product_lists)

    return pd.DataFrame(te_array, columns=te.columns_)


def transaction_encoding(retail_df, threshold_frequency=10):
    """Clean raw rows, build baskets and one-hot encode them."""
    df = clean_data(retail_df)
    product_lists = build_baskets(df, threshold_frequency)
    return encode_transactions(product_lists)
