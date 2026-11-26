from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Room, RoomMember


@receiver(post_save, sender=Room)
def add_creator_to_members(sender, instance, created, **kwargs):
    if created:
        RoomMember.objects.create(
            user=instance.created_by,
            room=instance
        )