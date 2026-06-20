from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.accounts.models import Role, User, UserRole


@receiver(post_save, sender=User)
def assign_default_learner_role(sender, instance, created, **kwargs):
    if created and not instance.is_superuser:
        learner_role, _ = Role.objects.get_or_create(name="learner")
        UserRole.objects.get_or_create(user=instance, role=learner_role)
