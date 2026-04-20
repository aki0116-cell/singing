import asyncio
import aiohttp

class MusicBrainzService:
    BASE_URL = "https://musicbrainz.org/ws/2"
    # 建議換成你真實的 Email，這樣如果抓太兇，MB 管理員會先聯繫你而不是直接封鎖 IP
    HEADERS = {"User-Agent": "KTV-Crawler/1.0 (tingjun@example.com)"}

    def __init__(self, semaphore_value=1):
        self.semaphore = asyncio.Semaphore(semaphore_value)

    async def _get(self, session, endpoint, params):
        async with self.semaphore:
            url = f"{self.BASE_URL}/{endpoint}"
            params["fmt"] = "json"
            async with session.get(url, params=params, headers=self.HEADERS) as resp:
                if resp.status == 429:
                    print("觸發頻率限制，冷卻中...")
                    await asyncio.sleep(2)
                    return await self._get(session, endpoint, params)
                
                if resp.status != 200:
                    print(f"Error {resp.status} on {endpoint}")
                    return None
                    
                data = await resp.json()
                # MusicBrainz 官方建議平均 1 秒 1 請求，我們設 1.1s 保險
                await asyncio.sleep(2)  
                return data

    async def search_artist(self, session, name):
        """搜尋藝人並取得 MBID"""
        data = await self._get(session, "artist/", {"query": f'artist:"{name}"'})
        artists = data.get("artists", [])
        return artists[0] if artists else None

    async def get_artist_recordings(self, session, mbid, limit=100):
        """
        直接抓取該藝人名下的所有歌曲 (Recordings)
        這是最快拿到歌曲清單的方法，不用一專輯一專輯翻
        """
        params = {
            "query": f"arid:{mbid}",
            "limit": limit
        }
        data = await self._get(session, "recording/", params)
        return data.get("recordings", [])

    async def get_releases_with_tracks(self, session, mbid):
        """
        抓取該藝人的發行版本，並包含其中的曲目資訊
        適合需要「專輯名稱」搭配「歌曲名稱」的場景
        """
        params = {
            "artist": mbid,
            "inc": "recordings", # 關鍵：包含錄音檔資訊
            "type": "album|ep",  # 只抓專輯和 EP，過濾掉單曲可減少重複
            "limit": 20
        }
        data = await self._get(session, "release", params)
        return data.get("releases", [])
    