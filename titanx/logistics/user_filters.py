from django import template

register = template.Library()

@register.filter
def has_driver(user):
    return hasattr(user, 'driver')