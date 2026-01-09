import sys
import os

sys.path.append(os.getcwd())

from src.db.session import engine, Base
from src.db.models import User, UserProfile, Goal, FinancialSummaryRecord

def init_db():
    print("Connecting to the database engine...")
    Base.metadata.create_all(bind=engine)
    print("Database created successfully! Check for 'app.db' in this folder.")

if __name__ == "__main__":
    init_db()