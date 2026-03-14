from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
import pandas as pd
from datetime import datetime

Base = declarative_base()

class Phone(Base):
    __tablename__ = 'phones'
    id = Column(Integer, primary_key=True, autoincrement=True)
    phone_name = Column(String, nullable=False)
    brand = Column(String)
    ram = Column(Integer)
    storage = Column(Integer)
    processor = Column(String)
    release_year = Column(Integer)

class Store(Base):
    __tablename__ = 'stores'
    id = Column(Integer, primary_key=True, autoincrement=True)
    store_name = Column(String, unique=True, nullable=False)
    country = Column(String)

class PriceHistory(Base):
    __tablename__ = 'price_history'
    id = Column(Integer, primary_key=True, autoincrement=True)
    phone_id = Column(Integer)
    store_id = Column(Integer)
    price = Column(Float)
    currency = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

engine = create_engine('sqlite:///data/smartphone_tracker.db')

def setup_db():
    Base.metadata.create_all(engine)
    print("Database tables created successfully at data/smartphone_tracker.db")

def ingest_data(csv_path="data/raw/smartphones.csv"):
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"File {csv_path} not found. Run sample generator first.")
        return

    Session = sessionmaker(bind=engine)
    session = Session()

    print("Ingesting data into SQLite...")
    # Get unique stores
    stores_df = df[['store_name', 'country']].drop_duplicates()
    store_map = {}
    for _, row in stores_df.iterrows():
        store = session.query(Store).filter_by(store_name=row['store_name']).first()
        if not store:
            store = Store(store_name=row['store_name'], country=row['country'])
            session.add(store)
            session.commit()
            session.refresh(store)
        store_map[row['store_name']] = store.id

    # Add phones and price history
    for _, row in df.iterrows():
        # Check if phone exists (simplistic check based on name + ram + storage)
        phone = session.query(Phone).filter_by(
            phone_name=row['phone_name'], 
            ram=row['ram'] if pd.notna(row['ram']) else None, 
            storage=row['storage']
        ).first()
        
        if not phone:
            phone_ram = int(row['ram']) if pd.notna(row['ram']) else None
            phone = Phone(
                phone_name=row['phone_name'],
                brand=row['brand'],
                ram=phone_ram,
                storage=row['storage'],
                processor=row['processor'],
                release_year=row['release_year']
            )
            session.add(phone)
            session.commit()
            session.refresh(phone)
            
        # Parse timestamp safely
        try:
            ts = datetime.strptime(row['timestamp'], '%Y-%m-%d %H:%M:%S')
        except:
            ts = datetime.utcnow()
            
        history = PriceHistory(
            phone_id=phone.id,
            store_id=store_map[row['store_name']],
            price=row['price'],
            currency=row['currency'],
            timestamp=ts
        )
        session.add(history)

    session.commit()
    session.close()
    print("Data ingestion complete.")

if __name__ == "__main__":
    import os
    os.makedirs("data", exist_ok=True)
    setup_db()
    ingest_data()
