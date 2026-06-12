"""
Gating and Validation Rules Engine

Defines business logic rules to evaluate product viability based on marketplace data.
"""

def is_restricted_category(category: str, restricted_list: list) -> bool:
    """Check if the product falls into a restricted category."""
    if not category:
        return False
    return any(r.lower() in category.lower() for r in restricted_list)

def passes_roi_threshold(net_profit: float, roi_pct: float, min_profit: float = 2.00, min_roi: float = 0.20) -> bool:
    """Evaluate if the listing meets minimum financial thresholds."""
    if net_profit is None or roi_pct is None:
        return False
    return net_profit >= min_profit and roi_pct >= min_roi

def is_marketplace_dominant(is_first_party: bool, first_party_share_pct: float, max_share: float = 0.8) -> bool:
    """Determine if a marketplace listing is heavily dominated by the platform itself (e.g. Amazon retail)."""
    if not is_first_party:
        return False
    return first_party_share_pct > max_share

def evaluate_listing(listing_data: dict, config: dict) -> dict:
    """
    Apply rules to a listing dictionary and return an evaluation result.
    """
    category = listing_data.get("category", "")
    net_profit = listing_data.get("net_profit")
    roi_pct = listing_data.get("roi_pct")
    is_1p = listing_data.get("is_first_party_seller", False)
    share_1p = listing_data.get("first_party_share_pct", 0.0)

    rejections = []
    
    if is_restricted_category(category, config.get("restricted_categories", [])):
        rejections.append("RESTRICTED_CATEGORY")
        
    if not passes_roi_threshold(net_profit, roi_pct, config.get("min_profit", 0.0), config.get("min_roi", 0.0)):
        rejections.append("BELOW_ROI_THRESHOLD")
        
    if is_marketplace_dominant(is_1p, share_1p, config.get("max_first_party_share", 1.0)):
        rejections.append("PLATFORM_DOMINANT")

    return {
        "is_approved": len(rejections) == 0,
        "rejection_reasons": rejections
    }
