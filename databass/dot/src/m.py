import asyncio
import aiohttp
import json
from sqlalchemy import text
from databass.manager import AsyncSessionLocal


async def fetch_albums_and_songs(session, artist_mbid, semaphore):
    async with semaphore:
        url = f"https://musicbrainz.org/ws/2/release"
        params = {
            "artist": artist_mbid,
            "inc": "recordings", 
            "fmt": "json",
            "limit": 100 # 稍微放寬一點，減少分頁麻煩
        }
        try:
            async with session.get(url, params=params) as resp:
                if resp.status != 200:
                    print(f"Error fetching {artist_mbid}: {resp.status}")
                    return []
                data = await resp.json()
                await asyncio.sleep(1) # 嚴格遵守 1s/req
                return data.get("releases", [])
        except Exception as e:
            print(f"Network error: {e}")
            return []

async def process_artist_works(db, session, artist_id, artist_mbid, semaphore):
    releases = await fetch_albums_and_songs(session, artist_mbid, semaphore)
    
    for rel in releases:
        album_title = rel.get("title")
        album_ext_id = rel.get("id")

        check_alb = await db.execute(
            text("SELECT id FROM seed_album WHERE artist_id = :a_id AND title = :title"),
            {"a_id": artist_id, "title": album_title}
        )
        existing_album = check_alb.fetchone()

        if existing_album:
            new_album_id = existing_album[0]
        else:
            album_res = await db.execute(
                text("INSERT INTO seed_album (artist_id, title) OUTPUT INSERTED.id VALUES (:a_id, :title)"),
                {"a_id": artist_id, "title": album_title}
            )
            new_album_id = album_res.scalar()

            await db.execute(
                text("""
                    INSERT INTO raw_data (entity_type, artist_id, album_id, source, external_id, data_json)
                    VALUES ('album', :a_id, :alb_id, 'MusicBrainz', :ext_id, :json)
                """),
                {"a_id": artist_id, "alb_id": new_album_id, "ext_id": album_ext_id, "json": json.dumps(rel, ensure_ascii=False)}
            )

        media = rel.get("media", [])
        for m in media:
            tracks = m.get("tracks", [])
            for t in tracks:
                song_title = t.get("title")
                song_ext_id = t.get("recording", {}).get("id")

                check_song = await db.execute(
                    text("SELECT id FROM seed_song WHERE artist_id = :a_id AND title = :title"),
                    {"a_id": artist_id, "title": song_title}
                )
                if check_song.fetchone():
                    continue 

                song_res = await db.execute(
                    text("INSERT INTO seed_song (artist_id, album_id, title) OUTPUT INSERTED.id VALUES (:a_id, :alb_id, :title)"),
                    {"a_id": artist_id, "alb_id": new_album_id, "title": song_title}
                )
                new_song_id = song_res.scalar()

                await db.execute(
                    text("""
                        INSERT INTO raw_data (entity_type, artist_id, album_id, song_id, source, external_id, data_json)
                        VALUES ('song', :a_id, :alb_id, :s_id, 'MusicBrainz', :ext_id, :json)
                    """),
                    {"a_id": artist_id, "alb_id": new_album_id, "s_id": new_song_id, "ext_id": song_ext_id, "json": json.dumps(t, ensure_ascii=False)}
                )
    
    print(f"Finished processing Artist ID: {artist_id} ({len(releases)} releases)")

async def main():
    semaphore = asyncio.Semaphore(1)
    async with AsyncSessionLocal() as db:

        result = await db.execute(text("SELECT artist_id, external_id FROM raw_data WHERE entity_type='artist'"))
        artists = result.fetchall()

        async with aiohttp.ClientSession(headers={"User-Agent": "MyKTVBot/1.0 (your@email.com)"}) as http:
            for row in artists:

                await process_artist_works(db, http, row.artist_id, row.external_id, semaphore)

                await db.commit() 

if __name__ == "__main__":
    asyncio.run(main())

    