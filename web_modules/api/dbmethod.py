from databass.manager import DatabaseManager
from sqlalchemy import text
import json
from web_modules.api.bastmodel import GoogleLoginRequest
db_manager = DatabaseManager(r"C:\Users\kniou\Documents\project_in_1141\ktv_web\bakend\databass\db_config\i3s_config.json")

# 限制可用 view（防 SQL injection）
VIEW_MAP = {
    "class_object": "vd_class_object",
    "object_class": "vd_object_class",
    "orel": "vd_orel",
    "subclass": "vd_subclass"
}

# 限制可用欄位
ARG_MAP = {
    "cid": "cid",
    "oid": "oid",
    "pcid": "pcid",
    "ccid": "ccid",
    "oid1": "oid1",
    "oid2": "oid2"
}

m404 = {'status': 404, 'msg': 'Method not found!'}
arg404 = {'status': 404, 'msg': 'Arg not found!'}

async def music_method(m: str, params: dict):
    view_name = VIEW_MAP.get(m)
    if view_name is None:
        return m404

    # 1. 過濾掉不在 ARG_MAP 裡的非法欄位，防止 SQL 注入
    valid_params = {k: v for k, v in params.items() if k in ARG_MAP}

    # 2. 動態構建 WHERE 子句
    if valid_params:
        conditions = [f"{k} = :{k}" for k in valid_params.keys()]
        where_clause = "WHERE " + " AND ".join(conditions)
    else:
        where_clause = ""

    # 3. 組合 SQL (保持 FOR JSON AUTO 結構)
    sql_str = f"""
        SELECT *
        FROM {view_name}
        {where_clause}
        FOR JSON AUTO
    """
    
    sql = text(sql_str)

    try:
        async with db_manager.get_session() as session:
            # 傳入字典作為綁定參數，SQLAlchemy 會自動處理安全轉義
            rs = await session.execute(sql, valid_params)
            
            json_result = "".join([row[0] or "" for row in rs])

            if not json_result:
                return []

            return json.loads(json_result)
    except Exception as e:
        print("Error:", e)
        return {"status": 500, "msg": "Database query error"}
    
from sqlalchemy import text
import json

async def google_login(request: GoogleLoginRequest):
    # 1. 調整 SQL 語法，使用 :變數名 格式
    # 注意：在 SQLAlchemy 中 EXEC 通常比 CALL 更好控制結果集
    spl_str = """
        EXEC sp_login_member_google_full 
            @externalId = :externalId, 
            @email = :email, 
            @displayName = :displayName
    """
    spl = text(spl_str)
    
    
    try:
        async with db_manager.get_session() as session:
            rs = await session.execute(spl, {
                "externalId": request.externalId,
                "email": request.email,
                "displayName": request.displayName
            })
            
            # 先獲取結果資料
            row = rs.fetchone()
            
            # 拿到資料後再提交交易
            await session.commit() 

            if row:
                return {
                    "status": row[0],
                    "msg": row[1],
                    "mid": row[2]
                }

    except Exception as e:
        print("Error:", e)
        return {"status": 500, "msg": f"Database query error: {str(e)}"}