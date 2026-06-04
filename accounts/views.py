from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from missing.models import MissingPerson
from found.models import FoundPerson

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful! Welcome to FindMe Kenya.")
            return redirect('accounts:dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'accounts/signup.html', {'form': form})

@login_required
def dashboard_view(request):
    my_missing = MissingPerson.objects.filter(reporter=request.user).order_by('-created_at')
    my_found = FoundPerson.objects.filter(reporter=request.user).order_by('-created_at')
    context = {
        'my_missing': my_missing,
        'my_found': my_found
    }
    return render(request, 'accounts/dashboard.html', context)