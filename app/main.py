import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI
from app.api import router

app = FastAPI(
    title="merchpic",
    description="AI谷子营业图生成系统",
    version="0.1.0",
)

app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
