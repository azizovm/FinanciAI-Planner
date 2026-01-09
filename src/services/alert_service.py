"""
Alert Service
Squad 2: Budgeting & Expense Analysis

This service manages smart financial alerts including:
- Budget threshold warnings
- Bill payment reminders
- Unusual spending detection
- Financial tips generation
"""

from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_

from src.db.models import Alert, Budget, Expense, BillReminder, FinancialTip, User
from src.services.spending_analyzer import spending_analyzer
from src.services.budget_service import budget_service


class AlertService:
    """Service for generating and managing financial alerts"""
    
    def __init__(self):
        self.spending_analyzer = spending_analyzer
        self.budget_service = budget_service
    
    async def check_budget_alerts(
        self,
        db: Session,
        user_id: int
    ) -> List[Dict[str, Any]]:
        """
        Check all budgets and generate alerts for threshold breaches
        
        Args:
            db: Database session
            user_id: User identifier
            
        Returns:
            List of generated alerts
        """
        alerts_created = []
        
        # Detect overspending
        overspending = await self.spending_analyzer.detect_overspending(db, user_id)
        
        for item in overspending:
            # Check if alert already exists for this budget
            existing_alert = db.query(Alert).filter(
                and_(
                    Alert.user_id == user_id,
                    Alert.related_entity_type == "budget",
                    Alert.related_entity_id == item["budget_id"],
                    Alert.status == "active"
                )
            ).first()
            
            if existing_alert:
                continue  # Don't create duplicate alerts
            
            # Determine alert type and priority
            if item["alert_level"] == "critical":
                alert_type = "budget_exceeded"
                priority = "high"
                title = f"Budget Exceeded: {item['category'].title()}"
                message = f"You've spent ${item['spent']:.2f} of your ${item['allocated']:.2f} {item['category']} budget ({item['utilization_percentage']:.1f}%)."
            else:
                alert_type = "budget_warning"
                priority = "medium"
                title = f"Budget Warning: {item['category'].title()}"
                message = f"You've used {item['utilization_percentage']:.1f}% of your {item['category']} budget with {item['days_remaining']} days remaining."
            
            # Create alert
            alert = Alert(
                user_id=user_id,
                alert_type=alert_type,
                title=title,
                message=message,
                priority=priority,
                status="active",
                related_entity_type="budget",
                related_entity_id=item["budget_id"],
                amount=item["spent"],
                threshold_value=item["threshold"],
                triggered_at=datetime.utcnow(),
                expires_at=datetime.utcnow() + timedelta(days=7)
            )
            
            db.add(alert)
            alerts_created.append({
                "alert_type": alert_type,
                "category": item["category"],
                "message": message
            })
        
        db.commit()
        return alerts_created
    
    async def check_bill_reminders(
        self,
        db: Session,
        user_id: int
    ) -> List[Dict[str, Any]]:
        """
        Check for upcoming bills and create reminder alerts
        
        Args:
            db: Database session
            user_id: User identifier
            
        Returns:
            List of bill reminders created
        """
        reminders_created = []
        current_date = datetime.utcnow()
        
        # Get unpaid bills
        bills = db.query(BillReminder).filter(
            and_(
                BillReminder.user_id == user_id,
                BillReminder.is_paid == False,
                BillReminder.due_date > current_date
            )
        ).all()
        
        for bill in bills:
            days_until_due = (bill.due_date - current_date).days
            
            # Check if reminder should be sent
            if days_until_due <= bill.reminder_days_before:
                # Check if alert already exists
                existing_alert = db.query(Alert).filter(
                    and_(
                        Alert.user_id == user_id,
                        Alert.related_entity_type == "bill",
                        Alert.related_entity_id == bill.id,
                        Alert.status == "active"
                    )
                ).first()
                
                if existing_alert:
                    continue
                
                # Determine priority based on days remaining
                if days_until_due == 0:
                    priority = "urgent"
                    title = f"Bill Due Today: {bill.bill_name}"
                elif days_until_due == 1:
                    priority = "high"
                    title = f"Bill Due Tomorrow: {bill.bill_name}"
                else:
                    priority = "medium"
                    title = f"Upcoming Bill: {bill.bill_name}"
                
                message = f"{bill.bill_name} of ${bill.amount:.2f} is due on {bill.due_date.strftime('%B %d, %Y')} ({days_until_due} days)."
                
                # Create alert
                alert = Alert(
                    user_id=user_id,
                    alert_type="bill_due",
                    title=title,
                    message=message,
                    priority=priority,
                    status="active",
                    related_entity_type="bill",
                    related_entity_id=bill.id,
                    amount=bill.amount,
                    currency=bill.currency,
                    action_text="Mark as Paid",
                    triggered_at=current_date,
                    expires_at=bill.due_date + timedelta(days=1)
                )
                
                db.add(alert)
                reminders_created.append({
                    "bill_name": bill.bill_name,
                    "amount": bill.amount,
                    "due_date": bill.due_date.strftime('%Y-%m-%d'),
                    "days_until_due": days_until_due
                })
        
        db.commit()
        return reminders_created
    
    async def detect_unusual_activity(
        self,
        db: Session,
        user_id: int
    ) -> List[Dict[str, Any]]:
        """
        Detect and alert on unusual spending patterns
        
        Args:
            db: Database session
            user_id: User identifier
            
        Returns:
            List of unusual activity alerts
        """
        alerts_created = []
        
        # Get unusual spending patterns
        anomalies = await self.spending_analyzer.identify_unusual_spending(db, user_id)
        
        for anomaly in anomalies:
            # Only alert on significant anomalies
            if anomaly["severity"] != "high":
                continue
            
            # Check for existing alert
            existing_alert = db.query(Alert).filter(
                and_(
                    Alert.user_id == user_id,
                    Alert.alert_type == "unusual_spending",
                    Alert.message.contains(anomaly["category"]),
                    Alert.triggered_at >= datetime.utcnow() - timedelta(days=7)
                )
            ).first()
            
            if existing_alert:
                continue
            
            title = f"Unusual Spending: {anomaly['category'].title()}"
            message = f"Your {anomaly['category']} spending (${anomaly['current_spending']:.2f}) is {abs(anomaly['percentage_change']):.0f}% {'higher' if anomaly['percentage_change'] > 0 else 'lower'} than your average (${anomaly['average_spending']:.2f})."
            
            alert = Alert(
                user_id=user_id,
                alert_type="unusual_spending",
                title=title,
                message=message,
                priority="medium",
                status="active",
                amount=anomaly["current_spending"],
                threshold_value=anomaly["average_spending"],
                triggered_at=datetime.utcnow(),
                expires_at=datetime.utcnow() + timedelta(days=14)
            )
            
            db.add(alert)
            alerts_created.append({
                "category": anomaly["category"],
                "current": anomaly["current_spending"],
                "average": anomaly["average_spending"],
                "change": anomaly["percentage_change"]
            })
        
        db.commit()
        return alerts_created
    
    async def generate_saving_opportunities(
        self,
        db: Session,
        user_id: int
    ) -> List[Dict[str, Any]]:
        """
        Identify and alert on opportunities to save money
        
        Args:
            db: Database session
            user_id: User identifier
            
        Returns:
            List of savings opportunity alerts
        """
        opportunities = []
        
        # Get user's spending analysis
        analysis = await self.spending_analyzer.analyze_spending_habits(db, user_id)
        
        # Check for high non-essential spending
        if analysis.get("non_essential_spending", 0) > analysis.get("total_spent", 0) * 0.4:
            opportunities.append({
                "type": "reduce_non_essential",
                "title": "Savings Opportunity: Non-Essential Spending",
                "message": f"You spent ${analysis['non_essential_spending']:.2f} on non-essentials this month. Reducing by 20% could save ${analysis['non_essential_spending'] * 0.2:.2f}.",
                "potential_savings": analysis['non_essential_spending'] * 0.2
            })
        
        # Check for categories significantly over budget
        for category, status in analysis.get("budget_status", {}).items():
            if status == "exceeded":
                spending = analysis["spending_by_category"].get(category, 0)
                opportunities.append({
                    "type": "over_budget_category",
                    "title": f"Reduce {category.title()} Spending",
                    "message": f"You exceeded your {category} budget. Consider reducing by 15% to save ${spending * 0.15:.2f}.",
                    "potential_savings": spending * 0.15,
                    "category": category
                })
        
        return opportunities
    
    def create_alert(
        self,
        db: Session,
        alert_data: Dict[str, Any]
    ) -> Alert:
        """
        Create a custom alert
        
        Args:
            db: Database session
            alert_data: Alert information
            
        Returns:
            Created alert
        """
        alert = Alert(**alert_data)
        db.add(alert)
        db.commit()
        db.refresh(alert)
        return alert
    
    def mark_alert_read(
        self,
        db: Session,
        alert_id: int
    ) -> bool:
        """Mark an alert as read"""
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return False
        
        alert.status = "read"
        alert.read_at = datetime.utcnow()
        db.commit()
        return True
    
    def dismiss_alert(
        self,
        db: Session,
        alert_id: int
    ) -> bool:
        """Dismiss an alert"""
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return False
        
        alert.status = "dismissed"
        alert.dismissed_at = datetime.utcnow()
        db.commit()
        return True
    
    def get_active_alerts_summary(
        self,
        db: Session,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Get summary of active alerts for a user
        
        Args:
            db: Database session
            user_id: User identifier
            
        Returns:
            Summary of alerts
        """
        alerts = db.query(Alert).filter(
            and_(
                Alert.user_id == user_id,
                Alert.status == "active"
            )
        ).all()
        
        by_type = {}
        by_priority = {"low": 0, "medium": 0, "high": 0, "urgent": 0}
        
        for alert in alerts:
            # Count by type
            alert_type = alert.alert_type
            if alert_type not in by_type:
                by_type[alert_type] = 0
            by_type[alert_type] += 1
            
            # Count by priority
            by_priority[alert.priority] += 1
        
        return {
            "total_active": len(alerts),
            "by_type": by_type,
            "by_priority": by_priority,
            "urgent_count": by_priority["urgent"],
            "high_priority_count": by_priority["high"],
            "alerts": [
                {
                    "id": a.id,
                    "type": a.alert_type,
                    "title": a.title,
                    "priority": a.priority,
                    "triggered_at": a.triggered_at.isoformat()
                }
                for a in sorted(alerts, key=lambda x: (
                    {"urgent": 0, "high": 1, "medium": 2, "low": 3}[x.priority],
                    x.triggered_at
                ), reverse=True)[:5]
            ]
        }


# Singleton instance
alert_service = AlertService()
