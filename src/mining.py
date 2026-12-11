import time

from mlxtend.frequent_patterns import apriori, fpgrowth, association_rules


def run_apriori(df, min_support=0.02):
    """Return frequent itemsets found by Apriori, printing the runtime."""
    start = time.time()
    itemset = apriori(df=df, min_support=min_support, use_colnames=True)
    print(f"Apriori runtime: {time.time() - start:.2f}s")
    return itemset


def run_fpgrowth(df, min_support=0.02):
    """Return frequent itemsets found by FP-Growth, printing the runtime."""
    start = time.time()
    itemset = fpgrowth(df=df, min_support=min_support, use_colnames=True)
    print(f"FP-Growth runtime: {time.time() - start:.2f}s")
    return itemset


def get_rules(frequent_itemsets, min_confidence=0.3):
    """Turn frequent itemsets into rules, printing the runtime."""
    start = time.time()
    rules = association_rules(
        frequent_itemsets, metric="confidence", min_threshold=min_confidence
    )
    print(f"Association-rules runtime: {time.time() - start:.2f}s")
    return rules
