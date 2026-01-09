from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_

from ..schemas.alert_schema import (
    Alert as AlertSchema,
    FinancialTip as FinancialTipSchema,
    BillReminder as BillReminderSchema,
    AlertType,
    AlertPriority
)
from src.db.models import Alert as AlertModel, BillReminder as BillReminderModel, FinancialTip as FinancialTipModel
from src.db.session import get_db
from src.services.alert_service import alert_service

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("/user/{user_id}")
async def get_user_alerts(
    user_id: int,
    alert_type: Optional[AlertType] = None,
    priority: Optional[AlertPriority] = None,
    db: Session = Depends(get_db)
):
    """Get all alerts for a user with optional filters"""
    query = db.query(AlertModel).filter(AlertModel.user_id == user_id)
    
    if alert_type:
        query = query.filter(AlertModel.alert_type == alert_type.value)
    if priority:
        query = query.filter(AlertModel.priority == priority.value)
    
    alerts = query.order_by(AlertModel.triggered_at.desc()).all()
    return alerts


@router.get("/{alert_id}")
async def get_alert(alert_id: int, db: Session = Depends(get_db)):
    """Get specific alert"""
    alert = db.query(AlertModel).filter(AlertModel.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.patch("/{alert_id}/read")
async def mark_alert_read(alert_id: int, db: Session = Depends(get_db)):
    """Mark alert as read"""
    success = alert_service.mark_alert_read(db, alert_id)
    if not success:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"message": "Alert marked as read"}


@router.patch("/{alert_id}/dismiss")
async def dismiss_alert(alert_id: int, db: Session = Depends(get_db)):
    """Dismiss alert"""
    success = alert_service.dismiss_alert(db, alert_id)
    if not success:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"message": "Alert dismissed"}


@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_alert(alert_id: int, db: Session = Depends(get_db)):
    """Delete alert"""
    alert = db.query(AlertModel).filter(AlertModel.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    db.delete(alert)
    db.commit()
    return None


@router.get("/user/{user_id}/tips")
async def get_financial_tips(
    user_id: int,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get financial tips for user"""
    query = db.query(FinancialTipModel).filter(
        (FinancialTipModel.user_id == user_id) | (FinancialTipModel.is_personalized == False)
    )
    
    if category:
        query = query.filter(FinancialTipModel.category == category)
    
    tips = query.order_by(FinancialTipModel.created_at.desc()).limit(10).all()
    return tips


@router.post("/user/{user_id}/tips", status_code=status.HTTP_201_CREATED)
async def create_financial_tip(user_id: int, tip: FinancialTipSchema, db: Session = Depends(get_db)):
    """Create a personalized financial tip"""
    tip_data = tip.model_dump()
    tip_data["user_id"] = user_id
    db_tip = FinancialTipModel(**tip_data)
    db.add(db_tip)
    db.commit()
    db.refresh(db_tip)
    return db_tip


@router.get("/user/{user_id}/bills")
async def get_bills(
    user_id: int,
    is_paid: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Get upcoming bills"""
    query = db.query(BillReminderModel).filter(BillReminderModel.user_id == user_id)
    
    if is_paid is not None:
        query = query.filter(BillReminderModel.is_paid == is_paid)
    
    bills = query.order_by(BillReminderModel.due_date).all()
    return bills


@router.post("/user/{user_id}/bills", status_code=status.HTTP_201_CREATED)
async def create_bill(user_id: int, bill: BillReminderSchema, db: Session = Depends(get_db)):
    """Add a new bill"""
    bill_data = bill.model_dump(exclude={"created_at", "updated_at"})
    db_bill = BillReminderModel(**bill_data)
    db.add(db_bill)
    db.commit()
    db.refresh(db_bill)
    return db_bill


@router.patch("/bills/{bill_id}/pay")
async def mark_bill_paid(bill_id: int, db: Session = Depends(get_db)):
    """Mark bill as paid"""
    bill = db.query(BillReminderModel).filter(BillReminderModel.id == bill_id).first()
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    
    bill.is_paid = True
    bill.paid_date = datetime.utcnow()
    bill.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Bill marked as paid"}


@router.delete("/bills/{bill_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_bill(bill_id: int, db: Session = Depends(get_db)):
    """Delete bill reminder"""
    bill = db.query(BillReminderModel).filter(BillReminderModel.id == bill_id).first()
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    
    db.delete(bill)
    db.commit()
    return None


# Squad 2: Smart Alerts - New Endpoints
@router.post("/user/{user_id}/check-alerts")
async def check_user_alerts(user_id: int, db: Session = Depends(get_db)):
    """Manually trigger alert check for all alert types"""
    results = {
        "budget_alerts": [],
        "bill_reminders": [],
        "unusual_activity": [],
        "savings_opportunities": []
    }
    
    # Check budget alerts
    budget_alerts = await alert_service.check_budget_alerts(db, user_id)
    results["budget_alerts"] = budget_alerts
    
    # Check bill reminders
    bill_reminders = await alert_service.check_bill_reminders(db, user_id)
    results["bill_reminders"] = bill_reminders
    
    # Detect unusual activity
    unusual = await alert_service.detect_unusual_activity(db, user_id)
    results["unusual_activity"] = unusual
    
    # Generate savings opportunities
    savings = await alert_service.generate_saving_opportunities(db, user_id)
    results["savings_opportunities"] = savings
    
    return {
        "message": "Alert check completed",
        "results": results,
        "total_new_alerts": len(budget_alerts) + len(bill_reminders) + len(unusual)
    }


@router.get("/user/{user_id}/active-alerts")
async def get_active_alerts_summary(user_id: int, db: Session = Depends(get_db)):
    """Get summary of active alerts"""
    summary = alert_service.get_active_alerts_summary(db, user_id)
    return summary
