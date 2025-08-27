from .db import qcommit, qfetchall, qfetchone

def create_application(job_id, worker_id):
    qcommit("""
        INSERT INTO applications (job_id, worker_id, application_status)
        VALUES (%s,%s,'pending')
    """, (job_id, worker_id))

def employer_applicants(employer_id):
    return qfetchall("""
        SELECT a.application_id, a.application_status, a.applied_at,
               w.worker_id, w.full_name, w.phone, w.location, w.skills,
               j.job_id, j.title
        FROM applications a
        JOIN jobs j ON a.job_id = j.job_id
        JOIN workers w ON a.worker_id = w.worker_id
        WHERE j.employer_id = %s
        ORDER BY a.applied_at DESC
    """, (employer_id,))

def update_application_status(application_id, status):
    qcommit("UPDATE applications SET application_status=%s WHERE application_id=%s",
            (status, application_id))

def admin_list_applications():
    return qfetchall("SELECT * FROM applications")
