"""
Management command: seed_sentientai
Seeds two courses — Data Engineering and SQL Mastery — with all modules and topics.
Each topic is a video lesson (no video attached yet; instructors paste URLs later).
"""
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from apps.accounts.models import User
from apps.courses.models import Course, Module, Lesson


DATA_ENGINEERING = {
    "title": "Data Engineering Fundamentals",
    "slug": "data-engineering-fundamentals",
    "summary": "Master the full data engineering stack — databases, ETL, data modelling, governance, and cloud basics.",
    "difficulty": "intermediate",
    "estimated_minutes": 1800,
    "modules": [
        {
            "title": "Database Basics",
            "topics": [
                "RDBMS",
                "Types of Databases",
                "Database Terms",
                "ACID",
                "SQL vs NoSQL",
                "OLTP vs OLAP",
                "Indexing vs Partitioning vs Bucketing",
                "Normalisation",
                "Block vs File vs Object Storage",
                "Big Data File Types & Lakehouses in depth",
                "CAP Theorem",
                "Data Lake vs Delta vs Lakehouse vs Mesh vs Mart vs Fabric",
                "Hadoop Eco system (CDP vs HDP vs CDH)",
                "Distributed Computing vs Parallel Processing",
                "Database Performance Tuning",
            ],
        },
        {
            "title": "Data Processing",
            "topics": [
                "ETL vs ELT",
                "Batch vs Streaming Ingestion",
                "Hive vs Impala",
                "Sqoop",
                "SPARK",
                "KAFKA",
                "Teradata",
            ],
        },
        {
            "title": "Data Modelling",
            "topics": [
                "Different Steps of Modelling",
                "Data Modelling Terminology",
                "Fact vs Dimension Tables",
                "Slowly Changing Dimensions",
                "Semantic Data Model and Analytical Data Model",
                "Lambda vs Kappa Architecture",
            ],
        },
        {
            "title": "Data Governance",
            "topics": [
                "Data Quality Checks",
                "Metadata Governance",
                "Data Lineage",
                "Data Catalogue",
                "Data Classification",
                "Data Masking",
                "Data Profiling",
                "Data Dictionary",
            ],
        },
        {
            "title": "Cloud Basics",
            "topics": [
                "IaaS vs PaaS vs SaaS",
            ],
        },
        {
            "title": "ETL Deep Dive",
            "topics": [
                "ETL System",
                "Data Warehouse",
                "Extract",
                "Transform",
                "Load",
                "Staging Area",
                "Data Profiling",
                "Data Cleaning",
                "Data Conforming",
                "Change Data Capture",
                "Slowly Changing Dimensions (SCD)",
                "Surrogate Key Assignment",
                "Fact Table Loading",
                "ETL Process Automation",
                "Logical Data Map",
                "Data Discovery",
                "Metadata Management",
                "Data Lineage",
                "Data Quality",
                "Business Rules",
                "Error Handling",
                "Incremental Load",
                "Full Load",
                "Data Archiving",
                "Data Purging",
                "Data Backup",
                "Data Recovery",
                "Data Anonymization",
                "Data Encryption",
                "Data Massing",
                "Data Transformation",
                "Data Validation",
                "Data Logging",
                "ETL Monitoring",
                "ETL Performance Tuning",
                "Data Mart",
                "Data Lake",
                "Data Integration Tools",
                "ETL Tool",
                "Data Governance",
                "Data Warehouse Architecture",
                "Dimensional Modelling",
                "Star Schema",
                "Snowflake Schema",
                "Fact Table",
                "Dimension Table",
                "Data Aggregation",
                "Granularity",
                "Historical Data",
                "Real-Time Data Warehousing",
                "Batch Processing",
                "Parallel Processing",
                "Data Lakehouse",
                "Data Vault Modeling",
                "Slowly Changing Dimensions",
                "ETL Metadata",
                "ETL Orchestration",
                "Data Source",
                "ETL Scheduler",
                "ETL Job",
                "Data Transformation Rules",
                "ETL Testing",
                "Data Validation Rules",
                "ETL Resiliency",
                "ETL Load Balancing",
                "Audit Trail",
            ],
        },
    ],
}

