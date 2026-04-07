import yt_dlp
import asyncio
import os
from pathlib import Path

async def download_video(url: str) -> str | None:
    """
    下载视频，返回视频文件路径
    """
    try:
        # 创建临时目录
        temp_dir = Path("temp")
        temp_dir.mkdir(exist_ok=True)
        
        output_path = temp_dir / f"video_{asyncio.get_event_loop().time():.0f}.mp4"
        
        ydl_opts = {
            'format': 'bestvideo[ext=mp4][height<=720]+bestaudio/best[ext=mp4]/best',
            'outtmpl': str(output_path),
            'quiet': True,
            'no_warnings': True,
            'noplaylist': True,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            },
            'extractor_args': {
                'twitter': {'api': 'graphql'},
                'TikTok': {'web': 'api'}
            }
        }
        
        def download():
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            return str(output_path)
        
        # 在线程中运行，避免阻塞
        loop = asyncio.get_event_loop()
        video_path = await loop.run_in_executor(None, download)
        return video_path
        
    except Exception as e:
        print(f"下载失败: {e}")
        # 尝试更宽松的下载选项
        try:
            ydl_opts['format'] = 'best'
            return await loop.run_in_executor(None, lambda: str(download()))
        except:
            return None