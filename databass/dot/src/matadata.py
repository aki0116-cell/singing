import asyncio
import json
from sqlalchemy import Table, Column, Integer, MetaData, text, Unicode
from databass.manager import AsyncSessionLocal

metadata = MetaData()


seed_artist = Table(
    "seed_artist",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    # 使用 Unicode 確保 SQLAlchemy 傳送 N'字串' 給 SQL Server
    Column("name", Unicode(255), nullable=False) 
)

async def insert_artists(json_path: str):
  
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    all_artists = data.get("selected_artists", [])

    if not all_artists:
        print("Warning: No artists found in JSON.")
        return

    async with AsyncSessionLocal() as session:
        count = 0
        for name in all_artists:
            exists = await session.execute(
                text("SELECT 1 FROM seed_artist WHERE name = :name"),
                {"name": name}
            )
            
            if exists.scalar() is None:
                # 3. 執行插入
                await session.execute(
                    seed_artist.insert().values(name=name)
                )
                count += 1
                print(f"Adding: {name}")

        await session.commit()
        print(f"--- Finished ---")
        print(f"Total processed: {len(all_artists)}")
        print(f"Actually inserted: {count} new artists.")

async def main():

    await insert_artists(r"metadata\a.json")

if __name__ == "__main__":
    asyncio.run(main())