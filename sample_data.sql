-- Sample data for Local Employment System

-- Clear existing data
-- DELETE FROM applications;
-- DELETE FROM jobs;
-- DELETE FROM workers;
-- DELETE FROM employers;
-- DELETE FROM users;

-- Common skills for matching
SET @SKILLS = 'electrician,plumber,carpenter,painter,mechanic,driver,security,cleaner,construction,technician';

-- Create 100 workers with their accounts
INSERT INTO users (email, password_hash, role)
SELECT 
    CONCAT('worker', n, '@example.com'),
    -- Password is 'password123' for all users
    '$bcrypt-sha256$v=2,t=2b,r=10$tFK/zNr3tLS0qePinNECN.$PIkfU1K3JP9K.TqsCkDU5aaCAD7qhna',
    'worker'
FROM (SELECT @row := @row + 1 as n FROM 
      (SELECT 0 UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) t1,
      (SELECT 0 UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) t2,
      (SELECT @row:=0) t3 LIMIT 100) numbers;

-- Create worker profiles with varied skills
INSERT INTO workers (user_id, full_name, age, gender, location, phone, skills, experience_years)
SELECT 
    user_id,
    CONCAT('Worker ', user_id),
    20 + FLOOR(RAND() * 40), -- Age between 20-60
    ELT(1 + FLOOR(RAND() * 3), 'male', 'female', 'other'),
    ELT(1 + FLOOR(RAND() * 5), 'Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Pune'),
    CONCAT('9', LPAD(FLOOR(RAND() * 999999999), 9, '0')),
    CONCAT_WS(',', 
        ELT(1 + FLOOR(RAND() * 10), 'electrician', 'plumber', 'carpenter', 'painter', 'mechanic', 'driver', 'security', 'cleaner', 'construction', 'technician'),
        ELT(1 + FLOOR(RAND() * 10), 'electrician', 'plumber', 'carpenter', 'painter', 'mechanic', 'driver', 'security', 'cleaner', 'construction', 'technician')
    ),
    1 + FLOOR(RAND() * 15) -- 1-15 years experience
FROM users WHERE role = 'worker';

-- Create 100 employers with their accounts
INSERT INTO users (email, password_hash, role)
SELECT 
    CONCAT('employer', n, '@example.com'),
    -- Password is 'password123' for all users
    '$bcrypt-sha256$v=2,t=2b,r=10$tFK/zNr3tLS0qePinNECN.$PIkfU1K3JP9K.TqsCkDU5aaCAD7qhna',
    'employer'
FROM (SELECT @row := @row + 1 as n FROM 
      (SELECT 0 UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) t1,
      (SELECT 0 UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) t2,
      (SELECT @row:=100) t3 LIMIT 100) numbers;

-- Create employer profiles with diverse company names
INSERT INTO employers (user_id, company_name, location, phone)
SELECT 
    user_id,
    ELT(1 + FLOOR(RAND() * 20), 
        'SpeedLine Logistics', 'Metro Movers', 'Swift Transport Co', 'Royal Carriers',
        'CityWide Express', 'FastTrack Delivery', 'Pioneer Shipping', 'Reliable Transit',
        'Global Logistics Ltd', 'Express Cargo', 'Safe Route Transport', 'Prime Movers',
        'Star Logistics', 'Blue Line Transport', 'Golden Gate Cargo', 'Elite Movers',
        'United Logistics', 'Diamond Transport', 'Sunrise Shipping', 'Mercury Express'
    ),
    ELT(1 + FLOOR(RAND() * 5), 'Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Pune'),
    CONCAT('9', LPAD(FLOOR(RAND() * 999999999), 9, '0'))
FROM users WHERE role = 'employer';

