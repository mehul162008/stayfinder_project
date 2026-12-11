from django.shortcuts import render
from .models import *
from .forms import *
from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q, Count, Avg, Min, Max
from django.db import connection, reset_queries
from django.contrib.auth.decorators import login_required, permission_required
import razorpay
from django.conf import settings
from django.db import transaction
from .utils import haversine

# Create your views here.


def home(request):
    return render(request, 'home.html')

def pg_list(request):
    pgs = PG.objects.all()
    return render(request, 'pg_list.html', {'pgs': pgs})

def pg_detail(request, pk):
    pg = get_object_or_404(PG, pk=pk)

    return render(request, 'pg_detail.html', {'pg': pg})


@login_required
@permission_required('listings.change_pg', raise_exception=True)
def edit_pg(request, pk):
    pg = get_object_or_404(PG, pk=pk)

    if request.method == 'POST':
        form = PGForm(request.POST, request.FILES, instance=pg)

        if form.is_valid():
            form.save()
            return redirect('pg_detail', pk=pg.pk)

    else:
        form = PGForm(instance=pg)

    return render(request, 'edit_pg.html', {'form': form, 'pg': pg})


def delete_pg(request, pk):
    pg = get_object_or_404(PG, pk=pk)

    if request.method == 'POST':
        pg.delete()
        return redirect('pg_list')

    return render(request, 'delete_pg_confirm.html', {'pg': pg})



def visit_request(request):

    if request.method == "POST":

        form = VisitRequestForm(request.POST)

        if form.is_valid():

            visitor_name = form.cleaned_data['visitor_name']
            email = form.cleaned_data['email']
            phone = form.cleaned_data['phone']
            visit_date = form.cleaned_data['visit_date']
            people_count = form.cleaned_data['people_count']

            with open("visit_requests.txt", "a") as file:
                file.write(
                    f"{visitor_name}, {email}, {phone}, {visit_date}, {people_count}\n"
                )

            pg_list = PG.objects.all()[:3]

            subject = "StayFinder Visit Request Confirmation"

            message = f"""
Hello {visitor_name},

Your visit request has been submitted successfully.

Visit Date: {visit_date}
People: {people_count}

Thank you for choosing StayFinder.
"""

            html_content = render_to_string(
                'visit_email.html',
                {
                    'visitor_name': visitor_name,
                    'visit_date': visit_date,
                    'people_count': people_count,
                    'pg_list': pg_list
                }
            )

            email_message = EmailMultiAlternatives(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [email]
            )

            email_message.attach_alternative(html_content, "text/html")

            email_message.send()

            return redirect('home')

    else:
        form = VisitRequestForm()

    return render(request, 'visit_request.html', {'form': form})



@login_required
@permission_required('listings.add_pg', raise_exception=True)
def add_pg(request):
    if request.method == 'POST':
        form = PGForm(request.POST, request.FILES)

        if form.is_valid():
            pg = form.save(commit=False)
            pg.owner = request.user
            pg.save()
            return redirect('pg_list')
    else:
        form = PGForm()

    return render(request, 'add_pg.html', {'form': form})


def add_locality(request):
    if request.method == 'POST':
        form = LocalityForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('pg_list')
    else:
        form = LocalityForm()

    return render(request, 'add_locality.html', {'form': form})


@require_POST
def update_beds(request, pk):

    try:
        data = json.loads(request.body)
        n = data.get('available_beds')

        if type(n) is not int or n < 0 or n > 20:
            return JsonResponse(
                {'error': 'Beds must be an integer from 0 to 20'},
                status=400
            )

        pg = get_object_or_404(PG, pk=pk)

        pg.available_beds = n
        pg.save()

        return JsonResponse({
            'pk': pk,
            'name': pg.name,
            'available_beds': n
        })

    except:
        return JsonResponse({'error': 'Invalid request'}, status=400)


def pg_search(request):

    q = request.GET.get('q', '')
    gender = request.GET.get('gender', '')
    max_rent = request.GET.get('max_rent', '')

    pgs = PG.objects.select_related('locality').exclude(available_beds=0)

    if q:
        pgs = pgs.filter(
            Q(name__icontains=q) |
            Q(locality__name__icontains=q)
        )

    if gender:
        pgs = pgs.filter(gender_type=gender)

    if max_rent:
        pgs = pgs.filter(monthly_rent__lte=max_rent)

    return render(request, 'pg_search.html', {'pgs': pgs})



def pg_stats(request):

    stats = PG.objects.aggregate(
        Count('monthly_rent'),
        Avg('monthly_rent'),
        Min('monthly_rent'),
        Max('monthly_rent')
    )

    localities = Locality.objects.annotate(
        pg_count=Count('pg')
    ).order_by('-pg_count')

    return render(request, 'pg_stats.html', {
        'stats': stats,
        'localities': localities
    })


