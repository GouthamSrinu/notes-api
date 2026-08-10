from mcp.server.fastmcp import FastMCP
from app.core.db import SessionLocal
from app.models.note import Note

mcp = FastMCP("notes-mcp")

@mcp.tool()
def list_notes(limit: int=5)->list[dict]:
    """List the most recently updated notes, most recent first."""
    db= SessionLocal()
    try:
        notes=db.query(Note).order_by(Note.updated_at.desc()).limit(limit).all()
        return [{"id":n.id,"title":n.title,"content":n.content} for n in notes]
    finally:
        db.close()

if __name__ == "__main__":
    mcp.run()

