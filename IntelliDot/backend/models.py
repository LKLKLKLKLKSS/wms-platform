from sqlalchemy import Boolean, Column, Integer, String, Float, DateTime, Text
from database import Base
import datetime

# ===================== 原有資料表 =====================

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    role = Column(String)  # admin/manager/staff/warehouse/procurement
    device_uuid = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    last_active = Column(String, default="剛剛")

class Inventory(Base):
    __tablename__ = "inventory"
    part_no = Column(String, primary_key=True, index=True)
    name = Column(String)
    quantity = Column(Integer, default=0)
    location = Column(String)
    warning_threshold = Column(Integer, default=10)
    unit = Column(String, default="個")
    category = Column(String, default="原材料")  # 原材料/成品/耗材

class ActivityLog(Base):
    __tablename__ = "activity_logs"
    log_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    action = Column(String)
    details = Column(String)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

# ===================== 公司設定 =====================

class Company(Base):
    """公司基本資料與系統設定（通用，每間公司自行設定）"""
    __tablename__ = "company"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, default="我的公司")
    tax_id = Column(String, default="")             # 統一編號
    contact_person = Column(String, default="")     # 聯絡人
    contact_phone = Column(String, default="")
    address = Column(String, default="")
    industry = Column(String, default="製造業")      # 產業別
    production_lines = Column(Text, default='["產線A","產線B","產線C"]')  # JSON
    low_stock_notify = Column(Boolean, default=True)
    purchase_approval_levels = Column(Integer, default=2)  # 幾層審核

# ===================== BOM 物料清單 =====================

class BOM(Base):
    """成品與原材料的對應關係（每間公司可自行維護）"""
    __tablename__ = "bom"
    id = Column(Integer, primary_key=True, autoincrement=True)
    product_sku = Column(String, index=True)    # 成品料號
    product_name = Column(String)               # 成品名稱
    material_sku = Column(String, index=True)   # 原材料料號（對應 Inventory）
    material_name = Column(String)              # 原材料名稱
    qty_per_unit = Column(Float, default=1.0)   # 每台成品需要多少
    unit = Column(String, default="個")
    is_required = Column(Boolean, default=True) # 必用料 or 選用料

# ===================== 生產工單 =====================

class WorkOrder(Base):
    """生產工單：收到客戶訂單後，由主管/業務建立"""
    __tablename__ = "work_orders"
    id = Column(String, primary_key=True)           # WO-2026-001
    customer = Column(String)                        # 客戶名稱
    product_sku = Column(String, index=True)         # 成品料號
    product_name = Column(String)                    # 成品名稱
    qty = Column(Integer)                            # 生產數量
    line = Column(String)                            # 指定產線
    due_date = Column(String)                        # 交期
    priority = Column(String, default="一般")        # 緊急/高/一般/低
    status = Column(String, default="待備料")
    # 狀態: 待備料 / 備料中 / 待確認收料 / 生產中 / 完成 / 取消
    completed_qty = Column(Integer, default=0)       # 已完成數量
    note = Column(Text, default="")
    created_by = Column(String, default="admin")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

# ===================== 領料單 =====================

class MaterialRequisition(Base):
    """領料單：一張工單產生一張領料單，交倉庫人員執行配發"""
    __tablename__ = "material_requisitions"
    id = Column(String, primary_key=True)           # MR-2026-001
    work_order_id = Column(String, index=True)       # 關聯工單
    work_order_name = Column(String)                 # 冗餘儲存，方便顯示
    target_line = Column(String)                     # 發料目標產線
    status = Column(String, default="待配發")
    # 狀態: 待配發 / 配發中 / 已完成 / 有缺料
    dispatched_by = Column(String, default="")       # 配發人員
    dispatched_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class RequisitionItem(Base):
    """領料單明細：每項原材料的需求與配發情況"""
    __tablename__ = "requisition_items"
    id = Column(Integer, primary_key=True, autoincrement=True)
    requisition_id = Column(String, index=True)     # 關聯領料單
    material_sku = Column(String)                   # 原材料料號
    material_name = Column(String)
    location = Column(String)                       # 儲位（從 Inventory 取）
    qty_required = Column(Integer)                  # 需求數量
    qty_dispatched = Column(Integer, default=0)     # 已配發數量
    is_confirmed = Column(Boolean, default=False)   # 倉庫是否已確認揀料

# ===================== 採購申請單 =====================

class PurchaseRequest(Base):
    """採購申請單：倉庫發現缺料時建立，走多層審核流程"""
    __tablename__ = "purchase_requests"
    id = Column(String, primary_key=True)           # PR-2026-001
    material_sku = Column(String)
    material_name = Column(String)
    qty_needed = Column(Integer)                    # 申請數量
    qty_in_stock = Column(Integer, default=0)       # 當時庫存量（記錄快照）
    unit_price = Column(Float, nullable=True)       # 報價（採購填入）
    supplier = Column(String, default="")           # 建議供應商
    reason = Column(Text)                           # 申請原因說明
    work_order_id = Column(String, default="")      # 關聯工單（可選）
    requester = Column(String)                      # 申請人（倉庫人員）
    reviewer = Column(String, default="")           # 審核人（主管）
    reviewer_note = Column(Text, default="")        # 審核意見
    procurement_note = Column(Text, default="")     # 採購確認備註
    expected_arrival = Column(String, default="")   # 預計到貨日
    status = Column(String, default="待審核")
    # 狀態: 待審核 / 主管已核准 / 主管退回 / 採購中 / 已到貨 / 結案
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
