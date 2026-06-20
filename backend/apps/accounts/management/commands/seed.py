"""Seed database with departments, roles, and demo users."""
from django.core.management.base import BaseCommand

from apps.accounts.models import Department, Role, User, UserRole


DEPARTMENTS = [
    ("Data Engineering", "data-engineering"),
    ("Data Analytics", "data-analytics"),
    ("Business Intelligence", "business-intelligence"),
    ("Platform", "platform"),
    ("Other", "other"),
]

ROLES = ["admin", "instructor", "manager", "learner"]


class Command(BaseCommand):
    help = "Seed LMS database with demo data (Phase 1)"

    def handle(self, *args, **options):
        for name, slug in DEPARTMENTS:
            Department.objects.get_or_create(slug=slug, defaults={"name": name})

        for role_name in ROLES:
            Role.objects.get_or_create(name=role_name)

        admin_role = Role.objects.get(name="admin")
        instructor_role = Role.objects.get(name="instructor")
        manager_role = Role.objects.get(name="manager")
        learner_role = Role.objects.get(name="learner")

        de = Department.objects.get(slug="data-engineering")
        da = Department.objects.get(slug="data-analytics")
        bi = Department.objects.get(slug="business-intelligence")

        admin, _ = User.objects.get_or_create(
            email="admin@lms.local",
            defaults={"full_name": "System Admin", "is_staff": True, "is_superuser": True},
        )
        if not admin.check_password("admin1234"):
            admin.set_password("admin1234")
            admin.save()
        UserRole.objects.get_or_create(user=admin, role=admin_role)

        instructors = []
        for i in range(1, 3):
            u, _ = User.objects.get_or_create(
                email=f"instructor{i}@lms.local",
                defaults={"full_name": f"Instructor {i}", "department": de},
            )
            if not u.check_password("instructor1234"):
                u.set_password("instructor1234")
                u.save()
            UserRole.objects.get_or_create(user=u, role=instructor_role)
            UserRole.objects.get_or_create(user=u, role=learner_role)
            instructors.append(u)

        managers = []
        for i, dept in enumerate([de, da, bi], start=1):
            u, _ = User.objects.get_or_create(
                email=f"manager{i}@lms.local",
                defaults={"full_name": f"Manager {i}", "department": dept, "job_title": "Engineering Manager"},
            )
            if not u.check_password("manager1234"):
                u.set_password("manager1234")
                u.save()
            UserRole.objects.get_or_create(user=u, role=manager_role)
            UserRole.objects.get_or_create(user=u, role=learner_role)
            managers.append(u)

        learner_names = [
            "Sarah Chen", "Mike Johnson", "Priya Patel", "Alex Kim", "Jordan Lee",
            "Taylor Brooks", "Casey Nguyen", "Riley Martinez", "Sam Wilson", "Jamie Fox",
            "Chris Davis", "Morgan Blake", "Quinn Reed", "Avery Stone", "Drew Hayes",
        ]
        depts_cycle = [de, da, bi, de, da]

        for i, name in enumerate(learner_names, start=1):
            dept = depts_cycle[(i - 1) % len(depts_cycle)]
            manager = managers[(i - 1) % len(managers)]
            u, _ = User.objects.get_or_create(
                email=f"learner{i}@lms.local",
                defaults={
                    "full_name": name,
                    "department": dept,
                    "manager": manager,
                    "job_title": "Data Analyst" if dept == da else "Data Engineer",
                },
            )
            if not u.check_password("learner1234"):
                u.set_password("learner1234")
                u.save()
            UserRole.objects.get_or_create(user=u, role=learner_role)

        from apps.accounts.management.commands.seed_content import seed_all

        seed_all()

        self.stdout.write(self.style.SUCCESS("Seed complete (all phases)."))
        self.stdout.write("Admin: admin@lms.local / admin1234")
        self.stdout.write("Learner: learner1@lms.local / learner1234")
