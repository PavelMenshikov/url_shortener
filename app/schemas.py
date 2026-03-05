from pydantic import BaseModel, HttpUrl

class URLCreate(BaseModel):
    url: HttpUrl

class URLInfo(BaseModel):
    short_url: str

class URLStats(BaseModel):
    full_url: str
    visits_count: int

    class Config:
        from_attributes = True