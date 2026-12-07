import pandas as pd
from mlxtend.preprocessing import TransactionEncoder
from cleaning import clean_data


def build_baskets(df, threshold_frequency=10):

    invoice_counts = df.groupby("StockCode")["InvoiceNo"].nunique()
    frequent_products = invoice_counts[invoice_counts > threshold_frequency].index

    filtered_df = df[df["StockCode"].isin(frequent_products)]

    product_lists = (
        filtered_df.groupby("InvoiceNo")["StockCode"]
        .agg(list)
        .tolist()
    )
    return product_lists


def encode_transactions(product_lists):

    te = TransactionEncoder()
    te_array = te.fit(product_lists).transform(product_lists)

    return pd.DataFrame(te_array, columns=te.columns_)


def transaction_encoding(retail_df, threshold_frequency=10):
    df = clean_data(retail_df).copy()
    product_lists = build_baskets(df, threshold_frequency)
    return encode_transactions(product_lists)