def locality_overview(request):

    if settings.DEBUG:
        reset_queries()

    localities = Locality.objects.prefetch_related('pg_set')

    localities = list(localities)

    if settings.DEBUG:
        print(len(connection.queries))

    return render(request, 'locality_overview.html', {
        'localities': localities
    })


@login_required
def book_pg(request, pk):
    if request.method == 'POST':
        pg = get_object_or_404(PG, pk=pk)

        if pg.available_beds <= 0:
            return redirect('pg_detail', pk=pk)

        booking = Booking.objects.create(
            tenant=request.user,
            pg=pg,
            token_amount=1000,
            status='pending'
        )

        return redirect('booking_detail', pk=booking.pk)

    return redirect('pg_detail', pk=pk)


@login_required
def booking_detail(request, pk):
    booking = get_object_or_404(
        Booking, pk=pk, tenant=request.user
    )

    return render(request, 'booking_detail.html', {
        'booking': booking
    })


@login_required
def create_razorpay_order(request, pk):
    booking = get_object_or_404(
        Booking, pk=pk, tenant=request.user
    )

    if booking.status == 'paid':
        return redirect('booking_detail', pk=booking.pk)

    if booking.pg.available_beds <= 0:
        return redirect('booking_detail', pk=booking.pk)

    client = razorpay.Client(
        auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        )
    )

    order = client.order.create({
        'amount': booking.token_amount * 100,
        'currency': 'INR',
        'payment_capture': 1
    })

    booking.razorpay_order_id = order['id']
    booking.save()

    return render(request, 'razorpay_checkout.html', {
        'booking': booking,
        'order': order,
        'razorpay_key': settings.RAZORPAY_KEY_ID
    })



@login_required
def payment_success(request, pk):
    booking = get_object_or_404(
        Booking, pk=pk, tenant=request.user
    )

    if request.method != 'POST':
        return redirect('booking_detail', pk=booking.pk)

    if booking.status == 'paid':
        return redirect('booking_detail', pk=booking.pk)

    client = razorpay.Client(
        auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        )
    )

    try:
        payment_data = {
            'razorpay_order_id': request.POST.get('razorpay_order_id'),
            'razorpay_payment_id': request.POST.get('razorpay_payment_id'),
            'razorpay_signature': request.POST.get('razorpay_signature')
        }

        if payment_data['razorpay_order_id'] != booking.razorpay_order_id:
            return redirect('booking_detail', pk=booking.pk)

        client.utility.verify_payment_signature(payment_data)

        payment = client.payment.fetch(
            payment_data['razorpay_payment_id']
        )

        # Verify payment details
        if payment['status'] != 'captured':
            return redirect('booking_detail', pk=booking.pk)

        if payment['order_id'] != booking.razorpay_order_id:
            return redirect('booking_detail', pk=booking.pk)

        if payment['amount'] != booking.token_amount * 100:
            return redirect('booking_detail', pk=booking.pk)

        if payment['currency'] != 'INR':
            return redirect('booking_detail', pk=booking.pk)

        with transaction.atomic():

            booking = Booking.objects.select_for_update().get(pk=pk)

            if booking.status == 'pending':

                pg = PG.objects.select_for_update().get(
                    pk=booking.pg_id
                )

                if pg.available_beds > 0:

                    pg.available_beds -= 1
                    pg.save()

                    booking.status = 'paid'
                    booking.save()

    except Exception as e:
        print("Payment verification error:", e)

    return redirect('booking_detail', pk=booking.pk)


@login_required
def payment_cancel(request, pk):
    booking = get_object_or_404(
        Booking, pk=pk, tenant=request.user
    )

    return redirect('booking_detail', pk=booking.pk)


def nearby_pgs(request):

    lat = request.GET.get('lat', '23.07039')
    lng = request.GET.get('lng', '72.52007')
    radius_km = request.GET.get('radius_km', '5')

    try:
        lat = float(lat)
        lng = float(lng)
        radius_km = float(radius_km)

        if not (-90 <= lat <= 90 and -180 <= lng <= 180):
            raise ValueError

        if radius_km < 0:
            raise ValueError

    except (ValueError, TypeError):
        return render(request, 'nearby.html', {
            'pgs': [],
            'error': 'Please enter valid numeric values.',
        })

    all_pgs = PG.objects.filter(
        latitude__isnull=False,
        longitude__isnull=False
    ).select_related('locality')

    nearby_list = []

    for pg in all_pgs:

        distance = haversine(
            lat, lng,
            pg.latitude, pg.longitude
        )

        if distance <= radius_km:
            pg.distance_km = distance
            nearby_list.append(pg)

    nearby_list.sort(key=lambda pg: pg.distance_km)

    for pg in nearby_list:
        pg.distance_km = round(pg.distance_km, 1)

    return render(request, 'nearby.html', {
        'pgs': nearby_list,
        'lat': lat,
        'lng': lng,
        'radius_km': radius_km,
    })


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(
        tenant=request.user
    ).select_related(
        'pg__locality'
    ).order_by('-created_at')

    return render(request, 'my_bookings.html', {
        'bookings': bookings
    })

