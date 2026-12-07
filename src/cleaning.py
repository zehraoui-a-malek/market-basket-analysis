import pandas as pd


def remove_cancelled_invoices(df):
    return df.loc[~df["InvoiceNo"].str.startswith("C", na=False)].copy()


def drop_nonpositive_quantity(df):
    return df.loc[df["Quantity"] > 0].copy()


def drop_missing_description(df):
    return df.dropna(subset=["Description"]).copy()


def clean_data(df):
    df = remove_cancelled_invoices(df)
    df = drop_nonpositive_quantity(df)
    df = drop_missing_description(df)

    return df