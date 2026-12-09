import os
from datetime import datetime, timedelta
from functools import wraps

from flask import Flask, redirect, render_template, request, session, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "db-access-governance-local-secret")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL", "sqlite:///db_access_governance.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Department(db.Model):
    __tablename__ = "departments"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255))
    users = db.relationship("User", back_populates="department")


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=False, default="user")
    status = db.Column(db.String(20), nullable=False, default="Active")
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"))
    department = db.relationship("Department", back_populates="users")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class DatabaseInfo(db.Model):
    __tablename__ = "databases"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    db_type = db.Column(db.String(50), nullable=False)
    environment = db.Column(db.String(30), nullable=False)
    owner = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Active")
    description = db.Column(db.String(255))


class AccessRequest(db.Model):
    __tablename__ = "access_requests"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    database_id = db.Column(db.Integer, db.ForeignKey("databases.id"), nullable=False)
    permission = db.Column(db.String(30), nullable=False)
    reason = db.Column(db.String(255))
    status = db.Column(db.String(20), nullable=False, default="Pending")
    requested_at = db.Column(db.DateTime, default=datetime.utcnow)
    reviewed_at = db.Column(db.DateTime)
    expiry_date = db.Column(db.Date)
    user = db.relationship("User")
    database = db.relationship("DatabaseInfo")


class AccessGrant(db.Model):
    __tablename__ = "access_grants"
    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey("access_requests.id"), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    database_id = db.Column(db.Integer, db.ForeignKey("databases.id"), nullable=False)
    permission = db.Column(db.String(30), nullable=False)
    grant_type = db.Column(db.String(30), nullable=False, default="Permanent")
    status = db.Column(db.String(20), nullable=False, default="Active")
    granted_at = db.Column(db.DateTime, default=datetime.utcnow)
    expiry_date = db.Column(db.Date)
    user = db.relationship("User")
    database = db.relationship("DatabaseInfo")


class SecurityRisk(db.Model):
    __tablename__ = "security_risks"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    risk_type = db.Column(db.String(80), nullable=False)
    severity = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Open")
    description = db.Column(db.String(255))
    detected_at = db.Column(db.DateTime, default=datetime.utcnow)


class AuditLog(db.Model):
    __tablename__ = "audit_logs"
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(100), nullable=False)
    actor = db.Column(db.String(100), nullable=False)
    details = db.Column(db.String(255))
    status = db.Column(db.String(20), nullable=False, default="Success")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def add_log(action, details, status="Success"):
    db.session.add(AuditLog(action=action, actor=session.get("user_name", "System"), details=details, status=status))
    db.session.commit()


