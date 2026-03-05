from sqlalchemy import Column, Integer, String, Index
from .database import Base

class URLModel(Base):
    __tablename__ = "urls"

    id = Column(Integer, primary_key=True, index=True)
    full_url = Column(String, nullable=False)
    short_id = Column(String, unique=True, index=True, nullable=False)
    visits_count = Column(Integer, default=0)