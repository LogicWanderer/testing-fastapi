import sqlalchemy as sa
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import func
from app.db.base import Base

class Task(Base):
    __tablename__ = "tasks"

    id = sa.Column(
        pg.UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()")
    )
    
    title = sa.Column(
        sa.String(255),
        nullable=False
    )
    
    description = sa.Column(
        sa.Text(),
        nullable=True
    )
    
    status = sa.Column(
        sa.Enum("todo", "in_progress", "done", name="task_status"),
        nullable=False,
        server_default="todo"
    )
    
    priority = sa.Column(
        sa.SmallInteger(),
        nullable=False,
        server_default="1"
    )
    
    owner_id = sa.Column(
        pg.UUID(as_uuid=True),
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    
    created_at = sa.Column(
        sa.TIMESTAMP(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    
    updated_at = sa.Column(
        sa.TIMESTAMP(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    due_date = sa.Column(
        sa.DATE(),
        nullable=True
    )
    
    archived = sa.Column(
        sa.Boolean(),
        nullable=False,
        server_default=sa.text("false")
    )