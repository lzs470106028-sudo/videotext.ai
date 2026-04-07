from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import asyncio
import os
from dotenv import load_dotenv

from utils.transcribe import transcribe_video
from utils.transcribe import transcribe_video

load_dotenv()

app = FastAPI(title="VideoText.ai - 视频文案提取工具")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载前端静态文件
app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/", response_class=HTMLResponse)
async def home():
    with open("frontend/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/extract")
async def extract_caption(request: Request):
    try:
        data = await request.json()
        url = data.get("url")
        
        if not url:
            return JSONResponse({"success": False, "error": "请输入视频链接"}, status_code=400)
        
        # 1. 下载视频
        video_path = await download_video(url)
        
        if not video_path:
            return JSONResponse({"success": False, "error": "无法下载视频，请检查链接是否正确"}, status_code=400)
        
        # 2. 提取文案（高准确率模式）
        result = await transcribe_video(video_path)
        
        # 清理临时文件
        if os.path.exists(video_path):
            os.remove(video_path)
            
        return JSONResponse({
            "success": True,
            "text": result["text"],
            "segments": result["segments"],
            "language": result["language"]
        })
        
    except Exception as e:
        return JSONResponse({"success": False, "error": str(e)}, status_code=500)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)