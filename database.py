

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-2a80c548a3f148cebf20e0d348385b13-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEzNzE5NDgsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjMjBhLWMxMDEtNzg0Ny1hN2ZiLTJmM2Q4MzliNjAzNCJdfSwicnciOnsibnMiOlsiMDE5ZWMyMGEtYzEwMS03ODQ3LWE3ZmItMmYzZDgzOWI2MDM0Il19fSwicmlkIjoiMDhhYTJkYmYtODI5Yy00Y2NiLWFjMjQtZjM3ZjY1MTg2YzUzIn0.7I-tIK3GoOUChid6-r9hr6YbBYH0NG6u0E97cZOF5H8ntz-zhPY_nZBOOu8IyNIKB1I8AUoH1ytMtroVC2EFAA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

