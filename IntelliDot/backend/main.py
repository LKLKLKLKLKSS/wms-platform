from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os, sys, json, datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

import models, database
from database import engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="PulseWMS API", version="2.0.0")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

@app.get("/")
async def read_index():
    return FileResponse(os.path.join(BASE_DIR, "index.html"))

app.mount("/styles", StaticFiles(directory=os.path.join(BASE_DIR, "styles")), name="styles")
app.mount("/scripts", StaticFiles(directory=os.path.join(BASE_DIR, "scripts")), name="scripts")
if os.path.exists(os.path.join(BASE_DIR, "assets")):
    app.mount("/assets", StaticFiles(directory=os.path.join(BASE_DIR, "assets")), name="assets")

@app.get("/{page}.html")
async def get_html_page(page: str):
    file_path = os.path.join(BASE_DIR, f"{page}.html")
    if os.path.exists(file_path):
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="Page not found")

# ============ 啟動初始化假資料 ============

def init_db(db: Session):
    if not db.query(models.User).first():
        db.add(models.User(id="EMP-001", name="David Lee", role="admin", device_uuid="A8E4-9B2F", is_active=True, last_active="剛剛"))
        db.add(models.User(id="EMP-042", name="Sarah Chen", role="staff", device_uuid="F1C2-88E1", is_active=True, last_active="3 分鐘前"))
        db.add(models.User(id="EMP-015", name="Michael Wang", role="manager", device_uuid="未綁定", is_active=False, last_active="2 天前"))

    if not db.query(models.Inventory).first():
        db.add(models.Inventory(part_no="SKU-8821", name="工業用散熱風扇葉片", quantity=45, location="A-1", warning_threshold=20, unit="個", category="原材料"))
        db.add(models.Inventory(part_no="SKU-9902", name="高效軸承", quantity=145, location="B-3", warning_threshold=50, unit="個", category="原材料"))
        db.add(models.Inventory(part_no="SKU-1022", name="控制電路板", quantity=14, location="C-2", warning_threshold=15, unit="片", category="原材料"))
        db.add(models.Inventory(part_no="SKU-3310", name="馬達轉子", quantity=80, location="B-1", warning_threshold=30, unit="個", category="原材料"))
        db.add(models.Inventory(part_no="SKU-5501", name="外殼鋁壓鑄件", quantity=60, location="D-4", warning_threshold=20, unit="個", category="原材料"))

    if not db.query(models.Company).first():
        db.add(models.Company(
            name="PulseWMS 示範公司",
            tax_id="12345678",
            contact_person="管理員",
            contact_phone="02-1234-5678",
            address="台北市信義區信義路五段7號",
            industry="製造業",
            production_lines='["產線A","產線B","產線C"]',
            purchase_approval_levels=2
        ))

    if not db.query(models.BOM).first():
        # 成品: PROD-F001 工業散熱風扇整機
        boms = [
            models.BOM(product_sku="PROD-F001", product_name="工業散熱風扇整機", material_sku="SKU-8821", material_name="散熱風扇葉片", qty_per_unit=3, unit="個"),
            models.BOM(product_sku="PROD-F001", product_name="工業散熱風扇整機", material_sku="SKU-9902", material_name="高效軸承", qty_per_unit=2, unit="個"),
            models.BOM(product_sku="PROD-F001", product_name="工業散熱風扇整機", material_sku="SKU-1022", material_name="控制電路板", qty_per_unit=1, unit="片"),
            models.BOM(product_sku="PROD-F001", product_name="工業散熱風扇整機", material_sku="SKU-3310", material_name="馬達轉子", qty_per_unit=1, unit="個"),
            models.BOM(product_sku="PROD-F001", product_name="工業散熱風扇整機", material_sku="SKU-5501", material_name="外殼鋁壓鑄件", qty_per_unit=1, unit="個"),
        ]
        for b in boms:
            db.add(b)

    if not db.query(models.WorkOrder).first():
        db.add(models.WorkOrder(id="WO-2026-001", customer="台積電股份有限公司", product_sku="PROD-F001", product_name="工業散熱風扇整機", qty=20, line="產線A", due_date="2026-05-15", priority="緊急", status="備料中"))
        db.add(models.WorkOrder(id="WO-2026-002", customer="聯發科技", product_sku="PROD-F001", product_name="工業散熱風扇整機", qty=10, line="產線B", due_date="2026-05-20", priority="一般", status="待備料"))

    if not db.query(models.MaterialRequisition).first():
        db.add(models.MaterialRequisition(id="MR-2026-001", work_order_id="WO-2026-001", work_order_name="工業散熱風扇整機 x20", target_line="產線A", status="配發中"))
        items = [
            models.RequisitionItem(requisition_id="MR-2026-001", material_sku="SKU-8821", material_name="散熱風扇葉片", location="A-1", qty_required=60, qty_dispatched=60, is_confirmed=True),
            models.RequisitionItem(requisition_id="MR-2026-001", material_sku="SKU-9902", material_name="高效軸承", location="B-3", qty_required=40, qty_dispatched=40, is_confirmed=True),
            models.RequisitionItem(requisition_id="MR-2026-001", material_sku="SKU-1022", material_name="控制電路板", location="C-2", qty_required=20, qty_dispatched=14, is_confirmed=False),
        ]
        for it in items:
            db.add(it)

    if not db.query(models.PurchaseRequest).first():
        db.add(models.PurchaseRequest(
            id="PR-2026-001", material_sku="SKU-1022", material_name="控制電路板",
            qty_needed=50, qty_in_stock=14, reason="生產工單 WO-2026-001 備料不足，需補充庫存",
            work_order_id="WO-2026-001", requester="Sarah Chen", status="待審核"
        ))

    db.commit()