def seed_data():
    db.create_all()
    if Department.query.first():
        admin = User.query.filter_by(role="Admin").first()
        if admin:
            admin.name = "Suraj Sharma"
            admin.email = "suraj.sharma@company.com"

        rahul = User.query.filter_by(email="michael.chen@company.com").first()
        if rahul:
            rahul.name = "Rahul"
            rahul.email = "rahul12@gmail.com"

        rishu = User.query.filter_by(email="emily.davis@company.com").first()
        if rishu:
            rishu.name = "Rishu"
            rishu.email = "rishu1233@gmail.com"

        james = User.query.filter_by(email="james.wilson@company.com").first()
        if james and rishu:
            for item in AccessRequest.query.filter_by(user_id=james.id).all():
                item.user_id = rishu.id
            for grant in AccessGrant.query.filter_by(user_id=james.id).all():
                grant.user_id = rishu.id
            db.session.delete(james)

        for audit in AuditLog.query.all():
            audit.actor = audit.actor.replace("Sarah Johnson", "Suraj Sharma")
            audit.actor = audit.actor.replace("Emily Davis", "Rishu")
            audit.actor = audit.actor.replace("James Wilson", "Rishu")
            audit.details = audit.details.replace("Emily Davis", "Rishu")
            audit.details = audit.details.replace("James Wilson", "Rishu")

        db.session.commit()
        return

    departments = [
        Department(name="Engineering", description="Application development and infrastructure"),
        Department(name="Finance", description="Financial operations and reporting"),
        Department(name="Human Resources", description="Employee records and operations"),
        Department(name="Marketing", description="Campaigns and customer insights"),
    ]
    db.session.add_all(departments)
    db.session.flush()

    users = [
        User(name="Suraj Sharma", email="suraj.sharma@company.com", password_hash=generate_password_hash("admin123"), role="Admin", department=departments[0]),
        User(name="Rahul", email="rahul12@gmail.com", password_hash=generate_password_hash("password"), role="User", department=departments[0]),
        User(name="Rishu", email="rishu1233@gmail.com", password_hash=generate_password_hash("password"), role="User", department=departments[1]),
    ]
    db.session.add_all(users)

    databases = [
        DatabaseInfo(name="customer_db", db_type="MySQL", environment="Production", owner="Engineering", description="Customer accounts and activity"),
        DatabaseInfo(name="analytics_dw", db_type="PostgreSQL", environment="Production", owner="Data Team", description="Business analytics warehouse"),
        DatabaseInfo(name="payroll_db", db_type="MySQL", environment="Restricted", owner="Finance", description="Employee payroll records"),
        DatabaseInfo(name="inventory_db", db_type="SQL Server", environment="Development", owner="Operations", description="Product and warehouse inventory"),
    ]
    db.session.add_all(databases)
    db.session.flush()

    requests = [
        AccessRequest(user=users[1], database=databases[0], permission="Read / Write", reason="Application debugging", status="Pending"),
        AccessRequest(user=users[2], database=databases[2], permission="Read", reason="Monthly payroll report", status="Pending"),
        AccessRequest(user=users[2], database=databases[1], permission="Read", reason="HR workforce analytics", status="Approved", reviewed_at=datetime.utcnow()),
    ]
    db.session.add_all(requests)
    db.session.flush()

    db.session.add_all([
        AccessGrant(request_id=requests[2].id, user=users[2], database=databases[1], permission="Read", grant_type="Temporary", expiry_date=(datetime.utcnow() + timedelta(days=45)).date()),
        AccessGrant(user=users[1], database=databases[3], permission="Read / Write", grant_type="Permanent"),
    ])
    db.session.add_all([
        SecurityRisk(title="Dormant privileged account", risk_type="Identity", severity="High", description="Account has elevated access but no recent activity"),
        SecurityRisk(title="Expired payroll grant", risk_type="Access", severity="Medium", description="Temporary grant passed its review date"),
        SecurityRisk(title="Multiple failed approvals", risk_type="Process", severity="Low", description="Repeated requests were rejected in the last 30 days"),
    ])
    db.session.add_all([
        AuditLog(action="Admin login", actor="Suraj Sharma", details="Administrator session started"),
        AuditLog(action="Access request approved", actor="Suraj Sharma", details="Rishu approved for analytics_dw"),
        AuditLog(action="Grant revoked", actor="Suraj Sharma", details="Temporary access revoked for former employee", status="Warning"),
        AuditLog(action="User added", actor="Suraj Sharma", details="Rishu added to Human Resources"),
    ])
    db.session.commit()


@app.before_request
def initialize_database():
    if not getattr(app, "_database_initialized", False):
        seed_data()
        app._database_initialized = True


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            session["user_id"] = user.id
            session["user_name"] = user.name
            session["role"] = user.role
            add_log("Admin login" if user.role == "Admin" else "User login", "Session started")
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_required
def dashboard():
    return render_template("dashboard.html",
        user_count=User.query.count(),
        database_count=DatabaseInfo.query.count(),
        pending_count=AccessRequest.query.filter_by(status="Pending").count(),
        grant_count=AccessGrant.query.filter_by(status="Active").count(),
        risk_count=SecurityRisk.query.filter_by(status="Open").count(),
        pending_requests=AccessRequest.query.filter_by(status="Pending").order_by(AccessRequest.requested_at.desc()).limit(5).all(),
        recent_logs=AuditLog.query.order_by(AuditLog.created_at.desc()).limit(6).all(),
    )


@app.route("/users")
@login_required
def users():
    return render_template("users.html", users=User.query.order_by(User.created_at.desc()).all(), departments=Department.query.all())