-- Create 100 jobs with diverse descriptions
INSERT INTO jobs (employer_id, title, required_skills, description, salary_min, salary_max, location, status, posted_at)
SELECT 
    employer_id,
    -- First randomly select the job type, then use it consistently
    (SELECT @job_type := ELT(1 + FLOOR(RAND() * 10), 
        'Commercial Driver', 'Delivery Driver', 'Heavy Vehicle Driver', 'Transport Driver',
        'Logistics Driver', 'Truck Driver', 'Van Driver', 'Fleet Driver',
        'Route Driver', 'Distribution Driver')),
    -- Use consistent required skills for drivers
    'driver',
    -- Diverse descriptions for driver positions
    CONCAT(
        'We are hiring a ', @job_type, ' for our growing team. ',
        ELT(1 + FLOOR(RAND() * 10),
            'Must have valid commercial driving license with minimum 2 years experience. Local routes only.',
            'Experienced driver needed for interstate deliveries. HMV license required.',
            'Looking for skilled driver for our logistics division. Must be familiar with GPS navigation.',
            'Driver position open for city-wide deliveries. Knowledge of local routes preferred.',
            'Transport driver needed for our fleet division. Clean driving record essential.',
            'Professional driver required for corporate deliveries. Good communication skills needed.',
            'Seeking experienced driver for our distribution center. Must handle heavy loads.',
            'Driver position available for our express delivery service. Time management skills crucial.',
            'Fleet driver needed with knowledge of vehicle maintenance. Multiple route experience required.',
            'Distribution driver wanted for our logistics team. Must work flexible hours.'
        ),
        ' Offering competitive salary with benefits.'
    ),
    25000 + FLOOR(RAND() * 15000), -- Salary min between 25k-40k
    40000 + FLOOR(RAND() * 20000), -- Salary max between 40k-60k
    ELT(1 + FLOOR(RAND() * 5), 'Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Pune'),
    'open',
    DATE_SUB(CURDATE(), INTERVAL FLOOR(RAND() * 30) DAY)
FROM employers 
WHERE MOD(employer_id, 3) = 0  -- Only create driver jobs for every 3rd employer to reduce duplicates
LIMIT 30;  -- Limit to 30 driver jobs to avoid oversaturation

-- Add other job types with their specific requirements
INSERT INTO jobs (employer_id, title, required_skills, description, salary_min, salary_max, location, status, posted_at)
SELECT 
    employer_id,
    (SELECT @job_type := ELT(1 + FLOOR(RAND() * 9), 
        'Electrician', 'Plumber', 'Carpenter', 'Painter', 'Mechanic',
        'Security Guard', 'Cleaner', 'Construction Worker', 'Technician')),
    LOWER(@job_type),
    CONCAT(
        'We are looking for an experienced ', @job_type, ' to join our team. ',
        CASE @job_type
            WHEN 'Electrician' THEN CONCAT('Must be skilled in ', 
                ELT(1 + FLOOR(RAND() * 3),
                    'industrial electrical systems and maintenance.',
                    'residential wiring and electrical repairs.',
                    'commercial electrical installations and troubleshooting.'
                ))
            WHEN 'Plumber' THEN CONCAT('Requirements include ',
                ELT(1 + FLOOR(RAND() * 3),
                    'experience with modern plumbing systems and repairs.',
                    'knowledge of residential and commercial plumbing.',
                    'expertise in pipe fitting and drainage systems.'
                ))
            WHEN 'Carpenter' THEN CONCAT('Looking for someone with ',
                ELT(1 + FLOOR(RAND() * 3),
                    'expertise in custom furniture making.',
                    'experience in residential carpentry.',
                    'skills in commercial woodworking projects.'
                ))
            ELSE CONCAT('Position requires relevant certification and ',
                ELT(1 + FLOOR(RAND() * 3),
                    'minimum 2 years of hands-on experience.',
                    'proven track record in similar roles.',
                    'strong technical background in the field.'
                ))
        END,
        ' Competitive compensation package available.'
    ),
    15000 + FLOOR(RAND() * 35000),
    35000 + FLOOR(RAND() * 65000),
    ELT(1 + FLOOR(RAND() * 5), 'Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Pune'),
    'open',
    DATE_SUB(CURDATE(), INTERVAL FLOOR(RAND() * 30) DAY)
FROM employers
WHERE MOD(employer_id, 3) != 0  -- Use remaining employers for other job types
LIMIT 70;  -- Fill remaining jobs up to 100 total

-- Create some sample applications with different statuses
INSERT INTO applications (job_id, worker_id, application_status, applied_at)
SELECT 
    j.job_id,
    w.worker_id,
    ELT(1 + FLOOR(RAND() * 3), 'pending', 'approved', 'rejected'),
    DATE_SUB(NOW(), INTERVAL FLOOR(RAND() * 30) DAY)
FROM 
    jobs j 
    CROSS JOIN workers w 
WHERE 
    FIND_IN_SET(SUBSTRING_INDEX(j.required_skills, ',', 1), w.skills) 
    AND RAND() < 0.3 -- Only create applications for ~30% of possible matches
LIMIT 200; -- Create 200 applications

-- Create admin user if not exists
INSERT IGNORE INTO users (email, password_hash, role) 
VALUES ('admin@system.com', '$bcrypt-sha256$v=2,t=2b,r=10$tFK/zNr3tLS0qePinNECN.$PIkfU1K3JP9K.TqsCkDU5aaCAD7qhna', 'admin');