@app.on_event("startup")
def startup_event():
    db = database.SessionLocal()
    init_db(db)
    db.close()

# ============ Pydantic Models ============

class UserOut(BaseModel):
    id: str; name: str; role: str; device_uuid: str; is_active: bool; last_active: str
    model_config = {"from_attributes": True}

class InvOut(BaseModel):
    part_no: str; name: str; quantity: int; location: str; warning_threshold: int; unit: str; category: str
    model_config = {"from_attributes": True}

# ============ 原有端點 ============

@app.get("/api/users", response_model=list[UserOut], tags=["人員管理"])
def get_users(db: Session = Depends(database.get_db)):
    return db.query(models.User).all()

@app.patch("/api/users/{user_id}/suspend", tags=["人員管理"])
def suspend_user(user_id: str, active: bool, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user: raise HTTPException(status_code=404, detail="User not found")
    user.is_active = active
    if not active: user.device_uuid = "Session已撤銷"
    db.commit()
    return {"message": "Success", "is_active": user.is_active}

@app.get("/api/inventory", response_model=list[InvOut], tags=["庫存管理"])
def get_inventory(db: Session = Depends(database.get_db)):
    return db.query(models.Inventory).all()

@app.get("/api/dashboard/stats", tags=["數據看板"])
def get_dashboard_summary(db: Session = Depends(database.get_db)):
    inv_list = db.query(models.Inventory).all()
    total_qty = sum(item.quantity for item in inv_list)
    low_stock = sum(1 for item in inv_list if item.quantity <= item.warning_threshold)
    pending_pr = db.query(models.PurchaseRequest).filter(models.PurchaseRequest.status == "待審核").count()
    active_wo = db.query(models.WorkOrder).filter(models.WorkOrder.status.in_(["待備料","備料中","生產中"])).count()
    return {"total_inventory": total_qty + 124000, "scans_today": 3842, "low_stock_alerts": low_stock,
            "pending_purchase_requests": pending_pr, "active_work_orders": active_wo}

@app.post("/api/inventory/scan", tags=["庫存管理"])
def scan_item(payload: dict, db: Session = Depends(database.get_db)):
    """掃描入庫：支援 quantity 參數（預設 1）、optional location"""
    part_no = payload.get("part_no")
    if not part_no: raise HTTPException(status_code=400, detail="Missing part_no")
    try:
        qty = int(payload.get("quantity", 1))
    except (ValueError, TypeError):
        qty = 1
    if qty < 1: qty = 1
    location = payload.get("location")  # optional

    item = db.query(models.Inventory).filter(models.Inventory.part_no == part_no).first()
    if item:
        item.quantity += qty
        if location:
            item.location = location
        db.add(models.ActivityLog(action="掃碼入庫", details=f"{part_no} +{qty} (新庫存:{item.quantity})"))
        db.commit()
        return {"status": "success", "message": f"{item.name} +{qty} (現有 {item.quantity})", "quantity": item.quantity, "name": item.name, "location": item.location}
    # 新條碼自動建檔
    new_item = models.Inventory(part_no=part_no, name="新進貨物", quantity=qty,
                                location=location or "Temp-1", warning_threshold=0, unit="個")
    db.add(new_item)
    db.add(models.ActivityLog(action="新條碼建檔", details=f"{part_no} 初始量 {qty}"))
    db.commit()
    return {"status": "created", "message": f"新條碼 {part_no} 建檔 (數量 {qty})", "quantity": qty, "name": "新進貨物", "location": new_item.location}

@app.get("/api/activity-logs", tags=["庫存管理"])
def get_activity_logs(scope: str = "today", action_filter: str = "", db: Session = Depends(database.get_db)):
    """查活動紀錄：scope=today/week/all，action_filter 可篩選 action 關鍵字"""
    q = db.query(models.ActivityLog).order_by(models.ActivityLog.timestamp.desc())
    if scope != "all":
        days = 7 if scope == "week" else 1
        cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=days)
        q = q.filter(models.ActivityLog.timestamp >= cutoff)
    if action_filter:
        q = q.filter(models.ActivityLog.action.contains(action_filter))
    logs = q.limit(100).all()
    return [{"log_id": l.log_id, "action": l.action, "details": l.details,
             "timestamp": l.timestamp.isoformat() if l.timestamp else None} for l in logs]

