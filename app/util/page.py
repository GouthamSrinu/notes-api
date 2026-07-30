# Page-specific business logic that goes beyond plain CRUD lands here as the
# app grows (e.g. page-level AI features later). Nothing needed yet -- the
# sql/page.py layer covers plain data access, and ownership checks live in
# api/deps.py since they're specifically about the HTTP layer (raising
# HTTPException on failure).
