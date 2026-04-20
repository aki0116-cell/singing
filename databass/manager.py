import os
import json
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from contextlib import asynccontextmanager
import urllib.parse

import logging
import time

# 設定 logging (如果在主程式已設定則可省略)
logger = logging.getLogger("database_manager")

class DatabaseManager:
    def __init__(self, path: str):
        logger.info(f"正在初始化 DatabaseManager，路徑: {path}")
        
        config_path = os.path.join(path)
        if not os.path.exists(config_path):
            logger.error(f"找不到設定檔：{config_path}")
            raise FileNotFoundError(f"找不到設定檔：{config_path}")
            
        try:
            self.config = self._load_config(config_path)
            logger.debug("設定檔載入成功")
        except Exception as e:
            logger.exception(f"解析 JSON 設定檔時發生錯誤: {e}")
            raise

        self.engine = self._create_engine()
        self.async_session_factory = sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
        logger.info(f"DatabaseManager 初始化完成，目標資料庫: {self.config.get('DB_NAME')}")

    def _load_config(self, path: str):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)


    def _create_engine(self):
        # 1. 編碼帳號密碼
        user = self.config['DB_USER']
        password = urllib.parse.quote_plus(self.config['DB_PASSWORD'])
        host = self.config['DB_HOST']
        db = self.config['DB_NAME']
        driver = urllib.parse.quote_plus(self.config['DB_DRIVER'])

        # 2. 構建 URL
        # 注意：aioodbc 有時不喜歡在 URL 參數裡放太雜的屬性
        url = (
            f"mssql+aioodbc://{user}:{password}@{host}/{db}?"
            f"driver={driver}&"
            f"Encrypt=no&"             # 強制關閉加密測試（最常卡住的原因）
            f"TrustServerCertificate=yes" 
        )
        
        # 3. 建立引擎
        return create_async_engine(
            url, 
            echo=True,                 # 開啟這個可以看到詳細的 SQL 握手過程
            pool_pre_ping=True         # 自動檢查連線是否還活著
        )

    @asynccontextmanager
    async def get_session(self):
        async with self.async_session_factory() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()

    
