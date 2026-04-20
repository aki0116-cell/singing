import asyncio
import json
from sqlalchemy import text
from databass import manager 


db_manager = manager.DatabaseManager(r"dot\row_connect\db_config\r_sq_config.json")

async def insert_artists(json_path: str):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
 
    artists = data.get("selected_artists", [])
    if not artists:
        print("Warning: No artists found in JSON.")
        return

    # 2. 建議使用 db_manager 直接獲取 session（如果你 manager 裡面有封裝好的話）
    async with db_manager.get_session() as session:
        for name in artists:
            exists = await session.execute(
                text("SELECT 1 FROM seed_artist WHERE name = :name"),
                {"name": name}
            )
            
            if exists.scalar() is None:
                await session.execute(
                    text("INSERT INTO seed_artist (name) VALUES (:name)"),
                    {"name": name} 
                )
                print(f"Adding: {name}")
            else:
                print(f"Skipping (exists): {name}")

        await session.commit()
        print("--- All artists processed successfully ---")

async def main():
    await insert_artists(r"metadata\a.json")

if __name__ == "__main__":
    asyncio.run(main())