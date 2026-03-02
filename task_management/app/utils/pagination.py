def paginate(query, page: int = 1, limit: int = 10):
    offset = (page - 1) * limit
    return query.offset(offset).limit(limit).all()