from datetime import datetime, timezone
from .extensions import db

def extra_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)

class Income(db.Model):
    __tablename__ = "incomes"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    source = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(250), nullable=False)
    amount_paise = db.Column(db.Integer, nullable=False)
    income_date = db.Column(db.Date, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=extra_now, nullable=False)

class SavingsGoal(db.Model):
    __tablename__ = "savings_goals"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    target_paise = db.Column(db.Integer, nullable=False)
    saved_paise = db.Column(db.Integer, nullable=False, default=0)
    target_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=extra_now, nullable=False)

class SavingsContribution(db.Model):
    __tablename__ = "savings_contributions"
    id = db.Column(db.Integer, primary_key=True)
    goal_id = db.Column(db.Integer, db.ForeignKey("savings_goals.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    amount_paise = db.Column(db.Integer, nullable=False)
    contribution_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=extra_now, nullable=False)

class RecurringTransaction(db.Model):
    __tablename__ = "recurring_transactions"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    kind = db.Column(db.String(10), nullable=False)
    description = db.Column(db.String(250), nullable=False)
    amount_paise = db.Column(db.Integer, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    source = db.Column(db.String(100), nullable=True)
    frequency = db.Column(db.String(10), nullable=False)
    next_date = db.Column(db.Date, nullable=False)
    active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=extra_now, nullable=False)
