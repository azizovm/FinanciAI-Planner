"""
Populate database with test data for Financial Summary testing
Creates data for 3 months: November 2025, December 2025, January 2026
"""

from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from src.db.session import SessionLocal
from src.db.models import User, UserProfile, Expense, Budget, Goal
from src.security.auth import auth_service
import random

def clear_test_data(db):
    """Clear existing test data for test user"""
    print("🗑️  Clearing existing test data...")
    test_user = db.query(User).filter(User.email == "test@example.com").first()
    if test_user:
        db.query(Expense).filter(Expense.user_id == test_user.id).delete()
        db.query(Budget).filter(Budget.user_id == test_user.id).delete()
        db.query(Goal).filter(Goal.user_id == test_user.id).delete()
        db.query(UserProfile).filter(UserProfile.user_id == test_user.id).delete()
        db.query(User).filter(User.id == test_user.id).delete()
        db.commit()
        print("✅ Cleared existing test data")

def create_test_user(db):
    """Create a test user"""
    print("👤 Creating test user...")
    user = User(
        email="test@example.com",
        full_name="Test User",
        date_of_birth=datetime(1994, 5, 15),
        phone_number="+1234567890",
        status="active",
        hashed_password=auth_service.get_password_hash("testpassword123")
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    print(f"✅ Created user: {user.full_name} (ID: {user.id})")
    return user

def create_user_profile(db, user_id):
    """Create user profile"""
    print("📝 Creating user profile...")
    profile = UserProfile(
        user_id=user_id,
        employment_status="employed",
        occupation="Software Engineer",
        marital_status="single",
        dependents=0,
        household_size=1,
        education_level="bachelor",
        primary_currency="USD",
        risk_tolerance="moderate",
        financial_literacy_level="intermediate",
        preferred_language="en",
        timezone="America/New_York",
        onboarding_completed=True,
        profile_completion_percentage=100.0
    )
    db.add(profile)
    db.commit()
    print("✅ Created user profile")
    return profile

def get_month_date(months_ago=0):
    """Get the first day of a month, N months ago"""
    today = datetime.now()
    target = today - relativedelta(months=months_ago)
    return target.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

def get_month_end(month_start):
    """Get the last day of a given month"""
    next_month = month_start + relativedelta(months=1)
    return next_month - timedelta(days=1)

def create_expenses_for_month(db, user_id, months_ago=0):
    """Create expenses for a specific month"""
    month_start = get_month_date(months_ago)
    month_name = month_start.strftime("%B %Y")
    print(f"💰 Creating expenses for {month_name}...")
    
    # Slight variation per month (-10% for 2 months ago, -5% for 1 month ago, 0% for current)
    variation = 1.0 - (months_ago * 0.05)
    
    base_expenses = [
        {"category": "rent", "amount": 1500, "description": "Monthly rent", "merchant": "Landlord", "essential": True, "vary": False},
        {"category": "groceries", "amount": 120, "description": "Grocery shopping", "merchant": "Whole Foods", "essential": True, "vary": True},
        {"category": "groceries", "amount": 95, "description": "Weekly groceries", "merchant": "Trader Joe's", "essential": True, "vary": True},
        {"category": "groceries", "amount": 110, "description": "Food shopping", "merchant": "Safeway", "essential": True, "vary": True},
        {"category": "groceries", "amount": 85, "description": "Grocery run", "merchant": "Target", "essential": True, "vary": True},
        {"category": "utilities", "amount": 80, "description": "Electricity", "merchant": "Power Co", "essential": True, "vary": True},
        {"category": "utilities", "amount": 60, "description": "Internet", "merchant": "ISP", "essential": True, "vary": False},
        {"category": "utilities", "amount": 45, "description": "Water", "merchant": "Water Co", "essential": True, "vary": True},
        {"category": "transportation", "amount": 120, "description": "Transit pass", "merchant": "Metro", "essential": True, "vary": False},
        {"category": "transportation", "amount": 50, "description": "Gas", "merchant": "Shell", "essential": True, "vary": True},
        {"category": "transportation", "amount": 25, "description": "Rideshare", "merchant": "Uber", "essential": False, "vary": True},
        {"category": "entertainment", "amount": 60, "description": "Concert", "merchant": "Ticketmaster", "essential": False, "vary": True},
        {"category": "entertainment", "amount": 45, "description": "Movies", "merchant": "AMC", "essential": False, "vary": True},
        {"category": "entertainment", "amount": 80, "description": "Dinner out", "merchant": "Restaurant", "essential": False, "vary": True},
        {"category": "entertainment", "amount": 120, "description": "Weekend fun", "merchant": "Various", "essential": False, "vary": True},
        {"category": "entertainment", "amount": 50, "description": "Streaming", "merchant": "Netflix", "essential": False, "vary": False},
        {"category": "dining", "amount": 35, "description": "Lunch", "merchant": "Cafe", "essential": False, "vary": True},
        {"category": "dining", "amount": 45, "description": "Dinner", "merchant": "Restaurant", "essential": False, "vary": True},
        {"category": "dining", "amount": 25, "description": "Coffee", "merchant": "Starbucks", "essential": False, "vary": True},
        {"category": "healthcare", "amount": 150, "description": "Insurance", "merchant": "Insurance Co", "essential": True, "vary": False},
        {"category": "healthcare", "amount": 40, "description": "Pharmacy", "merchant": "CVS", "essential": True, "vary": True},
        {"category": "shopping", "amount": 90, "description": "Shoes", "merchant": "Nike", "essential": False, "vary": True},
        {"category": "shopping", "amount": 65, "description": "Clothing", "merchant": "H&M", "essential": False, "vary": True},
        {"category": "personal_care", "amount": 45, "description": "Haircut", "merchant": "Salon", "essential": False, "vary": True},
        {"category": "personal_care", "amount": 30, "description": "Toiletries", "merchant": "Drugstore", "essential": True, "vary": True},
    ]
    
    expenses = []
    for i, exp in enumerate(base_expenses):
        days_offset = (i * 2) % 28
        expense_date = month_start + timedelta(days=days_offset)
        
        amount = exp["amount"]
        if exp.get("vary", True):
            amount = amount * variation
        
        expense = Expense(
            user_id=user_id,
            amount=round(amount, 2),
            category=exp["category"],
            description=exp["description"],
            date=expense_date,
            payment_method=random.choice(["credit_card", "debit_card", "cash"]),
            currency="USD",
            merchant=exp["merchant"],
            is_essential=exp["essential"]
        )
        expenses.append(expense)
        db.add(expense)
    
    db.commit()
    total = sum(e.amount for e in expenses)
    print(f"✅ Created {len(expenses)} expenses (Total: ${total:.2f})")
    return expenses

def create_budgets_for_month(db, user_id, months_ago=0):
    """Create budgets for a specific month"""
    month_start = get_month_date(months_ago)
    month_end = get_month_end(month_start)
    month_name = month_start.strftime("%B %Y")
    print(f"📊 Creating budgets for {month_name}...")
    
    budget_categories = [
        {"category": "groceries", "allocated_amount": 450},
        {"category": "transportation", "allocated_amount": 250},
        {"category": "entertainment", "allocated_amount": 300},
        {"category": "dining", "allocated_amount": 150},
        {"category": "shopping", "allocated_amount": 200},
        {"category": "utilities", "allocated_amount": 200},
        {"category": "healthcare", "allocated_amount": 200},
        {"category": "personal_care", "allocated_amount": 100},
    ]
    
    budgets = []
    for budget_info in budget_categories:
        budget = Budget(
            user_id=user_id,
            category=budget_info["category"],
            allocated_amount=budget_info["allocated_amount"],
            spent_amount=0,
            period="monthly",
            start_date=month_start,
            end_date=month_end,
            currency="USD",
            status="active",
            is_flexible=True,
            rollover_unused=False,
            alert_threshold=80.0
        )
        budgets.append(budget)
        db.add(budget)
    
    db.commit()
    print(f"✅ Created {len(budgets)} budgets")
    return budgets

def create_goals(db, user_id):
    """Create financial goals (same across all months)"""
    print("🎯 Creating financial goals...")
    
    goals_data = [
        {
            "title": "Emergency Fund",
            "description": "Build 6 months emergency fund",
            "category": "emergency_fund",
            "target_amount": 15000,
            "current_amount": 8500,
            "target_date": datetime(2026, 12, 31),
            "priority": "high",
            "monthly_contribution": 500
        },
        {
            "title": "Home Down Payment",
            "description": "Save 20% down payment",
            "category": "savings",
            "target_amount": 60000,
            "current_amount": 12000,
            "target_date": datetime(2028, 6, 30),
            "priority": "high",
            "monthly_contribution": 800
        },
        {
            "title": "Retirement Fund",
            "description": "Build retirement savings",
            "category": "retirement",
            "target_amount": 100000,
            "current_amount": 25000,
            "target_date": datetime(2040, 12, 31),
            "priority": "medium",
            "monthly_contribution": 400
        },
        {
            "title": "European Vacation",
            "description": "2-week trip to Europe",
            "category": "travel",
            "target_amount": 5000,
            "current_amount": 1800,
            "target_date": datetime(2026, 8, 15),
            "priority": "low",
            "monthly_contribution": 300
        },
        {
            "title": "New Car Fund",
            "description": "Save for reliable car",
            "category": "savings",
            "target_amount": 20000,
            "current_amount": 5500,
            "target_date": datetime(2027, 3, 31),
            "priority": "medium",
            "monthly_contribution": 600
        }
    ]
    
    goals = []
    for goal_data in goals_data:
        goal = Goal(
            user_id=user_id,
            title=goal_data["title"],
            description=goal_data["description"],
            category=goal_data["category"],
            target_amount=goal_data["target_amount"],
            current_amount=goal_data["current_amount"],
            target_date=goal_data["target_date"],
            priority=goal_data["priority"],
            is_completed=False,
            currency="USD",
            monthly_contribution=goal_data["monthly_contribution"],
            notes="Auto contribution"
        )
        goals.append(goal)
        db.add(goal)
    
    db.commit()
    print(f"✅ Created {len(goals)} goals")
    return goals

def main():
    """Main function to populate test data for 3 months"""
    print("\n🚀 Starting database population (3 months)...\n")
    
    db = SessionLocal()
    
    try:
        # Clear existing test data
        clear_test_data(db)
        
        # Create test user and profile
        user = create_test_user(db)
        create_user_profile(db, user.id)
        
        # Create data for 3 months
        print("\n📅 Populating 3 months of data...\n")
        
        all_expenses = []
        all_budgets = []
        
        # November 2025 (2 months ago)
        expenses_nov = create_expenses_for_month(db, user.id, months_ago=2)
        budgets_nov = create_budgets_for_month(db, user.id, months_ago=2)
        all_expenses.extend(expenses_nov)
        all_budgets.extend(budgets_nov)
        print()
        
        # December 2025 (1 month ago)
        expenses_dec = create_expenses_for_month(db, user.id, months_ago=1)
        budgets_dec = create_budgets_for_month(db, user.id, months_ago=1)
        all_expenses.extend(expenses_dec)
        all_budgets.extend(budgets_dec)
        print()
        
        # January 2026 (current month)
        expenses_jan = create_expenses_for_month(db, user.id, months_ago=0)
        budgets_jan = create_budgets_for_month(db, user.id, months_ago=0)
        all_expenses.extend(expenses_jan)
        all_budgets.extend(budgets_jan)
        print()
        
        # Create goals
        goals = create_goals(db, user.id)
        
        print("\n" + "="*70)
        print("✅ DATABASE POPULATED SUCCESSFULLY!")
        print("="*70)
        print(f"\n📧 Test User Email: test@example.com")
        print(f"🔑 Password: testpassword123")
        print(f"🆔 User ID: {user.id}")
        print(f"\n📊 Summary:")
        print(f"   - {len(all_expenses)} total expenses across 3 months")
        print(f"   - {len(all_budgets)} total budgets (3 months)")
        print(f"   - {len(goals)} financial goals")
        print(f"\n💡 Test financial summaries with:")
        print(f"   POST /users/{user.id}/financial-summary?period=November%202025")
        print(f"   POST /users/{user.id}/financial-summary?period=December%202025")
        print(f"   POST /users/{user.id}/financial-summary?period=January%202026")
        print("\n" + "="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    main()
