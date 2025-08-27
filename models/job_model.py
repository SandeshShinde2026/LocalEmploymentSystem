from .db import qcommit, qfetchall, qfetchone

def post_job(employer_id, data):
    qcommit("""
        INSERT INTO jobs (employer_id, title, required_skills, description, salary_min, salary_max,
                          location, status, posted_at)
        VALUES (%s,%s,%s,%s,%s,%s,%s,'open',CURDATE())
    """, (employer_id, data["title"], data.get("required_skills",""), data.get("description",""),
          data.get("salary_min"), data.get("salary_max"), data.get("location")))

def worker_matched_jobs(worker_id, skills, location=None):
    # Split worker skills into a list
    worker_skills = [s.strip().lower() for s in skills.split(',') if s.strip()]
    
    # Build OR conditions for each skill
    skill_conditions = " OR ".join([
        "FIND_IN_SET(%s, REPLACE(LOWER(j.required_skills), ' ', ''))" 
        for _ in worker_skills
    ])
    
    # Add skill parameters to the query parameters
    params = [worker_id] + worker_skills + [location, location]
    
    return qfetchall(f"""
        SELECT j.job_id, j.title, j.location, j.posted_at, j.required_skills,
               j.description, j.salary_min, j.salary_max,
               a.application_status,
               e.company_name, e.phone as company_phone, e.location as company_location
        FROM jobs j
        LEFT JOIN applications a ON j.job_id = a.job_id AND a.worker_id = %s
        JOIN employers e ON j.employer_id = e.employer_id
        WHERE j.status='open'
          AND ({skill_conditions})
          AND (%s IS NULL OR j.location = %s OR j.location IS NULL)
        ORDER BY j.posted_at DESC
        LIMIT 100
    """, params)

def admin_list_jobs():
    """Get all jobs with details for admin dashboard"""
    return qfetchall("""
        SELECT j.job_id, j.title, j.employer_id, j.required_skills, 
               j.description, j.salary_min, j.salary_max, j.location,
               j.status, j.posted_at, e.company_name
        FROM jobs j 
        JOIN employers e ON j.employer_id = e.employer_id
        ORDER BY j.posted_at DESC
    """)

def update_job(job_id, data):
    """Update job details"""
    # First verify the job exists
    job = qfetchone("SELECT job_id FROM jobs WHERE job_id = %s", (job_id,))
    if not job:
        raise ValueError("Job not found")
        
    qcommit("""
        UPDATE jobs 
        SET title = COALESCE(%s, title),
            required_skills = COALESCE(%s, required_skills),
            description = COALESCE(%s, description),
            salary_min = COALESCE(%s, salary_min),
            salary_max = COALESCE(%s, salary_max),
            location = COALESCE(%s, location),
            status = COALESCE(%s, status)
        WHERE job_id = %s
    """, (
        data.get("title"),
        data.get("required_skills"),
        data.get("description"),
        data.get("salary_min"),
        data.get("salary_max"),
        data.get("location"),
        data.get("status"),
        job_id
    ))

def delete_job(job_id):
    """Delete a job and its applications"""
    qcommit("DELETE FROM applications WHERE job_id = %s", (job_id,))
    qcommit("DELETE FROM jobs WHERE job_id = %s", (job_id,))

# PARTITION INSIGHTS
def jobs_partition_stats():
    # Show partitions for jobs table (range)
    return qfetchall("""
        SELECT PARTITION_NAME, PARTITION_DESCRIPTION AS year_less_than, TABLE_ROWS
        FROM INFORMATION_SCHEMA.PARTITIONS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'jobs'
        ORDER BY PARTITION_NAME
    """)
