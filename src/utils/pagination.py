def normalize_pagination(page: int = 1, per_page: int = 20, max_per_page: int = 100) -> tuple[int, int, int]:
    """Normalize and clamp pagination parameters.

    Returns:
        Tuple of (page, per_page, offset).
    """
    if page < 1:
        page = 1
    if per_page < 1:
        per_page = 1
    if per_page > max_per_page:
        per_page = max_per_page
    offset = (page - 1) * per_page
    return page, per_page, offset
