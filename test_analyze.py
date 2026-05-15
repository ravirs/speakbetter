import asyncio
from backend.routers.speech import analyze_audio
from fastapi import UploadFile
import io

async def run():
    file = UploadFile(filename="test.wav", file=io.BytesIO(b"test"))
    try:
        res = await analyze_audio(audio=file, notes="")
        print(res)
    except Exception as e:
        import traceback
        traceback.print_exc()

asyncio.run(run())
