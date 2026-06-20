"""Seeds Phases 2–10 demo content: skills, courses, enrollments, badges."""
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.models import User
from apps.skills.models import JobRole, RoleSkillRequirement, Skill, SkillCategory, UserSkill
from apps.courses.models import Course, CourseSkill, Lesson, LessonContentArticle, LessonContentVideo, Module, Track
from apps.courses.services.video_link_parser import parse_video_url
from apps.learning.models import Assignment, Enrollment, LessonProgress, Question, QuestionOption, Quiz
from apps.gamification.models import Badge
from apps.external.models import ExternalLearningItem


CATEGORIES = [
    ("SQL", "sql", 1), ("Python", "python", 2), ("Cloud", "cloud", 3),
    ("Data Modeling", "data-modeling", 4), ("Visualization", "visualization", 5),
    ("ETL/ELT", "etl-elt", 6), ("Statistics", "statistics", 7), ("Soft Skills", "soft-skills", 8),
]

SKILLS = {
    "sql": ["SQL", "Window Functions", "Query Optimization"],
    "python": ["Python", "Pandas", "PySpark"],
    "cloud": ["AWS", "GCP", "Azure"],
    "data-modeling": ["Data Modeling", "Dimensional Modeling", "Star Schema"],
    "visualization": ["Tableau", "Power BI", "Looker"],
    "etl-elt": ["ETL/ELT", "Airflow", "dbt"],
    "statistics": ["Statistics", "A/B Testing"],
    "soft-skills": ["Communication", "Stakeholder Management"],
}

JOB_ROLES = [
    ("Data Engineer", "data-engineer"),
    ("Data Analyst", "data-analyst"),
    ("BI Developer", "bi-developer"),
]

DE_REQUIREMENTS = {
    "SQL": 5, "Python": 4, "PySpark": 3, "Airflow": 4, "AWS": 3,
    "Data Modeling": 4, "ETL/ELT": 5, "Statistics": 2,
}

COURSES = [
    {
        "title": "SQL Mastery for Data Analysts",
        "slug": "sql-mastery-analysts",
        "track": "data-analytics",
        "lessons": [
            ("Window Functions Deep Dive", "video", "https://www.youtube.com/watch?v=HXV3zeQKqGY"),
            ("Aggregations Deep Dive", "article", "# Aggregations\n\nMaster GROUP BY and HAVING for analytics."),
            ("CTEs & Subqueries", "video", "https://vimeo.com/1084537"),
        ],
    },
    {
        "title": "Building Data Pipelines with Airflow",
        "slug": "airflow-pipelines",
        "track": "data-engineering",
        "lessons": [
            ("DAG Fundamentals", "video", "https://www.youtube.com/watch?v=M7lc1UVf-VE"),
            ("Operators & Sensors", "video", "https://vimeo.com/1084537"),
            ("Testing Your Pipelines", "article", "# Testing\n\nUnit test DAGs with pytest."),
        ],
    },
    {
        "title": "Dimensional Modeling & Data Warehousing",
        "slug": "dimensional-modeling",
        "track": "business-intelligence",
        "lessons": [
            ("Star Schema Design", "video", "https://www.youtube.com/watch?v=HXV3zeQKqGY"),
            ("Slowly Changing Dimensions", "video", "https://www.youtube.com/watch?v=M7lc1UVf-VE"),
            ("dbt Integration", "article", "# dbt\n\nTransform data in your warehouse with dbt."),
        ],
    },
]

BADGES = [
    ("first-lesson", "First Lesson", {"lessons": 1}),
    ("first-course", "First Course", {"courses": 1}),
    ("5-courses", "5 Courses", {"courses": 5}),
    ("quiz-ace", "Quiz Ace", {"perfect_quiz": True}),
    ("self-directed-learner", "Self-Directed Learner", {"external": 5}),
]