SQL_MASTERY = {
    "title": "SQL Mastery for Data Analysts",
    "slug": "sql-mastery-for-data-analysts",
    "summary": "From RDBMS fundamentals to advanced SQL — joins, subqueries, window functions and real LeetCode practice.",
    "difficulty": "beginner",
    "estimated_minutes": 900,
    "modules": [
        {
            "title": "RDBMS Core Concepts",
            "topics": [
                "Tables, Rows, Columns — Schema & Metadata",
                "Primary & Foreign Keys",
                "Data Types",
                "Constraints (NULL, UNIQUE, etc.)",
            ],
        },
        {
            "title": "SQL Categories",
            "topics": [
                "DDL: CREATE, ALTER, DROP",
                "DML: SELECT, INSERT, UPDATE, DELETE",
                "DCL: GRANT, REVOKE",
                "TCL: COMMIT, ROLLBACK, SAVEPOINT",
            ],
        },
        {
            "title": "Writing Basic Queries",
            "topics": [
                "SELECT",
                "WHERE",
                "ORDER BY",
                "LIMIT / TOP",
                "Aliases (AS)",
            ],
        },
        {
            "title": "Functions & Operators",
            "topics": [
                "Aggregate Functions: COUNT, SUM, AVG, etc.",
                "String Functions: CONCAT, LENGTH, TRIM",
                "Date Functions: NOW, DATEDIFF, DATE",
                "Logical Operators: AND, OR, NOT",
            ],
        },
        {
            "title": "Joins",
            "topics": [
                "INNER JOIN",
                "LEFT JOIN",
                "RIGHT JOIN",
                "FULL OUTER JOIN",
                "SELF JOIN",
                "CROSS JOIN",
            ],
        },
        {
            "title": "Subqueries",
            "topics": [
                "Scalar Subqueries",
                "Correlated Subqueries",
                "EXISTS, IN, ANY, ALL",
            ],
        },
        {
            "title": "Grouping & Aggregation",
            "topics": [
                "HAVING vs WHERE",
                "GROUP BY with JOIN",
            ],
        },
        {
            "title": "Indexing & Performance",
            "topics": [
                "Types: Single column, Composite",
                "Clustered vs Non-Clustered",
                "What is an Index?",
            ],
        },
        {
            "title": "Transactions & ACID",
            "topics": [
                "ACID Properties",
                "COMMIT, ROLLBACK",
            ],
        },
        {
            "title": "Views & Procedures",
            "topics": [
                "Views (Read-only vs Updatable)",
                "Stored Procedures & Functions",
                "Triggers (AFTER, BEFORE)",
            ],
        },
        {
            "title": "SQL Practice Problems",
            "topics": [
                "Select: Recyclable and Low Fat Products",
                "Select: Find Customer Referee",
                "Select: Big Countries",
                "Select: Article Views I",
                "Select: Invalid Tweets",
                "Basic Joins: Replace Employee ID With The Unique Identifier",
                "Basic Joins: Customer Who Visited but Did Not Make Any Transactions",
                "Basic Joins: Rising Temperature",
                "Basic Joins: Average Time of Process per Machine",
                "Basic Joins: Employee Bonus",
                "Basic Joins: Students and Examinations",
                "Basic Joins: Managers with at Least 5 Direct Reports",
                "Basic Joins: Confirmation Rate",
                "Basic Aggregate Functions: Not Boring Movies",
                "Basic Aggregate Functions: Average Selling Price",
                "Basic Aggregate Functions: Project Employees I",
                "Basic Aggregate Functions: Percentage of Users Attended a Contest",
                "Basic Aggregate Functions: Queries Quality and Percentage",
                "Basic Aggregate Functions: Monthly Transactions I",
                "Basic Aggregate Functions: Immediate Food Delivery II",
                "Basic Aggregate Functions: Game Play Analysis IV",
                "Sorting and Grouping: Number of Unique Subjects Taught by Each Teacher",
                "Sorting and Grouping: User Activity for the Past 30 Days I",
                "Sorting and Grouping: Product Sales Analysis III",
                "Sorting and Grouping: Classes More Than 5 Students",
                "Sorting and Grouping: Find Followers Count",
                "Sorting and Grouping: Biggest Single Number",
                "Sorting and Grouping: Customers Who Bought All Products",
                "Advanced Select: The Number of Employees Who Report to Each Employee",
                "Advanced Select: Primary Department for Each Employee",
                "Advanced Select: Triangle Judgement",
                "Advanced Select: Consecutive Numbers",
                "Advanced Select: Product Price at a Given Date",
                "Advanced Select: Last Person to Fit in the Bus",
                "Advanced Select: Count Salary Categories",
                "Advanced Joins: Employees Whose Manager Left the Company",
                "Advanced Joins: Exchange Seats",
                "Advanced Joins: Movie Rating",
                "Advanced Joins: Restaurant Growth",
                "Subqueries: Friend Requests II Who Has the Most Friends",
                "Subqueries: Investments in 2016",
                "Subqueries: Department Top Three Salaries",
                "Advanced String: Fix Names in a Table",
                "Advanced String: Patients With a Condition",
                "Advanced String: Delete Duplicate Emails",
                "Advanced String: Second Highest Salary",
                "Advanced String: Group Sold Products By The Date",
                "Advanced String: List the Products Ordered in a Period",
                "Advanced String: Find Users With Valid E-Mails",
            ],
        },
    ],
}


class Command(BaseCommand):
    help = "Seed SentientAI courses: Data Engineering + SQL Mastery"

    def handle(self, *args, **options):
        # Find instructor user (use first admin if no instructor)
        instructor = User.objects.filter(email="instructor1@lms.local").first()
        if not instructor:
            instructor = User.objects.filter(roles__contains=["admin"]).first()
        if not instructor:
            instructor = User.objects.first()

        for course_data in [DATA_ENGINEERING, SQL_MASTERY]:
            course, created = Course.objects.update_or_create(
                slug=course_data["slug"],
                defaults={
                    "title": course_data["title"],
                    "summary": course_data["summary"],
                    "difficulty": course_data["difficulty"],
                    "estimated_minutes": course_data["estimated_minutes"],
                    "instructor": instructor,
                    "is_published": True,
                    "description_markdown": course_data["summary"],
                },
            )
            action = "Created" if created else "Updated"
            self.stdout.write(f"{action} course: {course.title}")

            # Delete existing modules to avoid duplicates on re-run
            if not created:
                course.modules.all().delete()

            for m_order, module_data in enumerate(course_data["modules"]):
                module = Module.objects.create(
                    course=course,
                    title=module_data["title"],
                    display_order=m_order,
                )
                for l_order, topic in enumerate(module_data["topics"]):
                    # Make a unique slug per lesson
                    base_slug = slugify(f"{course_data['slug']}-{topic}")[:80]
                    Lesson.objects.create(
                        module=module,
                        title=topic,
                        display_order=l_order,
                        content_type="video",  # video so instructors can paste a link
                        duration_minutes=15,
                        is_preview=False,
                    )
                self.stdout.write(f"  Module: {module.title} ({len(module_data['topics'])} lessons)")

        self.stdout.write(self.style.SUCCESS("\nSentientAI courses seeded successfully!"))
