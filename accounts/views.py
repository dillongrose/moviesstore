from django.shortcuts import render
from django.contrib.auth import login as auth_login, authenticate, logout as auth_logout
from .forms import CustomUserCreationForm, CustomErrorList
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from cart.models import Order

@login_required
def logout(request):
    auth_logout(request)
    return redirect('home.index')

def login(request):
    template_data = {}
    template_data['title'] = 'Login'
    if request.method == 'GET':
        return render(request, 'accounts/login.html', {'template_data': template_data})
    elif request.method == 'POST':
        user = authenticate(request, username = request.POST['username'], password = request.POST['password'])
        if user is None:
            template_data['error'] = 'The username or password is incorrect.'
            return render(request, 'accounts/login.html', {'template_data': template_data})
        else:
            auth_login(request, user)
            return redirect('home.index')

def signup(request):
    template_data = {}
    template_data['title'] = 'Sign Up'

    if request.method == 'GET':
        template_data['form'] = CustomUserCreationForm()
        return render(request, 'accounts/signup.html', {'template_data': template_data})
    elif request.method == 'POST':
        form = CustomUserCreationForm(request.POST, error_class=CustomErrorList)
        if form.is_valid():
            form.save()
            return redirect('accounts.login')
        else:
            template_data['form'] = form
            return render(request, 'accounts/signup.html', {'template_data': template_data})

@login_required
def orders(request):
    template_data = {}
    template_data['title'] = 'Orders'
    template_data['orders'] = request.user.order_set.all()
    return render(request, 'accounts/orders.html', {'template_data': template_data})

@login_required
def subscription(request):
    # Calculate total money spent by user
    total_spent = sum(order.total for order in request.user.order_set.all())
    
    # Determine subscription level
    if total_spent < 15:
        subscription_level = 'Basic'
        level_description = 'Less than $15 spent'
        next_level = 'Medium'
        next_level_amount = 15 - total_spent
    elif total_spent < 30:
        subscription_level = 'Medium'
        level_description = 'Between $15 and $30 spent'
        next_level = 'Premium'
        next_level_amount = 30 - total_spent
    else:
        subscription_level = 'Premium'
        level_description = 'More than $30 spent'
        next_level = None
        next_level_amount = 0
    
    template_data = {}
    template_data['title'] = 'Subscription Level'
    template_data['subscription_level'] = subscription_level
    template_data['level_description'] = level_description
    template_data['total_spent'] = total_spent
    template_data['next_level'] = next_level
    template_data['next_level_amount'] = next_level_amount
    return render(request, 'accounts/subscription.html', {'template_data': template_data})