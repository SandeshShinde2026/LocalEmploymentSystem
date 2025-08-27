import os
from dotenv import load_dotenv
load_dotenv()

# ---- Flask / JWT ----
SECRET_KEY = os.getenv("SECRET_KEY", "change_this_secret")
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change_this_jwt_secret")

# ---- MySQL ----
DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", "sandesh@5535"),
    "database": os.getenv("MYSQL_DB", "local_employment_db"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "autocommit": False
}
