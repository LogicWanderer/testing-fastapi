import sqlalchemy as sa
import sqlalchemy.dialects.postgresql as pg
import uuid
from sqlalchemy import func
from app.db.base import Base
from datetime import datetime

class RoleEnum(sa.Enum):
    pass

class Role(sa.Enum):
    USER = "user"
    ADMIN = "admin"

class User(Base):
    __tablename__ = "users"

    id = sa.Column(
        pg.UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=sa.text("gen_random_uuid()"),
        nullable=False,
    )
    
    email = sa.Column(
        sa.String(255),
        unique=True,
        nullable=False,
        index=True
    )
    
    hashed_password = sa.Column(
        sa.String,
        nullable=False
    )
    
    role = sa.Column(
        sa.Enum("user", "admin", name="user_roles"),
        nullable=False,
        server_default="user"
    )
    
    is_active = sa.Column(
        sa.Boolean(),
        nullable=False,
        default=True,
        server_default=sa.text("true")
    )
    
    created_at = sa.Column(
        sa.TIMESTAMP(timezone=True),
        default=datetime.utcnow,
        server_default=func.now(),
        nullable=False
    )
    
    last_login_at = sa.Column(
        sa.TIMESTAMP(timezone=True),
        nullable=True
    )