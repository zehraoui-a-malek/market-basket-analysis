import pandas as pd


# StockCodes that are charges, fees, adjustments or vouchers rather than products.
# Kept as uppercase for case-insensitive matching (the raw data contains both
# "M" and "m", for example). ADJUST is included defensively even though it does
# not occur in this extract.
NON_PRODUCT_STOCKCODES = frozenset({
    "POST",          # POSTAGE
    "DOT",           # DOTCOM POSTAGE
    "D",             # Discount
    "M",             # Manual
    "BANK CHARGES",  # Bank Charges
    "C2",            # CARRIAGE
    "CRUK",          # CRUK Commission
    "PADS",          # PADS TO MATCH ALL CUSHIONS
    "AMAZONFEE",     # AMAZON FEE
    "ADJUST",        # adjustment (not present in this extract)
    "B",             # Adjust bad debt
    "S",             # SAMPLES
})
NON_PRODUCT_STOCKCODE_PREFIXES = ("GIFT_0001_",)  # Gift vouchers


def remove_cancelled_invoices(df):
    """Drop cancellation invoices whose InvoiceNo starts with 'C'."""
    return df.loc[~df["InvoiceNo"].str.startswith("C", na=False)].copy()


def drop_nonpositive_quantity(df):
    """Drop lines with a Quantity of zero or less."""
    return df.loc[df["Quantity"] > 0].copy()


def drop_missing_description(df):
    """Drop lines with a missing or blank Description (without stringifying NaN first)."""
    descriptions = df["Description"]
    has_description = descriptions.notna() & descriptions.astype(str).str.strip().ne("")
    return df.loc[has_description].copy()


def drop_non_product_stockcodes(df):
    """Drop charge, fee, manual, sample and voucher StockCodes."""
    codes = df["StockCode"].astype(str).str.strip().str.upper()
    is_non_product = codes.isin(NON_PRODUCT_STOCKCODES)
    for prefix in NON_PRODUCT_STOCKCODE_PREFIXES:
        is_non_product |= codes.str.startswith(prefix)

    return df.loc[~is_non_product].copy()


def clean_data(retail_df):
    """Run the full cleaning pipeline and return a cleaned copy of the dataframe.

    StockCode is normalised to strings *before* any other logic. The raw Excel
    file stores StockCode as a mix of ints and strings; leaving that mixed dtype
    later makes TransactionEncoder's internal ``sorted()`` raise a TypeError.
    """
    df = retail_df.copy()

    # Normalise identifier columns first so all downstream string logic is safe.
    df["StockCode"] = df["StockCode"].astype(str).str.strip()
    df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()

    df = remove_cancelled_invoices(df)
    df = drop_nonpositive_quantity(df)
    df = drop_missing_description(df)
    df = drop_non_product_stockcodes(df)

    # Only stringify Description after nulls have been removed.
    df["Description"] = df["Description"].astype(str).str.strip()

    return df.reset_index(drop=True)
