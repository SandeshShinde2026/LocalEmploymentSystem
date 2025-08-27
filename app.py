from flask import Flask, request, jsonify, render_template, redirect
from flask_jwt_extended import (
    JWTManager, create_access_token, create_refresh_token,
    get_jwt, jwt_required, get_jwt_identity
)
from flask_jwt_extended.exceptions import JWTExtendedException
from datetime import timedelta
from passlib.hash import bcrypt_sha256 as bcrypt
from config import SECRET_KEY, JWT_SECRET_KEY
from models.db import qfetchone, qcommit, qfetchall
from models.user_model import (
    create_user, get_user_by_email,
    create_employer_profile, get_employer_by_user,
    ensure_worker_row, get_worker_by_user, upsert_worker_profile,
    create_admin_profile, get_admin_by_user, upsert_admin_profile,
    admin_list_users
)
from models.job_model import post_job, worker_matched_jobs, admin_list_jobs, jobs_partition_stats
from models.application_model import create_application, employer_applicants, update_application_status, admin_list_applications

# Page blueprints
from routes.worker_routes import worker_bp
from routes.employer_routes import employer_bp
from routes.admin_routes import admin_bp

app = Flask(__name__, template_folder="templates")
app.config["SECRET_KEY"] = SECRET_KEY
app.config["JWT_SECRET_KEY"] = JWT_SECRET_KEY
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)
app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(days=30)
jwt = JWTManager(app)

# ---------- Helpers ----------
def role_required(*roles):
    def wrapper(fn):
        from functools import wraps
        @wraps(fn)
        @jwt_required()
        def decorated(*args, **kwargs):
            claims = get_jwt()
            if claims.get("role") not in roles:
                return jsonify({"msg": "Insufficient permissions"}), 403
            return fn(*args, **kwargs)
        return decorated
    return wrapper

# ---------- Pages ----------
@app.get("/")
def index():
    return render_template("index.html")

@app.get("/login")
def login_page():
    return render_template("login.html")

@app.get("/register")
def register_page():
    return render_template("register.html")

# Register page blueprints for dashboards
app.register_blueprint(worker_bp)
app.register_blueprint(employer_bp)
app.register_blueprint(admin_bp)

# ---------- Auth API ----------
@app.post("/auth/register")
def register():
    data = request.json
    email = data["email"].strip().lower()
    password = data["password"]
    role = data["role"]  # worker | employer | admin
    pw_hash = bcrypt.hash(password)

    # create user
    create_user(email, pw_hash, role)
    user = get_user_by_email(email)
    user_id = user["user_id"]

    if role == "employer":
        create_employer_profile(user_id, data.get("company_name",""))
    elif role == "worker":
        ensure_worker_row(user_id, data.get("full_name",""), data.get("skills",""))
    elif role == "admin":
        create_admin_profile(user_id, data.get("admin_name",""), data.get("department"))

    return jsonify({"msg":"registered","user_id":user_id})

@app.post("/auth/login")
def login():
    data = request.json
    email = data["email"].strip().lower()
    password = data["password"]
    user = get_user_by_email(email)
    if not user or not bcrypt.verify(password, user["password_hash"]):
        return jsonify({"msg": "Bad credentials"}), 401
    
    access_token = create_access_token(identity=str(user["user_id"]), additional_claims={"role": user["role"]})
    refresh_token = create_refresh_token(identity=str(user["user_id"]), additional_claims={"role": user["role"]})
    
    return jsonify({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "role": user["role"],
        "user_id": user["user_id"]
    })

@app.post("/auth/refresh")
@jwt_required(refresh=True)
def refresh():
    """Refresh access token using refresh token"""
    identity = get_jwt_identity()
    claims = get_jwt()
    access_token = create_access_token(
        identity=identity,
        additional_claims={"role": claims.get("role")}
    )
    return jsonify({"access_token": access_token})

# ---------- Worker API ----------
@app.get("/api/worker/profile")
@role_required("worker")
def api_worker_get_profile():
    user_id = int(get_jwt()["sub"])
    w = get_worker_by_user(user_id)
    if not w:
        return jsonify({"hasProfile": False})
    # Check if profile is filled
    has_profile = bool(w["full_name"] and w["skills"])
    w["hasProfile"] = has_profile
    return jsonify(w)

@app.get("/api/worker/applications") 
@role_required("worker")
def api_worker_applications():
    user_id = int(get_jwt()["sub"])
    w = get_worker_by_user(user_id)
    if not w:
        return jsonify([])
    return jsonify(qfetchall("""
        SELECT job_id, application_status, applied_at
        FROM applications 
        WHERE worker_id = %s
    """, (w["worker_id"],)))

@app.put("/api/worker/profile")
@role_required("worker")
def api_worker_update_profile():
    payload = request.json
    user_id = int(get_jwt()["sub"])
    w = get_worker_by_user(user_id)
    if not w:
        ensure_worker_row(user_id, payload.get("full_name",""), payload.get("skills",""))
        w = get_worker_by_user(user_id)
    upsert_worker_profile(w["worker_id"], payload)
    return jsonify({"msg":"worker profile saved"})

@app.get("/api/worker/matched_jobs")
@role_required("worker")
def api_worker_matched_jobs():
    user_id = int(get_jwt()["sub"])
    w = get_worker_by_user(user_id)
    if not w:
        return jsonify([])
    rows = worker_matched_jobs(w["worker_id"], w["skills"], w["location"])
    return jsonify(rows)

