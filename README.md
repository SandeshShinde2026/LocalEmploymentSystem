# Local Employment System

A web-based platform that connects local workers with employment opportunities. Built with Flask and MySQL, featuring role-based access and efficient data partitioning.

## Features

- **Role-Based Access**
  - Workers: Create profiles, search jobs, and submit applications
  - Employers: Post jobs and manage applications
  - Admins: System oversight and user management

- **Smart Job Matching**
  - Skills-based job matching
  - Location-aware job search
  - Real-time application tracking

- **Data Optimization**
  - Workers table: Hash partitioning for efficient lookups
  - Jobs table: Range partitioning by year
  - Indexed search on skills and job requirements

## Technical Stack

- **Backend**: Python/Flask
- **Database**: MySQL 8.0+
- **Frontend**: HTML5, Bootstrap 5, JavaScript
- **Authentication**: JWT (JSON Web Tokens)

## Database Schema

- Users (Central authentication)
- Workers (Hash-partitioned)
- Employers
- Jobs (Range-partitioned by year)
- Applications
- Admin profiles and activity logs

## Setup

1. Create and configure MySQL database:
   ```sql
   mysql -u root -p < schema.sql
   mysql -u root -p local_employment_db < sample_data.sql
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables in `.env`:
   ```
   MYSQL_HOST=localhost
   MYSQL_USER=root
   MYSQL_PASSWORD=your_password
   MYSQL_DB=local_employment_db
   SECRET_KEY=your_secret_key
   JWT_SECRET_KEY=your_jwt_secret
   ```

4. Run the application:
   ```bash
   python app.py
   ```

## Default Accounts

- Admin: admin@system.com (password: password123)
- Test accounts for workers and employers are available in sample_data.sql

## Features by Role

### Workers
- Complete profile with skills and experience
- Browse matched job listings
- Apply to positions
- Track application status
- View application history

### Employers
- Create company profile
- Post job opportunities
- Review applications
- Manage applicant status
- View hiring statistics

### Administrators
- User management
- Job oversight
- Application monitoring
- Activity logging
- System statistics

## Security Features

- Password hashing with bcrypt
- JWT-based authentication
- Role-based access control
- Activity logging for admin actions

## Data Partitioning

- Workers table uses hash partitioning (8 partitions) for even distribution
- Jobs table uses range partitioning by year for efficient historical data management