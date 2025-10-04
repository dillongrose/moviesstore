from django import template

register = template.Library()

@register.filter
def is_voted_by_user(petition, user):
    """Check if a petition is voted by a specific user"""
    if not user or not user.is_authenticated:
        return False
    return petition.is_voted_by_user(user)