def seed_all():
    cats = {}
    for name, slug, order in CATEGORIES:
        c, _ = SkillCategory.objects.get_or_create(slug=slug, defaults={"name": name, "display_order": order})
        cats[slug] = c

    skill_map = {}
    for cat_slug, names in SKILLS.items():
        for n in names:
            s, _ = Skill.objects.get_or_create(slug=slugify(n), defaults={"name": n, "category": cats[cat_slug]})
            skill_map[n] = s

    roles = {}
    for name, slug in JOB_ROLES:
        r, _ = JobRole.objects.get_or_create(slug=slug, defaults={"name": name, "description": name})
        roles[slug] = r

    de = roles["data-engineer"]
    for skill_name, level in DE_REQUIREMENTS.items():
        if skill_name in skill_map:
            RoleSkillRequirement.objects.get_or_create(
                job_role=de, skill=skill_map[skill_name], defaults={"required_level": level}
            )

    instructor = User.objects.filter(email="instructor1@lms.local").first()
    analyst_role = roles["data-analyst"]
    learner1 = User.objects.filter(email="learner1@lms.local").first()
    if learner1:
        learner1.job_role = analyst_role
        learner1.save()
        UserSkill.objects.get_or_create(user=learner1, skill=skill_map["SQL"], defaults={"self_rated_level": 3})

    for badge_slug, name, criteria in BADGES:
        Badge.objects.get_or_create(slug=badge_slug, defaults={"name": name, "criteria_json": criteria, "icon_url": f"/static/badges/{badge_slug}.svg"})

    for course_data in COURSES:
        track, _ = Track.objects.get_or_create(
            slug=course_data["track"],
            defaults={"title": course_data["track"].replace("-", " ").title(), "is_published": True},
        )
        course, _ = Course.objects.get_or_create(
            slug=course_data["slug"],
            defaults={
                "title": course_data["title"],
                "track": track,
                "summary": f"Learn {course_data['title']}",
                "description_markdown": f"# {course_data['title']}\n\nComprehensive course.",
                "difficulty": "intermediate",
                "estimated_minutes": 180,
                "instructor": instructor,
                "is_published": True,
                "published_at": timezone.now(),
            },
        )
        if skill_map.get("SQL"):
            CourseSkill.objects.get_or_create(course=course, skill=skill_map["SQL"], defaults={"level_taught": 4})
        mod, _ = Module.objects.get_or_create(course=course, display_order=1, defaults={"title": "Module 1"})
        for i, (title, ctype, content) in enumerate(course_data["lessons"]):
            lesson, _ = Lesson.objects.get_or_create(
                module=mod, display_order=i, defaults={"title": title, "content_type": ctype, "duration_minutes": 20},
            )
            if ctype == "video":
                try:
                    parsed = parse_video_url(content if content.startswith("http") else "https://www.youtube.com/watch?v=dQw4w9WgXcQ")
                    LessonContentVideo.objects.update_or_create(
                        lesson=lesson,
                        defaults={
                            "source_url": content,
                            "provider": parsed.provider,
                            "embed_url": parsed.embed_url,
                            "thumbnail_url": parsed.thumbnail_url or "",
                            "supports_progress_tracking": parsed.supports_progress_tracking,
                            "duration_seconds": 600,
                        },
                    )
                except Exception:
                    pass
            elif ctype == "article":
                LessonContentArticle.objects.update_or_create(lesson=lesson, defaults={"body_markdown": content})
            if course_data["slug"] == "sql-mastery-analysts" and i == 2:
                quiz_lesson, _ = Lesson.objects.get_or_create(
                    module=mod, display_order=10,
                    defaults={"title": "SQL Knowledge Check", "content_type": "quiz", "duration_minutes": 15},
                )
                quiz, _ = Quiz.objects.get_or_create(
                    lesson=quiz_lesson,
                    defaults={"title": "SQL Quiz", "pass_threshold_percent": 70, "is_gating": False},
                )
                if not quiz.questions.exists():
                    q = Question.objects.create(quiz=quiz, question_text="Which clause filters groups?", question_type="single", display_order=0)
                    QuestionOption.objects.create(question=q, option_text="WHERE", is_correct=False, display_order=0)
                    QuestionOption.objects.create(question=q, option_text="HAVING", is_correct=True, display_order=1)
                    QuestionOption.objects.create(question=q, option_text="GROUP BY", is_correct=False, display_order=2)
                assign_lesson, _ = Lesson.objects.get_or_create(
                    module=mod, display_order=11,
                    defaults={"title": "Practice Assignment", "content_type": "assignment", "duration_minutes": 30},
                )
                Assignment.objects.get_or_create(
                    lesson=assign_lesson,
                    defaults={
                        "title": "Write a window function query",
                        "instructions_markdown": "Submit a SQL query using ROW_NUMBER() or RANK(). Paste as text or upload a .sql file.",
                        "submission_type": "text",
                    },
                )

        if learner1:
            enr, _ = Enrollment.objects.get_or_create(user=learner1, course=course, defaults={"progress_percent": 30})
            first_lesson = mod.lessons.first()
            if first_lesson:
                LessonProgress.objects.get_or_create(
                    enrollment=enr, lesson=first_lesson,
                    defaults={"status": "completed", "completion_method": "auto"},
                )

    if learner1:
        ExternalLearningItem.objects.get_or_create(
            user=learner1, title="Coursera: Advanced SQL",
            defaults={"provider": "Coursera", "item_type": "course", "status": "completed", "hours_spent": 12},
        )