@app.post("/api/webhook/upload-scans", tags=["系統對接"])
def receive_offline_scans(payload: dict):
    count = len(payload.get("items", []))
    return {"status": "ok", "message": f"Successfully synced {count} items"}

# ============ 公司設定 API ============

@app.get("/api/company", tags=["公司設定"])
def get_company(db: Session = Depends(database.get_db)):
    c = db.query(models.Company).first()
    if not c: raise HTTPException(status_code=404, detail="No company found")
    return {**c.__dict__, "_sa_instance_state": None, "production_lines": json.loads(c.production_lines)}

@app.put("/api/company", tags=["公司設定"])
def update_company(payload: dict, db: Session = Depends(database.get_db)):
    c = db.query(models.Company).first()
    if not c: c = models.Company(); db.add(c)
    for k, v in payload.items():
        if k == "production_lines": v = json.dumps(v, ensure_ascii=False)
        if hasattr(c, k): setattr(c, k, v)
    db.commit()
    return {"message": "已儲存"}

# ============ BOM API ============

@app.get("/api/bom", tags=["BOM管理"])
def get_bom(db: Session = Depends(database.get_db)):
    items = db.query(models.BOM).all()
    return [{"id":b.id,"product_sku":b.product_sku,"product_name":b.product_name,"material_sku":b.material_sku,"material_name":b.material_name,"qty_per_unit":b.qty_per_unit,"unit":b.unit,"is_required":b.is_required} for b in items]

@app.post("/api/bom", tags=["BOM管理"])
def create_bom(payload: dict, db: Session = Depends(database.get_db)):
    b = models.BOM(**{k:v for k,v in payload.items() if hasattr(models.BOM, k)})
    db.add(b); db.commit(); db.refresh(b)
    return {"message": "已新增", "id": b.id}

@app.delete("/api/bom/{bom_id}", tags=["BOM管理"])
def delete_bom(bom_id: int, db: Session = Depends(database.get_db)):
    b = db.query(models.BOM).filter(models.BOM.id == bom_id).first()
    if not b: raise HTTPException(status_code=404, detail="Not found")
    db.delete(b); db.commit()
    return {"message": "已刪除"}

# ============ 生產工單 API ============

