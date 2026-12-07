import time
from mlxtend.frequent_patterns import apriori, fpgrowth, association_rules


def run_apriori(basket_df, min_support=0.02):
    """Returns frequent itemsets found by Apriori, with runtime printed."""
    start = time.time()
    itemsets = apriori(basket_df, min_support=min_support, use_colnames=True)
    print(f"Apriori runtime: {time.time() - start:.2f}s")
    return itemsets


def run_fpgrowth(basket_df, min_support=0.02):
    """Returns frequent itemsets found by FP-Growth, with runtime printed."""
    start = time.time()
    itemsets = fpgrowth(basket_df, min_support=min_support, use_colnames=True)
    print(f"FP-Growth runtime: {time.time() - start:.2f}s")
    return itemsets


def get_rules(frequent_itemsets, min_confidence=0.3):
    """Turns frequent itemsets into association rules with support/confidence/lift."""
    return association_rules(frequent_itemsets, metric="confidence", min_threshold=min_confidence)