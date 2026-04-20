import asyncio
from databass.manager import AsyncSessionLocal
from dot.src.row_spl_py.sql_class import Sql
import aiohttp
from dot.src.raw_data_pipeline import process_artist , search_artist_async, HEADERS

async def main():
    # 限制同時運行的 Task 數量
    semaphore = asyncio.Semaphore(1) 
    
    print("--- 開始爬蟲任務 ---")
    
    while True:
        # 1. 每次迴圈都重新獲取「尚未處理」的 10 筆歌手
        artist_list = await Sql.get_artist_name("MusicBrainz")
        
        # 如果查不到資料，代表全部處理完了，跳出迴圈
        if not artist_list:
            print("所有歌手已處理完成！")
            break
            
        print(f"本次取得 {len(artist_list)} 筆待處理資料...")

        # 2. 開啟 Session 進行處理
        async with AsyncSessionLocal() as db:  
            async with aiohttp.ClientSession(headers=HEADERS) as http:
                tasks = []
                for row in artist_list:
                    # 這裡確保使用 row.id 和 row.name
                    task = process_artist(db, http, row.id, row.name, semaphore)
                    tasks.append(task)
                
                # 並行執行這 10 筆
                await asyncio.gather(*tasks)
                
                # 3. 這一批處理完後提交並釋放 Session
                await db.commit()
                print(f"批次提交完成，準備檢查下一批...")

        # (選填) 稍微休息一下，避免對資料庫連線過於頻繁
        await asyncio.sleep(0.5)

if __name__ == "__main__":
    asyncio.run(main())#python -m dot.src.row_main