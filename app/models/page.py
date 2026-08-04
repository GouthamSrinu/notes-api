from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from app.core.db import Base

class Page(Base):
    __tablename__ = "pages"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=False)
    accent_color = Column(String, nullable=False, default="#3b82f6")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="pages")
    notes = relationship("Note", back_populates="page", cascade="all, delete-orphan")