@app.get("/api/work-orders", tags=["生產工單"])
def get_work_orders(db: Session = Depends(database.get_db)):
    wos = db.query(models.WorkOrder).order_by(models.WorkOrder.created_at.desc()).all()
    return [{"id":w.id,"customer":w.customer,"product_sku":w.product_sku,"product_name":w.product_name,"qty":w.qty,"line":w.line,"due_date":w.due_date,"priority":w.priority,"status":w.status,"completed_qty":w.completed_qty,"note":w.note,"created_at":str(w.created_at)} for w in wos]

@app.post("/api/work-orders", tags=["生產工單"])
def create_work_order(payload: dict, db: Session = Depends(database.get_db)):
    count = db.query(models.WorkOrder).count() + 1
    wo_id = f"WO-{datetime.datetime.now().year}-{count:03d}"
    wo = models.WorkOrder(id=wo_id, **{k:v for k,v in payload.items() if hasattr(models.WorkOrder, k) and k != "id"})
    db.add(wo); db.commit()
    return {"message": "工單已建立", "id": wo_id}

@app.get("/api/work-orders/{wo_id}/bom-check", tags=["生產工單"])
def bom_check(wo_id: str, db: Session = Depends(database.get_db)):
    """BOM展料 + 庫存比對"""
    wo = db.query(models.WorkOrder).filter(models.WorkOrder.id == wo_id).first()
    if not wo: raise HTTPException(status_code=404, detail="工單不存在")
    boms = db.query(models.BOM).filter(models.BOM.product_sku == wo.product_sku).all()
    result = []
    for b in boms:
        needed = int(b.qty_per_unit * wo.qty)
        inv = db.query(models.Inventory).filter(models.Inventory.part_no == b.material_sku).first()
        in_stock = inv.quantity if inv else 0
        location = inv.location if inv else "未知"
        result.append({"material_sku":b.material_sku,"material_name":b.material_name,"qty_per_unit":b.qty_per_unit,"qty_needed":needed,"qty_in_stock":in_stock,"location":location,"unit":b.unit,"shortage": max(0, needed - in_stock),"sufficient": in_stock >= needed})
    return {"work_order_id": wo_id, "product_name": wo.product_name, "qty": wo.qty, "items": result}

@app.post("/api/work-orders/{wo_id}/create-requisition", tags=["生產工單"])
def create_requisition(wo_id: str, db: Session = Depends(database.get_db)):
    """工單轉領料單"""
    wo = db.query(models.WorkOrder).filter(models.WorkOrder.id == wo_id).first()
    if not wo: raise HTTPException(status_code=404, detail="工單不存在")
    count = db.query(models.MaterialRequisition).count() + 1
    mr_id = f"MR-{datetime.datetime.now().year}-{count:03d}"
    mr = models.MaterialRequisition(id=mr_id, work_order_id=wo_id, work_order_name=f"{wo.product_name} x{wo.qty}", target_line=wo.line)
    db.add(mr)
    boms = db.query(models.BOM).filter(models.BOM.product_sku == wo.product_sku).all()
    for b in boms:
        needed = int(b.qty_per_unit * wo.qty)
        inv = db.query(models.Inventory).filter(models.Inventory.part_no == b.material_sku).first()
        db.add(models.RequisitionItem(requisition_id=mr_id, material_sku=b.material_sku, material_name=b.material_name, location=inv.location if inv else "待確認", qty_required=needed))
    wo.status = "備料中"
    db.add(models.ActivityLog(action="開立領料單", details=f"工單 {wo_id} 開立 {mr_id}"))
    db.commit()
    return {"message": "領料單已開立", "requisition_id": mr_id}

@app.patch("/api/work-orders/{wo_id}/report", tags=["生產工單"])
def report_production(wo_id: str, payload: dict, db: Session = Depends(database.get_db)):
    wo = db.query(models.WorkOrder).filter(models.WorkOrder.id == wo_id).first()
    if not wo: raise HTTPException(status_code=404, detail="Not found")
    wo.completed_qty = payload.get("completed_qty", wo.completed_qty)
    if wo.completed_qty >= wo.qty: wo.status = "完成"
    db.commit()
    return {"message": "產量已更新"}

