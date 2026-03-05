from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import engine, Base, get_db
from app.models import URLModel
from app.schemas import URLCreate, URLInfo, URLStats
from app.utils import generate_short_id
from app.config import settings

app = FastAPI(
    title="URL Shortener Service",
    description="High-performance microservice for URL shortening and analytics",
    version="1.0.0"
)

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.post("/shorten", response_model=URLInfo, status_code=status.HTTP_201_CREATED)
async def shorten_url(data: URLCreate, db: AsyncSession = Depends(get_db)):
    short_id = generate_short_id()
    
    new_url = URLModel(full_url=str(data.url), short_id=short_id)
    db.add(new_url)
    await db.commit()
    await db.refresh(new_url)
    
    return URLInfo(short_url=f"{settings.BASE_URL}/{short_id}")

@app.get("/{short_id}")
async def redirect_to_url(short_id: str, db: AsyncSession = Depends(get_db)):
    query = select(URLModel).where(URLModel.short_id == short_id)
    result = await db.execute(query)
    url_record = result.scalar_one_or_none()
    
    if not url_record:
        raise HTTPException(status_code=404, detail="Link not found")
    
    url_record.visits_count += 1
    await db.commit()
    
    return RedirectResponse(url=url_record.full_url)

@app.get("/stats/{short_id}", response_model=URLStats)
async def get_stats(short_id: str, db: AsyncSession = Depends(get_db)):
    query = select(URLModel).where(URLModel.short_id == short_id)
    result = await db.execute(query)
    url_record = result.scalar_one_or_none()
    
    if not url_record:
        raise HTTPException(status_code=404, detail="Link not found")
        
    return url_record