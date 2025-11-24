def user_profile(request):
    context = {}
    if request.user.is_authenticated:
        context['user_has_driver'] = hasattr(request.user, 'driver')
        context['user_is_customer'] = hasattr(request.user, 'customer')
    return context