# ============ 領料單 API ============

@app.get("/api/requisitions", tags=["倉庫配發"])
def get_requisitions(db: Session = Depends(database.get_db)):
    mrs = db.query(models.MaterialRequisition).order_by(models.MaterialRequisition.created_at.desc()).all()
    result = []
    for mr in mrs:
        items = db.query(models.RequisitionItem).filter(models.RequisitionItem.requisition_id == mr.id).all()
        confirmed = sum(1 for i in items if i.is_confirmed)
        result.append({"id":mr.id,"work_order_id":mr.work_order_id,"work_order_name":mr.work_order_name,"target_line":mr.target_line,"status":mr.status,"dispatched_by":mr.dispatched_by,"created_at":str(mr.created_at),"total_items":len(items),"confirmed_items":confirmed,"items":[{"id":i.id,"material_sku":i.material_sku,"material_name":i.material_name,"location":i.location,"qty_required":i.qty_required,"qty_dispatched":i.qty_dispatched,"is_confirmed":i.is_confirmed} for i in items]})
    return result

@app.patch("/api/requisitions/{mr_id}/items/{item_id}/confirm", tags=["倉庫配發"])
def confirm_item(mr_id: str, item_id: int, db: Session = Depends(database.get_db)):
    item = db.query(models.RequisitionItem).filter(models.RequisitionItem.id == item_id, models.RequisitionItem.requisition_id == mr_id).first()
    if not item: raise HTTPException(status_code=404, detail="Not found")
    item.is_confirmed = not item.is_confirmed
    item.qty_dispatched = item.qty_required if item.is_confirmed else 0
    db.commit()
    return {"message": "已更新", "is_confirmed": item.is_confirmed}

@app.post("/api/requisitions/{mr_id}/dispatch", tags=["倉庫配發"])
def dispatch_requisition(mr_id: str, payload: dict, db: Session = Depends(database.get_db)):
    """執行發料：扣減庫存，更新工單狀態"""
    mr = db.query(models.MaterialRequisition).filter(models.MaterialRequisition.id == mr_id).first()
    if not mr: raise HTTPException(status_code=404, detail="Not found")
    items = db.query(models.RequisitionItem).filter(models.RequisitionItem.requisition_id == mr_id, models.RequisitionItem.is_confirmed == True).all()
    for item in items:
        inv = db.query(models.Inventory).filter(models.Inventory.part_no == item.material_sku).first()
        if inv: inv.quantity = max(0, inv.quantity - item.qty_dispatched)
    mr.status = "已完成"
    mr.dispatched_by = payload.get("dispatched_by", "倉庫人員")
    mr.dispatched_at = datetime.datetime.utcnow()
    wo = db.query(models.WorkOrder).filter(models.WorkOrder.id == mr.work_order_id).first()
    if wo: wo.status = "待確認收料"
    db.add(models.ActivityLog(action="倉庫發料完成", details=f"領料單 {mr_id} 發至 {mr.target_line}"))
    db.commit()
    return {"message": "發料完成，庫存已扣減"}

# ============ 採購申請 API ============

@app.get("/api/purchase-requests", tags=["採購審核"])
def get_purchase_requests(db: Session = Depends(database.get_db)):
    prs = db.query(models.PurchaseRequest).order_by(models.PurchaseRequest.created_at.desc()).all()
    return [{"id":p.id,"material_sku":p.material_sku,"material_name":p.material_name,"qty_needed":p.qty_needed,"qty_in_stock":p.qty_in_stock,"unit_price":p.unit_price,"supplier":p.supplier,"reason":p.reason,"work_order_id":p.work_order_id,"requester":p.requester,"reviewer":p.reviewer,"reviewer_note":p.reviewer_note,"procurement_note":p.procurement_note,"expected_arrival":p.expected_arrival,"status":p.status,"created_at":str(p.created_at)} for p in prs]

