import csv
import io
from datetime import date, timedelta
from flask import Blueprint, request, jsonify, Response
from flask_login import login_required, current_user
from sqlalchemy import func
from .extensions import db
from .api import parse_amount
from .models import Expense
from .models_extra import Income, SavingsGoal, SavingsContribution, RecurringTransaction

api_extra_bp = Blueprint("api_extra", __name__, url_prefix="/api")

def amount(value):
    return parse_amount(value)

def valid_date(value, default=None):
    try:
        return date.fromisoformat(str(value))
    except (ValueError, TypeError):
        return default

def owned(model, item_id):
    return model.query.filter_by(id=item_id, user_id=current_user.id).first()

@api_extra_bp.route("/income", methods=["GET", "POST"])
@login_required
def income_list():
    if request.method == "GET":
        rows = Income.query.filter_by(user_id=current_user.id).order_by(Income.income_date.desc(), Income.id.desc()).limit(500).all()
        return jsonify(incomes=[income_dict(x) for x in rows])
    d = request.get_json(silent=True) or {}
    a = amount(d.get("amount"))
    day = valid_date(d.get("date"))
    source = str(d.get("source", "")).strip()
    desc = str(d.get("description", "")).strip()
    if a is None or not day or not source or len(source) > 100 or not desc or len(desc) > 250:
        return jsonify(error="Enter a valid amount, date, source and description."), 400
    x = Income(user_id=current_user.id, source=source, description=desc, amount_paise=a, income_date=day)
    db.session.add(x)
    db.session.commit()
    return jsonify(income=income_dict(x)), 201

def income_dict(x):
    return {"id":x.id,"source":x.source,"description":x.description,"amount_paise":x.amount_paise,"amount":f"{x.amount_paise/100:.2f}","date":x.income_date.isoformat()}

@api_extra_bp.route("/income/<int:item_id>", methods=["PATCH","DELETE"])
@login_required
def income_item(item_id):
    x = owned(Income, item_id)
    if not x: return jsonify(error="Income record not found."), 404
    if request.method == "DELETE":
        db.session.delete(x); db.session.commit()
        return jsonify(message="Income deleted.")
    d = request.get_json(silent=True) or {}
    if "amount" in d:
        a=amount(d["amount"])
        if a is None: return jsonify(error="Invalid amount."),400
        x.amount_paise=a
    if "source" in d:
        s=str(d["source"]).strip()
        if not s or len(s)>100: return jsonify(error="Invalid source."),400
        x.source=s
    if "description" in d:
        s=str(d["description"]).strip()
        if not s or len(s)>250: return jsonify(error="Invalid description."),400
        x.description=s
    if "date" in d:
        day=valid_date(d["date"])
        if not day: return jsonify(error="Invalid date."),400
        x.income_date=day
    db.session.commit()
    return jsonify(income=income_dict(x))

@api_extra_bp.route("/savings-goals", methods=["GET","POST"])
@login_required
def goals():
    if request.method == "GET":
        rows=SavingsGoal.query.filter_by(user_id=current_user.id).order_by(SavingsGoal.id.desc()).all()
        return jsonify(goals=[goal_dict(x) for x in rows])
    d=request.get_json(silent=True) or {}
    name=str(d.get("name","")).strip()
    target=amount(d.get("target"))
    day=valid_date(d.get("target_date")) if d.get("target_date") else None
    if not name or len(name)>120 or target is None or (d.get("target_date") and not day):
        return jsonify(error="Enter a goal name, valid target and optional target date."),400
    x=SavingsGoal(user_id=current_user.id,name=name,target_paise=target,target_date=day)
    db.session.add(x); db.session.commit()
    return jsonify(goal=goal_dict(x)),201

def goal_dict(x):
    return {"id":x.id,"name":x.name,"target_paise":x.target_paise,"saved_paise":x.saved_paise,"remaining_paise":max(0,x.target_paise-x.saved_paise),"progress":round(min(100,x.saved_paise/x.target_paise*100),2),"target_date":x.target_date.isoformat() if x.target_date else None}

@api_extra_bp.route("/savings-goals/<int:item_id>",methods=["PATCH","DELETE"])
@login_required
def goal_item(item_id):
    x=owned(SavingsGoal,item_id)
    if not x: return jsonify(error="Savings goal not found."),404
    if request.method=="DELETE":
        SavingsContribution.query.filter_by(goal_id=x.id,user_id=current_user.id).delete()
        db.session.delete(x); db.session.commit()
        return jsonify(message="Goal deleted.")
    d=request.get_json(silent=True) or {}
    if "name" in d:
        name=str(d["name"]).strip()
        if not name or len(name)>120: return jsonify(error="Invalid goal name."),400
        x.name=name
    if "target" in d:
        a=amount(d["target"])
        if a is None: return jsonify(error="Invalid target."),400
        x.target_paise=a
    db.session.commit()
    return jsonify(goal=goal_dict(x))

@api_extra_bp.post("/savings-goals/<int:item_id>/contributions")
@login_required
def contribute(item_id):
    x=owned(SavingsGoal,item_id)
    if not x: return jsonify(error="Savings goal not found."),404
    d=request.get_json(silent=True) or {}
    a=amount(d.get("amount"))
    day=valid_date(d.get("date"),date.today())
    if a is None or not day: return jsonify(error="Invalid contribution."),400
    c=SavingsContribution(goal_id=x.id,user_id=current_user.id,amount_paise=a,contribution_date=day)
    x.saved_paise += a
    db.session.add(c); db.session.commit()
    return jsonify(goal=goal_dict(x),message="Contribution recorded."),201

