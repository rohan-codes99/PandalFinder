from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import LoginForm, SignUpForm, UserProfileForm
from .models import FounderProfile, Pandal, UserProfile


def home(request):
    return render(request, 'accounts/home.html')


def about(request):
    founder = FounderProfile.objects.first()
    return render(request, 'accounts/about.html', {'founder': founder})


@login_required
def pandal_list(request):
    query = request.GET.get('q', '').strip()
    city = request.GET.get('city', '').strip()
    area = request.GET.get('area', '').strip()
    category = request.GET.get('category', '').strip()
    valid_categories = {value for value, _label in Pandal.Category.choices}
    if category not in valid_categories:
        category = ''
    pandals = Pandal.objects.all()
    if query:
        pandals = pandals.filter(
            Q(name__icontains=query) | Q(name_marathi__icontains=query) | Q(city__icontains=query) |
            Q(area__icontains=query) | Q(address__icontains=query) |
            Q(description__icontains=query)
        )
    if city:
        pandals = pandals.filter(city__iexact=city)
    if area:
        pandals = pandals.filter(area__iexact=area)
    if category:
        pandals = pandals.filter(festival_category=category)
    context = {
        'pandals': pandals,
        'query': query,
        'selected_city': city,
        'selected_area': area,
        'selected_category': category,
        'categories': Pandal.Category.choices,
        'saved_pandal_ids': set(request.user.saved_pandals.values_list('id', flat=True)),
        'return_url': request.get_full_path(),
        'cities': Pandal.objects.order_by('city').values_list('city', flat=True).distinct(),
        'areas': Pandal.objects.exclude(area='').order_by('area').values_list('area', flat=True).distinct(),
    }
    return render(request, 'accounts/pandal_list.html', context)


@login_required
def pandal_detail(request, pk):
    pandal = get_object_or_404(Pandal, pk=pk)
    return render(request, 'accounts/pandal_detail.html', {
        'pandal': pandal,
        'saved_pandal_ids': set(request.user.saved_pandals.values_list('id', flat=True)),
        'return_url': request.get_full_path(),
    })


@login_required
@require_POST
def toggle_favorite(request, pk):
    pandal = get_object_or_404(Pandal, pk=pk)
    saved = pandal.favorites.filter(pk=request.user.pk).exists()
    if saved:
        pandal.favorites.remove(request.user)
        messages.info(request, 'Pandal removed from your saved places.')
    else:
        pandal.favorites.add(request.user)
        messages.success(request, 'Pandal saved to your account.')

    next_url = request.POST.get('next', '')
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)
    return redirect('pandal_detail', pk=pandal.pk)

def signup(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = SignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Your account is ready. Welcome to PandalFinder!')
        return redirect('dashboard')
    return render(request, 'accounts/signup.html', {'form': form})


def sign_in(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request.POST or None)
    next_url = request.POST.get('next', '') or request.GET.get('next', '')
    if request.method == 'POST' and form.is_valid():
        user = authenticate(request, username=form.cleaned_data['username'], password=form.cleaned_data['password'])
        if user is not None:
            login(request, user)
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
                return redirect(next_url)
            return redirect('pandal_list')
        form.add_error(None, 'That username and password do not match.')
    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


@login_required
def dashboard(request):
    profile, _ = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={'display_name': request.user.get_full_name().strip() or request.user.username},
    )
    form = UserProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        old_photo_name = profile.profile_photo.name
        profile = form.save()
        if old_photo_name and old_photo_name != profile.profile_photo.name:
            profile.profile_photo.storage.delete(old_photo_name)
        messages.success(request, 'Your profile has been updated.')
        return redirect('dashboard')
    profile_name = profile.display_name or request.user.get_full_name().strip() or request.user.username
    saved_pandals = request.user.saved_pandals.all()
    return render(request, 'accounts/dashboard.html', {
        'profile': profile,
        'profile_form': form,
        'profile_name': profile_name,
        'saved_pandals': saved_pandals,
        'saved_pandal_ids': set(saved_pandals.values_list('id', flat=True)),
        'return_url': request.get_full_path(),
    })


@require_POST
def sign_out(request):
    logout(request)
    return redirect('home')