@app.post("/api/purchase-requests", tags=["採購審核"])
def create_purchase_request(payload: dict, db: Session = Depends(database.get_db)):
    count = db.query(models.PurchaseRequest).count() + 1
    pr_id = f"PR-{datetime.datetime.now().year}-{count:03d}"
    pr = models.PurchaseRequest(id=pr_id, **{k:v for k,v in payload.items() if hasattr(models.PurchaseRequest, k) and k != "id"})
    db.add(pr)
    db.add(models.ActivityLog(action="建立採購申請", details=f"{pr_id}: {payload.get('material_name')} x{payload.get('qty_needed')}"))
    db.commit()
    return {"message": "採購申請已送出", "id": pr_id}

@app.patch("/api/purchase-requests/{pr_id}/review", tags=["採購審核"])
def review_purchase_request(pr_id: str, payload: dict, db: Session = Depends(database.get_db)):
    """主管審核：approve / reject"""
    pr = db.query(models.PurchaseRequest).filter(models.PurchaseRequest.id == pr_id).first()
    if not pr: raise HTTPException(status_code=404, detail="Not found")
    action = payload.get("action")  # approve / reject
    pr.reviewer = payload.get("reviewer", "主管")
    pr.reviewer_note = payload.get("note", "")
    pr.status = "主管已核准" if action == "approve" else "主管退回"
    db.add(models.ActivityLog(action=f"採購審核:{pr.status}", details=f"{pr_id} by {pr.reviewer}"))
    db.commit()
    return {"message": f"審核完成: {pr.status}"}

@app.patch("/api/purchase-requests/{pr_id}/procurement", tags=["採購審核"])
def procurement_confirm(pr_id: str, payload: dict, db: Session = Depends(database.get_db)):
    """採購部門確認供應商、報價、預計到貨"""
    pr = db.query(models.PurchaseRequest).filter(models.PurchaseRequest.id == pr_id).first()
    if not pr: raise HTTPException(status_code=404, detail="Not found")
    pr.supplier = payload.get("supplier", "")
    pr.unit_price = payload.get("unit_price")
    pr.expected_arrival = payload.get("expected_arrival", "")
    pr.procurement_note = payload.get("note", "")
    pr.status = "採購中"
    db.commit()
    return {"message": "採購資訊已確認"}

@app.patch("/api/purchase-requests/{pr_id}/arrived", tags=["採購審核"])
def mark_arrived(pr_id: str, db: Session = Depends(database.get_db)):
    """確認到貨，自動更新庫存"""
    pr = db.query(models.PurchaseRequest).filter(models.PurchaseRequest.id == pr_id).first()
    if not pr: raise HTTPException(status_code=404, detail="Not found")
    inv = db.query(models.Inventory).filter(models.Inventory.part_no == pr.material_sku).first()
    if inv:
        inv.quantity += pr.qty_needed
    pr.status = "已到貨"
    db.add(models.ActivityLog(action="採購到貨入庫", details=f"{pr.material_name} +{pr.qty_needed}"))
    db.commit()
    return {"message": "到貨確認，庫存已更新"}

# ============ 產線 API ============

@app.get("/api/production-lines", tags=["產線看板"])
def get_production_lines(db: Session = Depends(database.get_db)):
    company = db.query(models.Company).first()
    lines = json.loads(company.production_lines) if company else ["產線A", "產線B", "產線C"]
    result = {}
    for line in lines:
        wos = db.query(models.WorkOrder).filter(models.WorkOrder.line == line).all()
        result[line] = [{"id":w.id,"customer":w.customer,"product_name":w.product_name,"qty":w.qty,"completed_qty":w.completed_qty,"due_date":w.due_date,"priority":w.priority,"status":w.status} for w in wos]
    return result

@app.patch("/api/work-orders/{wo_id}/receive", tags=["產線看板"])
def receive_materials(wo_id: str, db: Session = Depends(database.get_db)):
    wo = db.query(models.WorkOrder).filter(models.WorkOrder.id == wo_id).first()
    if not wo: raise HTTPException(status_code=404, detail="Not found")
    wo.status = "生產中"
    db.add(models.ActivityLog(action="產線確認收料", details=f"工單 {wo_id} 開始生產"))
    db.commit()
    return {"message": "已確認收料，工單進入生產中"}
