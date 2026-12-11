
import time
import secrets
import random

from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.contrib.auth.models import User, Group
from django.contrib.auth import authenticate, login, logout
from django.conf import settings
from django.contrib.auth.forms import SetPasswordForm
from django.db.models import Sum

from listings.models import PG
from .models import Profile
from .forms import ProfileForm, SignupForm
from django.contrib.auth.decorators import login_required
from .sms import send_sms


def register(request):

    if request.method == "POST":

        form = SignupForm(request.POST)

        if form.is_valid():

            user = form.save()

            role = form.cleaned_data['role']

            group, created = Group.objects.get_or_create(name=role)

            user.groups.add(group)

            msg = "Registration successfully!!"

            return render(request, "register.html", {
                'msg': msg,
                'form': SignupForm()
            })

    else:
        form = SignupForm()

    return render(request, "register.html", {'form': form})


def user_login(request):

    if request.method == "POST":

        username = request.POST['email']
        password = request.POST['password']

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        else:
            msg = "Invalid username/email or password!!"
            return render(request, "login.html", {'msg': msg})

    else:
        return render(request, "login.html")


def user_logout(request):

    logout(request)
    return redirect('home')



def forgot_password(request):

    if request.method == "POST":

        email = request.POST['email']

        try:

            users = User.objects.filter(email=email)

            if users.count() != 1:
                    return render(request, 'forgot_password.html', {
                        'msg': 'Multiple accounts found with this email. Please contact admin.'
                    })

            user = users.first()

            otp = random.randint(100000, 999999)

            request.session['otp'] = str(otp)
            request.session['email'] = email
            request.session['tries'] = 0

            request.session.set_expiry(settings.OTP_VALIDITY_SECONDS)

            link = request.build_absolute_uri('/members/verify-otp/')

            send_mail(
                'Password Reset OTP',
                f'Your OTP is {otp}. Verify your OTP using this link: {link}',
                'stayfinder@example.com',
                [email],
                fail_silently=False
            )

            profile = Profile.objects.get(user=user)

            if profile.phone:
                send_sms(
                    profile.phone,
                    f'Your StayFinder password reset OTP is {otp}'
                )

        except User.DoesNotExist:

            pass

        except Profile.DoesNotExist:

            pass

        return redirect('verify_otp')

    return render(request, 'forgot_password.html')



def verify_otp(request):

    if 'otp' not in request.session:

        return redirect('forgot_password')

    if request.method == "POST":

        otp = request.POST['otp']

        if otp == request.session['otp']:

            request.session['otp_verified'] = True

            return redirect('reset_password')

        else:

            request.session['tries'] += 1

            if request.session['tries'] >= 3:

                request.session.pop('otp', None)
                request.session.pop('email', None)
                request.session.pop('tries', None)

                return redirect('forgot_password')

            msg = "Invalid OTP. Try again."

            return render(request, 'verify_otp.html', {'msg': msg})

    return render(request, 'verify_otp.html')

def reset_password(request):

    email = request.session.get('email')
    user = User.objects.get(email=email)

    form = SetPasswordForm(user, request.POST)

    if request.method == "POST":

        if form.is_valid():

            form.save()

            request.session.flush()

            return redirect('login')

    else:

        form = SetPasswordForm(user)

    return render(request, 'set_new_password.html', {'form': form})

def profile_edit(request):

    if not request.user.is_authenticated:

        return redirect('login')

    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":

        form = ProfileForm(request.POST, request.FILES, instance=profile)

        if form.is_valid():

            form.save()

            return redirect('profile_edit')

    else:

        form = ProfileForm(instance=profile)

    return render(request, 'profile_edit.html', {'form': form})


@login_required
def dashboard(request):

    if request.user.groups.filter(name='Owner').exists():

        pgs = PG.objects.filter(owner=request.user)

        total_beds = pgs.aggregate(Sum('available_beds'))['available_beds__sum'] or 0

        return render(request, 'owner_dashboard.html', {
            'pgs': pgs,
            'total_beds': total_beds
        })

    else:

        pgs = PG.objects.filter(available_beds__gt=0).order_by('monthly_rent')[:5]

        return render(request, 'tenant_dashboard.html', {
            'pgs': pgs
        })


