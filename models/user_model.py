from .db import qfetchone, qcommit, qfetchall

# USERS
def create_user(email, pw_hash, role):
    sql = "INSERT INTO users (email, password_hash, role) VALUES (%s,%s,%s)"
    qcommit(sql, (email, pw_hash, role))

def get_user_by_email(email):
    return qfetchone("SELECT * FROM users WHERE email=%s", (email,))

def delete_user(user_id):
    """Delete a user and all associated data"""
    qcommit("DELETE FROM users WHERE user_id = %s", (user_id,))

# EMPLOYER PROFILE
def create_employer_profile(user_id, company_name):
    qcommit("INSERT INTO employers (user_id, company_name) VALUES (%s,%s)", (user_id, company_name))

def get_employer_by_user(user_id):
    return qfetchone("SELECT * FROM employers WHERE user_id=%s", (user_id,))

# WORKER PROFILE (partitioned table – no FK)
def ensure_worker_row(user_id, full_name="", skills=""):
    # Create stub worker row if missing
    qcommit("""
        INSERT INTO workers (user_id, full_name, skills)
        VALUES (%s,%s,%s)
    """, (user_id, full_name, skills))

def get_worker_by_user(user_id):
    return qfetchone("SELECT * FROM workers WHERE user_id=%s", (user_id,))

def upsert_worker_profile(worker_id, payload):
    qcommit("""
        UPDATE workers SET full_name=%s, location=%s, phone=%s, age=%s, gender=%s,
               skills=%s, experience_years=%s
        WHERE worker_id=%s
    """, (
        payload.get("full_name",""),
        payload.get("location"),
        payload.get("phone"),
        payload.get("age"),
        payload.get("gender"),
        payload.get("skills",""),
        payload.get("experience_years",0),
        worker_id
    ))

# ADMIN PROFILE
def create_admin_profile(user_id, admin_name, department=None):
    qcommit("INSERT INTO admins (user_id, admin_name, department) VALUES (%s,%s,%s)", 
           (user_id, admin_name, department))

def get_admin_by_user(user_id):
    return qfetchone("SELECT * FROM admins WHERE user_id=%s", (user_id,))

def upsert_admin_profile(admin_id, payload):
    qcommit("""
        UPDATE admins SET admin_name=%s, department=%s
        WHERE admin_id=%s
    """, (
        payload.get("admin_name",""),
        payload.get("department"),
        admin_id
    ))

# ADMIN VIEWS
def admin_list_users():
    return qfetchall("""
        SELECT u.user_id, u.email, u.role, u.created_at,
               w.worker_id, w.full_name, w.skills
        FROM users u
        LEFT JOIN workers w ON u.user_id = w.user_id
        ORDER BY u.created_at DESC
    """)

def log_admin_action(admin_user_id, action_type, target_table, target_id, note=None):
    """Log admin actions for audit purposes"""
    qcommit("""
        INSERT INTO admin_actions (admin_user_id, action_type, target_table, target_id, note)
        VALUES (%s, %s, %s, %s, %s)
    """, (admin_user_id, action_type, target_table, target_id, note))

def get_admin_actions():
    """Get recent admin activity logs"""
    return qfetchall("""
        SELECT aa.*, u.email as admin_email
        FROM admin_actions aa
        JOIN users u ON aa.admin_user_id = u.user_id
        ORDER BY aa.created_at DESC
        LIMIT 100
    """)