@app.post("/api/worker/apply")
@role_required("worker")
def api_worker_apply():
    user_id = int(get_jwt()["sub"])
    job_id = request.json["job_id"]
    w = get_worker_by_user(user_id)
    if not w:
        return jsonify({"msg":"worker profile missing"}), 400
    # validate job exists
    if not qfetchone("SELECT job_id FROM jobs WHERE job_id=%s", (job_id,)):
        return jsonify({"msg":"job not found"}), 404
    create_application(job_id, w["worker_id"])
    return jsonify({"msg":"applied"})

# ---------- Employer API ----------
@app.post("/api/employer/jobs")
@role_required("employer")
def api_employer_post_job():
    user_id = int(get_jwt()["sub"])
    emp = get_employer_by_user(user_id)
    if not emp:
        return jsonify({"msg":"employer profile missing"}), 400
    post_job(emp["employer_id"], request.json)
    return jsonify({"msg":"job posted"})

@app.get("/api/employer/applicants")
@role_required("employer")
def api_employer_applicants():
    user_id = int(get_jwt()["sub"])
    emp = get_employer_by_user(user_id)
    if not emp:
        return jsonify([])
    rows = employer_applicants(emp["employer_id"])
    return jsonify(rows)

@app.put("/api/employer/applications/<int:application_id>/status")
@role_required("employer")
def api_employer_update_application(application_id):
    new_status = request.json.get("status")
    if new_status not in ("approved","rejected"):
        return jsonify({"msg":"invalid status"}), 400

    # authorization: ensure app belongs to this employer
    owner = qfetchone("""
        SELECT j.employer_id
        FROM applications a
        JOIN jobs j ON a.job_id = j.job_id
        WHERE a.application_id=%s
    """, (application_id,))
    if not owner:
        return jsonify({"msg":"not found"}), 404
    emp = get_employer_by_user(get_jwt()["sub"])
    if not emp or emp["employer_id"] != owner["employer_id"]:
        return jsonify({"msg":"forbidden"}), 403

    update_application_status(application_id, new_status)
    return jsonify({"msg":"updated"})

@app.get("/api/employer/profile")
@role_required("employer")
def api_employer_get_profile():
    user_id = int(get_jwt()["sub"])
    emp = get_employer_by_user(user_id)
    if not emp:
        return jsonify({"hasProfile": False})
    # Check if profile is filled
    has_profile = bool(emp["company_name"])
    emp["hasProfile"] = has_profile
    return jsonify(emp)

@app.put("/api/employer/profile")
@role_required("employer")
def api_employer_update_profile():
    user_id = int(get_jwt()["sub"])
    emp = get_employer_by_user(user_id)
    if not emp:
        return jsonify({"msg": "employer profile missing"}), 400
    
    data = request.json
    qcommit("""
        UPDATE employers 
        SET company_name=%s, location=%s, phone=%s
        WHERE employer_id=%s
    """, (
        data.get("company_name", ""),
        data.get("location"),
        data.get("phone"),
        emp["employer_id"]
    ))
    return jsonify({"msg": "profile updated"})

# ---------- Admin API ----------
@app.get("/api/admin/users")
@role_required("admin")
def api_admin_users():
    try:
        users = admin_list_users()
        return jsonify(users)
    except Exception as e:
        print("Error fetching users:", str(e))
        return jsonify({"msg": "Error fetching users"}), 500

@app.get("/api/admin/jobs")
@role_required("admin")
def api_admin_jobs():
    try:
        jobs = admin_list_jobs()
        return jsonify(jobs)
    except Exception as e:
        print("Error fetching jobs:", str(e))
        return jsonify({"msg": "Error fetching jobs"}), 500

@app.get("/api/admin/applications")
@role_required("admin")
def api_admin_apps():
    try:
        apps = admin_list_applications()
        return jsonify(apps)
    except Exception as e:
        print("Error fetching applications:", str(e))
        return jsonify({"msg": "Error fetching applications"}), 500

# Add admin profile endpoints
@app.get("/api/admin/profile")
@role_required("admin")
def api_admin_get_profile():
    user_id = int(get_jwt()["sub"])
    admin = get_admin_by_user(user_id)
    if not admin:
        return jsonify({"hasProfile": False})
    # Check if profile is filled
    has_profile = bool(admin["admin_name"])
    admin["hasProfile"] = has_profile
    return jsonify(admin)

@app.put("/api/admin/profile")
@role_required("admin")
def api_admin_update_profile():
    user_id = int(get_jwt()["sub"])
    admin = get_admin_by_user(user_id)
    if not admin:
        return jsonify({"msg": "admin profile missing"}), 400
    
    data = request.json
    upsert_admin_profile(admin["admin_id"], data)
    return jsonify({"msg": "profile updated"})

# ---------- Partition debug API (visible in dashboards) ----------
@app.get("/api/debug/jobs/partitions")
@jwt_required()
def api_debug_jobs_partitions():
    return jsonify(jobs_partition_stats())

@app.get("/api/debug/workers/hash_partition/<int:worker_id>")
@jwt_required()
def api_debug_worker_hash(worker_id):
    # workers: PARTITIONS = 8 -> partition id = worker_id MOD 8
    part_index = worker_id % 8
    return jsonify({"worker_id": worker_id, "hash_partition_index": part_index, "partitions_total": 8})

# ---------- Error page ----------
@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(Exception)
def handle_error(error):
    print("Error:", str(error))  # Log the error
    if isinstance(error, JWTExtendedException):
        return jsonify({"msg": "Invalid or expired token. Please log in again."}), 401
    return jsonify({"msg": "An error occurred. Please try again."}), 500

if __name__ == "__main__":
    app.run(debug=True)
