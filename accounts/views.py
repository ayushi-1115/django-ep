from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .forms import SignUpForm, ProfileForm, UserForm
@require_POST
def custom_logout(request):
    logout(request)
    return render(request, 'registration/logged_out.html')

def home(request):
    return render(request, 'home.html')

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        profile_form = ProfileForm(request.POST, request.FILES)
        if form.is_valid() and profile_form.is_valid():
            user = form.save()
            # Profile is created by signal, so just update it
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            profile = user.profile  # This will not create a new profile, just access the one created by the signal
            profile.bio = profile_form.cleaned_data.get('bio')
            profile.phone = profile_form.cleaned_data.get('phone')
            avatar = profile_form.cleaned_data.get('avatar')
            if avatar:
                profile.avatar = avatar
            profile.save()
            return redirect('courses:course-list')
    else:
        form = SignUpForm()
        profile_form = ProfileForm()
    return render(request, 'accounts/signup.html', {'form': form, 'profile_form': profile_form})

@login_required
def profile_detail(request):
    return render(request, 'accounts/profile.html', {'profile': request.user.profile})




@login_required
def profile_edit(request):
    user = request.user
    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=user.profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('accounts:profile-detail')
    else:
        user_form = UserForm(instance=user)
        profile_form = ProfileForm(instance=user.profile)
    return render(request, 'accounts/profile_edit.html', {'user_form': user_form, 'profile_form': profile_form})
