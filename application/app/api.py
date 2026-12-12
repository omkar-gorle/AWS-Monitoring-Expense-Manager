from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from functools import wraps

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from sqlalchemy import or_, func
from sqlalchemy.exc import IntegrityError

from .extensions import db
from .models import Category, Expense, Budget

api_bp = Blueprint("api", __name__, url_prefix="/api")


def admin_required(function):
    @wraps(function)
    @login_required
    def decorated(*args, **kwargs):
        if current_user.role != "admin":
            return jsonify(error="Administrator access required."), 403
        return function(*args, **kwargs)
    return decorated


def parse_amount(value):
    try:
        amount = Decimal(str(value))
        if not amount.is_finite() or amount <= 0:
            return None
        if amount > Decimal("1000000000"):
            return None

        paise = (amount * 100).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP
        )
        return int(paise)
    except (InvalidOperation, ValueError, TypeError):
        return None


def get_user_category(category_id):
    return Category.query.filter(
        Category.id == category_id,
        or_(
            Category.user_id.is_(None),
            Category.user_id == current_user.id
        ),
        Category.kind == "expense"
    ).first()


@api_bp.get("/categories")
@login_required
def categories():
    items = Category.query.filter(
        Category.kind == "expense",
        or_(
            Category.user_id.is_(None),
            Category.user_id == current_user.id
        )
    ).order_by(Category.name).all()

    return jsonify(categories=[
        {"id": item.id, "name": item.name}
        for item in items
    ])


@api_bp.get("/expenses")
@login_required
def list_expenses():
    query = Expense.query.filter_by(user_id=current_user.id)

    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    try:
        if start_date:
            query = query.filter(
                Expense.expense_date >= date.fromisoformat(start_date)
            )
        if end_date:
            query = query.filter(
                Expense.expense_date <= date.fromisoformat(end_date)
            )
    except ValueError:
        return jsonify(error="Dates must use YYYY-MM-DD format."), 400

    items = query.order_by(
        Expense.expense_date.desc(),
        Expense.id.desc()
    ).limit(200).all()

    return jsonify(expenses=[item.to_dict() for item in items])


@api_bp.post("/expenses")
@login_required
def create_expense():
    data = request.get_json(silent=True) or {}

    amount_paise = parse_amount(data.get("amount"))
    description = str(data.get("description", "")).strip()

    try:
        expense_date = date.fromisoformat(str(data.get("date", "")))
    except ValueError:
        return jsonify(error="Enter a valid expense date (YYYY-MM-DD)."), 400

    try:
        category_id = int(data.get("category_id"))
    except (ValueError, TypeError):
        return jsonify(error="Select a valid category."), 400

    category = get_user_category(category_id)

    if amount_paise is None:
        return jsonify(error="Enter a valid positive amount."), 400

    if not description or len(description) > 250:
        return jsonify(error="Description must contain 1 to 250 characters."), 400

    if not category:
        return jsonify(error="Invalid expense category."), 400

    expense = Expense(
        user_id=current_user.id,
        category_id=category.id,
        amount_paise=amount_paise,
        description=description,
        expense_date=expense_date
    )

    db.session.add(expense)
    db.session.commit()

    return jsonify(
        message="Expense created successfully.",
        expense=expense.to_dict()
    ), 201


@api_bp.patch("/expenses/<int:expense_id>")
@login_required
def update_expense(expense_id):
    expense = Expense.query.filter_by(
        id=expense_id,
        user_id=current_user.id
    ).first()

    if not expense:
        return jsonify(error="Expense not found."), 404

    data = request.get_json(silent=True) or {}

    if "amount" in data:
        amount_paise = parse_amount(data["amount"])
        if amount_paise is None:
            return jsonify(error="Enter a valid positive amount."), 400
        expense.amount_paise = amount_paise

    if "description" in data:
        description = str(data["description"]).strip()
        if not description or len(description) > 250:
            return jsonify(error="Invalid description."), 400
        expense.description = description

    if "date" in data:
        try:
            expense.expense_date = date.fromisoformat(str(data["date"]))
        except ValueError:
            return jsonify(error="Invalid date."), 400

    if "category_id" in data:
        try:
            category = get_user_category(int(data["category_id"]))
        except (ValueError, TypeError):
            category = None

        if not category:
            return jsonify(error="Invalid expense category."), 400
        expense.category_id = category.id

    db.session.commit()

    return jsonify(
        message="Expense updated successfully.",
        expense=expense.to_dict()
    )


@api_bp.delete("/expenses/<int:expense_id>")
@login_required
def delete_expense(expense_id):
    expense = Expense.query.filter_by(
        id=expense_id,
        user_id=current_user.id
    ).first()

    if not expense:
        return jsonify(error="Expense not found."), 404

    db.session.delete(expense)
    db.session.commit()

    return jsonify(message="Expense deleted successfully.")


@api_bp.get("/admin/check")
@admin_required
def admin_check():
    return jsonify(message="Administrator access confirmed.")


def parse_budget_month(value):
    """Parse a YYYY-MM value and return the first day of that month."""
    if not isinstance(value, str):
        return None

    if (
        len(value) != 7
        or value[4] != "-"
        or not value[:4].isdigit()
        or not value[5:].isdigit()
    ):
        return None

    try:
        return date(int(value[:4]), int(value[5:]), 1)
    except ValueError:
        return None


