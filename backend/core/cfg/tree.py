from __future__ import annotations


def tree_to_dict(tree: dict) -> dict:
    return tree


def flatten_tree_labels(tree: dict) -> list[str]:
    labels = [tree["label"]]
    for child in tree.get("children", []):
        labels.extend(flatten_tree_labels(child))
    return labels
