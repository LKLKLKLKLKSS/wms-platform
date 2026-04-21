from sqlalchemy import Boolean, Column, Integer, String, Float, DateTime
from database import Base
import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    role = Column(String) # admin/manager/staff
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

class ActivityLog(Base):
    __tablename__ = "activity_logs"
    log_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    action = Column(String) # e.g. 一次多重入庫 (5筆)
    details = Column(String)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
