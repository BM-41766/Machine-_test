from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Task, AuditLog

@receiver(post_save, sender=Task)
def task_audit_log(sender, instance, created, **kwargs):
    # We expect serializers to attach instance._actor before saving
    actor = getattr(instance, '_actor', None)
    action = 'created' if created else 'updated'
    note = f"status={instance.status}; assigned_to_id={getattr(instance.assigned_to, 'id', None)}"
    AuditLog.objects.create(task=instance, actor=actor, action=action, note=note)
