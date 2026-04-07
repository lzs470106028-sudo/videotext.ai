import asyncio
from faster_whisper import WhisperModel
import os
import gc

# 使用 medium 模型（在免费服务器上平衡速度和准确率）
model = None

async def get_model():
    global model
    if model is None:
        print("正在加载 Whisper 模型（首次会较慢）...")
        model = WhisperModel(
            "medium", 
            device="cpu", 
            compute_type="int8",   # 使用 int8 减少内存占用
            cpu_threads=4
        )
    return model

async def transcribe_video(video_path: str):
    try:
        whisper_model = await get_model()
        
        # 转录音频
        segments, info = await asyncio.to_thread(
            whisper_model.transcribe,
            video_path,
            beam_size=5,
            word_timestamps=False,
            vad_filter=True,
            vad_parameters=dict(min_silence_duration_ms=500)
        )
        
        full_text = "\n\n".join([segment.text.strip() for segment in segments])
        
        # 清理内存
        gc.collect()
        
        return {
            "text": full_text.strip() or "（未能识别到清晰文案）",
            "segments": [{"text": s.text, "start": s.start, "end": s.end} for s in segments],
            "language": info.language
        }
        
    except Exception as e:
        print(f"转录失败: {e}")
        return {
            "text": f"语音识别失败: {str(e)}",
            "segments": [],
            "language": "unknown"
        }