@api_extra_bp.route("/recurring",methods=["GET","POST"])
@login_required
def recurring():
    if request.method=="GET":
        rows=RecurringTransaction.query.filter_by(user_id=current_user.id).order_by(RecurringTransaction.next_date).all()
        return jsonify(recurring=[recurring_dict(x) for x in rows])
    d=request.get_json(silent=True) or {}
    kind=d.get("kind")
    frequency=d.get("frequency")
    a=amount(d.get("amount"))
    day=valid_date(d.get("next_date"))
    desc=str(d.get("description","")).strip()
    if kind not in ("income","expense") or frequency not in ("daily","weekly","monthly","yearly") or a is None or not day or not desc or len(desc)>250:
        return jsonify(error="Invalid recurring transaction details."),400
    cat=None
    if kind=="expense":
        try:
            from .api import get_user_category
            cat=get_user_category(int(d.get("category_id")))
        except (ValueError,TypeError): pass
        if not cat: return jsonify(error="Select a valid expense category."),400
    source=str(d.get("source","")).strip() if kind=="income" else None
    x=RecurringTransaction(user_id=current_user.id,kind=kind,description=desc,amount_paise=a,category_id=cat.id if cat else None,source=source,frequency=frequency,next_date=day)
    db.session.add(x); db.session.commit()
    return jsonify(recurring=recurring_dict(x)),201

def recurring_dict(x):
    return {"id":x.id,"kind":x.kind,"description":x.description,"amount_paise":x.amount_paise,"amount":f"{x.amount_paise/100:.2f}","category_id":x.category_id,"source":x.source,"frequency":x.frequency,"next_date":x.next_date.isoformat(),"active":x.active}

@api_extra_bp.route("/recurring/<int:item_id>",methods=["PATCH","DELETE"])
@login_required
def recurring_item(item_id):
    x=owned(RecurringTransaction,item_id)
    if not x: return jsonify(error="Recurring transaction not found."),404
    if request.method=="DELETE":
        db.session.delete(x); db.session.commit()
        return jsonify(message="Recurring transaction deleted.")
    d=request.get_json(silent=True) or {}
    if "active" in d: x.active=bool(d["active"])
    if "next_date" in d:
        day=valid_date(d["next_date"])
        if not day: return jsonify(error="Invalid date."),400
        x.next_date=day
    if "amount" in d:
        a=amount(d["amount"])
        if a is None: return jsonify(error="Invalid amount."),400
        x.amount_paise=a
    db.session.commit()
    return jsonify(recurring=recurring_dict(x))

@api_extra_bp.get("/reports/summary")
@login_required
def report_summary():
    start=valid_date(request.args.get("start_date"),date(date.today().year,1,1))
    end=valid_date(request.args.get("end_date"),date.today())
    if not start or not end or start>end: return jsonify(error="Invalid report date range."),400
    expense=db.session.query(func.coalesce(func.sum(Expense.amount_paise),0)).filter(Expense.user_id==current_user.id,Expense.expense_date>=start,Expense.expense_date<=end).scalar()
    income=db.session.query(func.coalesce(func.sum(Income.amount_paise),0)).filter(Income.user_id==current_user.id,Income.income_date>=start,Income.income_date<=end).scalar()
    by_category=db.session.query(Expense.category_id,func.coalesce(func.sum(Expense.amount_paise),0)).filter(Expense.user_id==current_user.id,Expense.expense_date>=start,Expense.expense_date<=end).group_by(Expense.category_id).all()
    from .models import Category
    names={c.id:c.name for c in Category.query.filter(Category.id.in_([r[0] for r in by_category])).all()} if by_category else {}
    return jsonify(start_date=start.isoformat(),end_date=end.isoformat(),income_paise=int(income),expenses_paise=int(expense),balance_paise=int(income)-int(expense),category_breakdown=[{"category":names.get(cid,"Unknown"),"amount_paise":int(total)} for cid,total in by_category])

@api_extra_bp.get("/reports/export.csv")
@login_required
def export_csv():
    start=valid_date(request.args.get("start_date"),date(2000,1,1))
    end=valid_date(request.args.get("end_date"),date.today())
    if not start or not end or start>end: return jsonify(error="Invalid date range."),400
    out=io.StringIO()
    writer=csv.writer(out)
    writer.writerow(["Type","Date","Description","Category/Source","Amount INR"])
    for x in Expense.query.filter_by(user_id=current_user.id).filter(Expense.expense_date>=start,Expense.expense_date<=end).all():
        writer.writerow(["Expense",x.expense_date.isoformat(),x.description,x.category.name if x.category else "",f"{x.amount_paise/100:.2f}"])
    for x in Income.query.filter_by(user_id=current_user.id).filter(Income.income_date>=start,Income.income_date<=end).all():
        writer.writerow(["Income",x.income_date.isoformat(),x.description,x.source,f"{x.amount_paise/100:.2f}"])
    return Response(out.getvalue(),mimetype="text/csv",headers={"Content-Disposition":"attachment; filename=expense-manager-report.csv"})
