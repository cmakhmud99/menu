from django.contrib.auth.decorators import user_passes_test

from restaurants.models import Profile


def is_super_admin(user):
    return user.is_authenticated and user.is_superuser


def is_owner(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    try:
        return user.profile.is_active_owner
    except Profile.DoesNotExist:
        return False


def get_owner_restaurant(user):
    """Return the restaurant assigned to this owner, or None."""
    if not user.is_authenticated:
        return None
    try:
        profile = user.profile
    except Profile.DoesNotExist:
        return None
    if not profile.is_active_owner:
        return None
    return profile.restaurant


super_admin_required = user_passes_test(lambda u: u.is_superuser, login_url="accounts:login")
owner_required = user_passes_test(is_owner, login_url="accounts:login")
