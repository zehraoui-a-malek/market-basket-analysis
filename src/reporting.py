def rank_rules(rules_df, min_confidence=0.3, min_lift=1.2):
    """Filter rules by confidence/lift and sort by descending lift."""
    filtered = rules_df[
        (rules_df["confidence"] >= min_confidence)
        & (rules_df["lift"] >= min_lift)
    ]
    return filtered.sort_values("lift", ascending=False)


def format_top_rules(rules_df, n=15):
    """Take the top n rules and flatten item sets into comma-separated strings."""
    top = rules_df.head(n).copy()
    top["antecedents"] = top["antecedents"].apply(lambda s: ", ".join(sorted(s)))
    top["consequents"] = top["consequents"].apply(lambda s: ", ".join(sorted(s)))
    return top[["antecedents", "consequents", "support", "confidence", "lift"]]