@app.route("/users/add", methods=["POST"])
@login_required
def add_user():
    user = User(
        name=request.form["name"].strip(),
        email=request.form["email"].strip().lower(),
        password_hash=generate_password_hash(request.form.get("password", "password")),
        role=request.form.get("role", "User"),
        department_id=request.form.get("department_id") or None,
    )
    db.session.add(user)
    db.session.commit()
    add_log("User added", f"{user.name} added to {user.department.name if user.department else 'No department'}")
    return redirect(url_for("users"))


@app.route("/users/<int:user_id>/toggle", methods=["POST"])
@login_required
def toggle_user(user_id):
    user = db.get_or_404(User, user_id)
    user.status = "Inactive" if user.status == "Active" else "Active"
    db.session.commit()
    add_log("User status changed", f"{user.name} set to {user.status}")
    return redirect(url_for("users"))


@app.route("/databases")
@login_required
def databases():
    return render_template("databases.html", databases=DatabaseInfo.query.order_by(DatabaseInfo.name).all())


@app.route("/databases/add", methods=["POST"])
@login_required
def add_database():
    item = DatabaseInfo(
        name=request.form["name"].strip(),
        db_type=request.form["db_type"],
        environment=request.form["environment"],
        owner=request.form["owner"].strip(),
        description=request.form.get("description", "").strip(),
    )
    db.session.add(item)
    db.session.commit()
    add_log("Database registered", f"{item.name} ({item.environment})")
    return redirect(url_for("databases"))


@app.route("/requests")
@login_required
def requests_page():
    return render_template("requests.html",
        requests=AccessRequest.query.order_by(AccessRequest.requested_at.desc()).all(),
        users=User.query.all(),
        databases=DatabaseInfo.query.all(),
    )


@app.route("/requests/add", methods=["POST"])
@login_required
def add_request():
    expiry = request.form.get("expiry_date")
    item = AccessRequest(
        user_id=request.form["user_id"],
        database_id=request.form["database_id"],
        permission=request.form["permission"],
        reason=request.form.get("reason", "").strip(),
        expiry_date=datetime.strptime(expiry, "%Y-%m-%d").date() if expiry else None,
    )
    db.session.add(item)
    db.session.commit()
    add_log("Access request created", f"{item.user.name} requested {item.database.name}")
    return redirect(url_for("requests_page"))


@app.route("/requests/<int:request_id>/<action>", methods=["POST"])
@login_required
def review_request(request_id, action):
    item = db.get_or_404(AccessRequest, request_id)
    if action not in ("approve", "reject"):
        return redirect(url_for("requests_page"))
    item.status = "Approved" if action == "approve" else "Rejected"
    item.reviewed_at = datetime.utcnow()
    if item.status == "Approved":
        db.session.add(AccessGrant(
            request_id=item.id,
            user_id=item.user_id,
            database_id=item.database_id,
            permission=item.permission,
            grant_type="Temporary" if item.expiry_date else "Permanent",
            expiry_date=item.expiry_date,
        ))
    db.session.commit()
    add_log(f"Access request {item.status.lower()}", f"{item.user.name} - {item.database.name}")
    return redirect(url_for("requests_page"))


@app.route("/grants")
@login_required
def grants():
    return render_template("grants.html", grants=AccessGrant.query.order_by(AccessGrant.granted_at.desc()).all())


@app.route("/grants/<int:grant_id>/revoke", methods=["POST"])
@login_required
def revoke_grant(grant_id):
    grant = db.get_or_404(AccessGrant, grant_id)
    grant.status = "Revoked"
    db.session.commit()
    add_log("Grant revoked", f"{grant.user.name} - {grant.database.name}", "Warning")
    return redirect(url_for("grants"))


@app.route("/risks")
@login_required
def risks():
    return render_template("risks.html", risks=SecurityRisk.query.order_by(SecurityRisk.detected_at.desc()).all())


@app.route("/risks/<int:risk_id>/resolve", methods=["POST"])
@login_required
def resolve_risk(risk_id):
    risk = db.get_or_404(SecurityRisk, risk_id)
    risk.status = "Resolved"
    db.session.commit()
    add_log("Security risk resolved", risk.title)
    return redirect(url_for("risks"))


@app.route("/audit")
@login_required
def audit():
    return render_template("audit.html", logs=AuditLog.query.order_by(AuditLog.created_at.desc()).all())


if __name__ == "__main__":
    app.run(debug=True)
