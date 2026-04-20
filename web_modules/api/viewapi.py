from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from web_modules.api import dbmethod as music
from web_modules.api.bastmodel import GoogleLoginRequest
app = FastAPI()


origins = [
    "http://localhost:3000",
    "http://0.0.0.0:8000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 開發階段建議先設為 *，確保前端接得到
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def read_root():
  return {"message": "Hello, world!"}

from typing import Optional

@app.get("/api/music/{m}")
async def read_music(
    m: str, 
    pcid: Optional[str] = None, 
    ccid: Optional[str] = None, 
    oid: Optional[str] = None,
    oid1: Optional[str] = None,
    oid2: Optional[str] = None,
    cid: Optional[str] = None
):
    # 將所有參數包成字典傳給 music_method
    params = {
        "pcid": pcid, "ccid": ccid, "oid": oid, 
        "oid1": oid1, "oid2": oid2, "cid": cid
    }
    # 過濾掉 None 的值
    active_params = {k: v for k, v in params.items() if v is not None}
    
    result = await music.music_method(m, active_params)
    print(f"後端準備送出的資料型態: {type(result)}")
    print(f"後端準備送出的內容: {result}")
    return result



@app.post("/api/auth/google")
async def google_login(request: GoogleLoginRequest):
    result = await music.google_login(request)

    if isinstance(result, dict) and result.get("status") == 500:
        raise HTTPException(status_code=500, detail=result.get("msg"))
        
    return result