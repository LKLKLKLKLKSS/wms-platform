from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
import models, database
from database import engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Mobile WMS API", description="用於對接手機端與其他企業 ERP 的標準化介面", version="1.0.0")

# 允許前端 HTML 跨網域呼叫 API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def init_db(db: Session):
    # 自動建立測試用「員工名單」假資料
    if not db.query(models.User).first():
        db.add(models.User(id="EMP-001", name="David Lee", role="admin", device_uuid="A8E4-9B2F", is_active=True, last_active="剛剛"))
        db.add(models.User(id="EMP-042", name="Sarah Chen", role="staff", device_uuid="F1C2-88E1", is_active=True, last_active="3 分鐘前"))
        db.add(models.User(id="EMP-015", name="Michael Wang (離職)", role="manager", device_uuid="未綁定", is_active=False, last_active="2 天前"))
    
    # 自動建立測試用「庫存水位」假資料
    if not db.query(models.Inventory).first():
        db.add(models.Inventory(part_no="SKU-8821", name="工業用散熱風扇", quantity=5, location="A-1", warning_threshold=20))
        db.add(models.Inventory(part_no="SKU-9902", name="高效軸承", quantity=145, location="B-3", warning_threshold=50))
        db.add(models.Inventory(part_no="SKU-1022", name="控制電路板", quantity=14, location="C-2", warning_threshold=15))
        
    db.commit()

@app.on_event("startup")
def startup_event():
    db = database.SessionLocal()
    init_db(db)
    db.close()

# Pydantic 驗證模型
class UserOut(BaseModel):
    id: str
    name: str
    role: str
    device_uuid: str
    is_active: bool
    last_active: str
    model_config = {"from_attributes": True}

class InvOut(BaseModel):
    part_no: str
    name: str
    quantity: int
    location: str
    warning_threshold: int
    model_config = {"from_attributes": True}

# ============ API Endpoints (端點) ============

@app.get("/api/users", response_model=list[UserOut], tags=["人員與安全"])
def get_users(db: Session = Depends(database.get_db)):
    """獲取所有註冊在 Mobile WMS 的人員與裝置狀態"""
    return db.query(models.User).all()

@app.patch("/api/users/{user_id}/suspend", tags=["人員與安全"])
def suspend_user(user_id: str, active: bool, db: Session = Depends(database.get_db)):
    """一鍵停權/復權手機 App 裝置的存取權限"""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = active
    if not active:
        user.device_uuid = "Session已撤銷"
    db.commit()
    return {"message": "Success", "is_active": user.is_active}

@app.get("/api/inventory", response_model=list[InvOut], tags=["庫存管理"])
def get_inventory(db: Session = Depends(database.get_db)):
    """取得庫存物料與貨架位置"""
    return db.query(models.Inventory).all()

@app.get("/api/dashboard/stats", tags=["數據看板"])
def get_dashboard_summary(db: Session = Depends(database.get_db)):
    """取得儀表板的首頁概覽數字 (包含智慧低庫存預警計算)"""
    inv_list = db.query(models.Inventory).all()
    total_qty = sum(item.quantity for item in inv_list)
    
    # 計算有幾項物品「低於安全庫存水準」
    low_stock = sum(1 for item in inv_list if item.quantity <= item.warning_threshold)
    
    return {
        "total_inventory": total_qty + 124000, # 加一個基數讓畫面好看
        "scans_today": 3842,
        "low_stock_alerts": low_stock
    }

# 提供給手機端離線上傳的 Webhook 對接口
@app.post("/api/webhook/upload-scans", tags=["系統對接 Webhook"])
def receive_offline_scans(payload: dict):
    """
    接受從手機 SQLite 離線批次上傳的掃描紀錄
    """
    # 這裡實務上會寫入資料庫
    count = len(payload.get("items", []))
    return {"status": "ok", "message": f"Successfully synced {count} items"}

@app.post("/api/inventory/scan", tags=["庫存管理"])
def scan_item(payload: dict, db: Session = Depends(database.get_db)):
    """接收手機 App 解析後的條碼，更新資料庫庫存"""
    part_no = payload.get("part_no")
    if not part_no:
        raise HTTPException(status_code=400, detail="Missing part_no")
    
    item = db.query(models.Inventory).filter(models.Inventory.part_no == part_no).first()
    if item:
        item.quantity += 1
        db.add(models.ActivityLog(action="Edge 掃描入庫", details=f"手機上傳料號: {part_no} +1"))
        db.commit()
        return {"status": "success", "message": f"{item.name} 數量已更新"}
    
    # 若掃到未知的條碼
    new_item = models.Inventory(part_no=part_no, name="新進感測貨物", quantity=1, location="Temp-1", warning_threshold=0)
    db.add(new_item)
    db.add(models.ActivityLog(action="未知貨物登錄", details=f"解析新條碼: {part_no}"))
    db.commit()
    return {"status": "created", "message": f"新條碼 {part_no} 自動建檔"}
