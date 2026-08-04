from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Table, UniqueConstraint, func
from sqlalchemy.orm import relationship

from app.core.db import Base

# A plain many-to-many join table -- no extra columns of its own, so it
# doesn't need to be a full model/class, just a Table. `secondary=note_tags`
# on the relationships below is what tells SQLAlchemy to go through this
# table rather than expecting a direct foreign key between notes and tags.
note_tags = Table(
    "note_tags",
    Base.metadata,
    Column("note_id", Integer, ForeignKey("notes.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class Tag(Base):
    __tablename__ = "tags"
    # A user can't have two tags with the same name -- this is what lets the
    # "search for existing tags, create one if none found" flow safely
    # attempt a create without a race producing duplicate tags.
    __table_args__ = (UniqueConstraint("user_id", "name", name="uq_tag_user_name"),)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    notes = relationship("Note", secondary=note_tags, back_populates="tags")
