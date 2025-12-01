import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from backend.app.db import Base 
from backend.app import models 

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

DATABASE_URL = os.getenv("postgre_url")

engine = create_engine(DATABASE_URL)
print("Creating tables...")
Base.metadata.create_all(bind=engine)
print("Done.")