def budget_response(budget, actual_paise, category_name=None):
    remaining_paise = budget.amount_paise - actual_paise
    percent_used = round(
        (actual_paise / budget.amount_paise) * 100, 2
    )

    return {
        "id": budget.id,
        "month": budget.budget_month.strftime("%Y-%m"),
        "category_id": budget.category_id,
        "category": category_name,
        "amount_paise": budget.amount_paise,
        "amount": f"{budget.amount_paise / 100:.2f}",
        "actual_spent_paise": actual_paise,
        "actual_spent": f"{actual_paise / 100:.2f}",
        "remaining_paise": remaining_paise,
        "remaining": f"{remaining_paise / 100:.2f}",
        "percent_used": percent_used,
        "status": "over_budget" if remaining_paise < 0 else "within_budget"
    }


@api_bp.get("/budgets")
@login_required
def list_budgets():
    month_text = request.args.get("month") or date.today().strftime("%Y-%m")
    budget_month = parse_budget_month(month_text)

    if not budget_month:
        return jsonify(error="Month must use YYYY-MM format."), 400

    if budget_month.month == 12:
        next_month = date(budget_month.year + 1, 1, 1)
    else:
        next_month = date(budget_month.year, budget_month.month + 1, 1)

    budgets = Budget.query.filter_by(
        user_id=current_user.id,
        budget_month=budget_month
    ).order_by(Budget.category_id.isnot(None), Budget.category_id).all()

    spending_rows = db.session.query(
        Expense.category_id,
        func.sum(Expense.amount_paise)
    ).filter(
        Expense.user_id == current_user.id,
        Expense.expense_date >= budget_month,
        Expense.expense_date < next_month
    ).group_by(Expense.category_id).all()

    category_spending = {
        category_id: int(total or 0)
        for category_id, total in spending_rows
    }

    category_ids = [
        budget.category_id
        for budget in budgets
        if budget.category_id is not None
    ]

    category_names = {}
    if category_ids:
        category_names = {
            category.id: category.name
            for category in Category.query.filter(
                Category.id.in_(category_ids)
            ).all()
        }

    overall_spending = sum(category_spending.values())

    items = []
    for budget in budgets:
        if budget.category_id is None:
            actual = overall_spending
            name = None
        else:
            actual = category_spending.get(budget.category_id, 0)
            name = category_names.get(budget.category_id)

        items.append(budget_response(budget, actual, name))

    return jsonify(month=month_text, budgets=items)


@api_bp.post("/budgets")
@login_required
def create_budget():
    data = request.get_json(silent=True) or {}

    amount_paise = parse_amount(data.get("amount"))
    if amount_paise is None:
        return jsonify(error="Enter a valid positive budget amount."), 400

    month_text = data.get("month") or date.today().strftime("%Y-%m")
    budget_month = parse_budget_month(month_text)

    if not budget_month:
        return jsonify(error="Month must use YYYY-MM format."), 400

    category = None
    category_id = data.get("category_id")

    if category_id is not None:
        try:
            category_id = int(category_id)
        except (ValueError, TypeError):
            return jsonify(error="Select a valid category."), 400

        category = get_user_category(category_id)
        if not category:
            return jsonify(error="Invalid expense category."), 400

    budget = Budget(
        user_id=current_user.id,
        category_id=category.id if category else None,
        budget_month=budget_month,
        amount_paise=amount_paise
    )

    db.session.add(budget)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(
            error="A budget already exists for this category and month."
        ), 409

    actual = db.session.query(
        func.coalesce(func.sum(Expense.amount_paise), 0)
    ).filter(
        Expense.user_id == current_user.id,
        Expense.expense_date >= budget_month,
        Expense.expense_date < (
            date(budget_month.year + 1, 1, 1)
            if budget_month.month == 12
            else date(budget_month.year, budget_month.month + 1, 1)
        ),
        *([Expense.category_id == category.id] if category else [])
    ).scalar()

    return jsonify(
        message="Budget created successfully.",
        budget=budget_response(budget, int(actual or 0), category.name if category else None)
    ), 201


@api_bp.patch("/budgets/<int:budget_id>")
@login_required
def update_budget(budget_id):
    budget = Budget.query.filter_by(
        id=budget_id,
        user_id=current_user.id
    ).first()

    if not budget:
        return jsonify(error="Budget not found."), 404

    data = request.get_json(silent=True) or {}
    amount_paise = parse_amount(data.get("amount"))

    if amount_paise is None:
        return jsonify(error="Enter a valid positive budget amount."), 400

    budget.amount_paise = amount_paise

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Unable to update this budget."), 409

    category = (
        Category.query.filter_by(id=budget.category_id).first()
        if budget.category_id is not None else None
    )

    next_month = (
        date(budget.budget_month.year + 1, 1, 1)
        if budget.budget_month.month == 12
        else date(budget.budget_month.year, budget.budget_month.month + 1, 1)
    )

    spending_query = db.session.query(
        func.coalesce(func.sum(Expense.amount_paise), 0)
    ).filter(
        Expense.user_id == current_user.id,
        Expense.expense_date >= budget.budget_month,
        Expense.expense_date < next_month
    )

    if budget.category_id is not None:
        spending_query = spending_query.filter(
            Expense.category_id == budget.category_id
        )

    actual = int(spending_query.scalar() or 0)

    return jsonify(
        message="Budget updated successfully.",
        budget=budget_response(budget, actual, category.name if category else None)
    )


@api_bp.delete("/budgets/<int:budget_id>")
@login_required
def delete_budget(budget_id):
    budget = Budget.query.filter_by(
        id=budget_id,
        user_id=current_user.id
    ).first()

    if not budget:
        return jsonify(error="Budget not found."), 404

    db.session.delete(budget)
    db.session.commit()

    return jsonify(message="Budget deleted successfully.")
