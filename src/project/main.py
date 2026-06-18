"""
主应用入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
import os

# 导入路由
from api.chat import router as chat_router
from api.oss import router as oss_router

# 设置日志
from common.logger import setup_logging
setup_logging()

app = FastAPI(
    title="Personal Chief API",
    version="1.0",
    description="API for personal chief - AI 营养师和私厨助手",
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载路由
app.include_router(chat_router, prefix="/api", tags=["聊天"])
app.include_router(oss_router, prefix="/api", tags=["OSS 上传"])


# 挂载前端静态文件
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")


# 前端 fallback 路由
@app.get("/{path:path}", include_in_schema=False)
async def serve_frontend(path: str):
    """前端路由 fallback"""
    # 排除 API 路径
    if path.startswith("/api/"):
        return JSONResponse({"error": "API endpoint not found"}, status_code=404)
    
    # 尝试返回静态文件
    file_path = os.path.join(static_dir, path)
    if os.path.isfile(file_path):
        return FileResponse(file_path)
    
    # 返回 index.html
    index_path = os.path.join(static_dir, "index.html")
    if os.path.isfile(index_path):
        return FileResponse(index_path)
    
    return {"message": "Personal Chief API is running", "status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
