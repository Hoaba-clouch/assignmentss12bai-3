from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
from pydantic import BaseModel
from typing import Generator

# 1. Database Configuration
SQLALCHEMY_DATABASE_URL = "sqlite:///./sql_app.db"
# For sqlite, connect_args is needed for multithreaded requests
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 3. Model cho sẵn
class ShipmentModel(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True, index=True) # Added index=True for id
    tracking_code = Column(String(50), unique=True, nullable=False)
    receiver_name = Column(String(100), nullable=False)
    delivery_address = Column(String(255), nullable=False)

# Function to create tables
def create_all_tables():
    Base.metadata.create_all(bind=engine)

# 4. Schema cho sẵn
class ShipmentUpdate(BaseModel):
    receiver_name: str
    delivery_address: str

# Schema for creating a shipment (for initial data setup)
class ShipmentCreate(BaseModel):
    tracking_code: str
    receiver_name: str
    delivery_address: str

# Schema for reading a shipment (response model)
class ShipmentRead(BaseModel):
    id: int
    tracking_code: str
    receiver_name: str
    delivery_address: str

    class Config:
        orm_mode = True # To allow Pydantic to read ORM objects

# 5.1. Tạo hàm get_db()
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

app = FastAPI()

# Call create_all_tables on startup
@app.on_event("startup")
async def startup_event():
    create_all_tables()
    # Optional: add some initial data for testing if the database is empty
    db = SessionLocal()
    if db.query(ShipmentModel).count() == 0:
        print("Creating initial shipments...")
        shipment1 = ShipmentModel(tracking_code="TRK12345", receiver_name="John Doe", delivery_address="123 Main St")
        shipment2 = ShipmentModel(tracking_code="TRK67890", receiver_name="Jane Smith", delivery_address="456 Oak Ave")
        db.add(shipment1)
        db.add(shipment2)
        db.commit()
        db.refresh(shipment1)
        db.refresh(shipment2)
        print(f"Created shipment with ID: {shipment1.id} and {shipment2.id}")
    db.close()


# 5.2. Viết hàm Service Update
def update_shipment_service(db: Session, shipment_id: int, shipment_update: ShipmentUpdate) -> ShipmentModel:
    shipment = db.query(ShipmentModel).filter(ShipmentModel.id == shipment_id).first()

    if shipment is None:
        raise HTTPException(status_code=404, detail="Shipment not found")

    shipment.receiver_name = shipment_update.receiver_name
    shipment.delivery_address = shipment_update.delivery_address

    db.commit()
    db.refresh(shipment) # Refresh to get any updated fields from the database (e.g., timestamps if any)

    return shipment

# Endpoint to create shipments for testing purposes
@app.post("/shipments/", response_model=ShipmentRead)
def create_shipment(shipment: ShipmentCreate, db: Session = Depends(get_db)):
    db_shipment = ShipmentModel(
        tracking_code=shipment.tracking_code,
        receiver_name=shipment.receiver_name,
        delivery_address=shipment.delivery_address
    )
    db.add(db_shipment)
    db.commit()
    db.refresh(db_shipment)
    return db_shipment

# Endpoint to get all shipments for testing purposes
@app.get("/shipments/", response_model=list[ShipmentRead])
def get_all_shipments(db: Session = Depends(get_db)):
    return db.query(ShipmentModel).all()

# 5.3. Viết API gọi Service
@app.put("/shipments/{shipment_id}", response_model=ShipmentRead)
def update_shipment(
    shipment_id: int,
    shipment_update: ShipmentUpdate,
    db: Session = Depends(get_db)
):
    """
    Cập nhật thông tin người nhận và địa chỉ giao hàng của một đơn hàng.
    """
    updated_shipment = update_shipment_service(db, shipment_id, shipment_update)
    return updated_shipment
