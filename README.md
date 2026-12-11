
# StayFinder – PG & Hostel Booking Platform

StayFinder is a Django-based web application that helps users find and book PG accommodations and hostels.

## Features

- User Registration and Login
- Google Authentication
- Browse PG Listings
- Search and Filter PGs
- Locality-wise PG Listings
- PG Details with Map
- Owner Dashboard
- Add, Edit and Delete PG Listings
- Booking Management
- Razorpay Test Payment Integration
- My Bookings
- Nearby PG Search
- Django Admin Panel

## Technologies Used

- Python
- Django
- SQLite / MySQL
- HTML
- CSS
- Bootstrap
- JavaScript
- Razorpay

## Installation

1. Clone the repository:

   git clone YOUR_GITHUB_REPOSITORY_URL

2. Open the project folder:

   cd stayfinder_project

3. Create a virtual environment:

   python -m venv venv

4. Activate the virtual environment:

   venv\Scripts\activate

5. Install dependencies:

   pip install -r requirements.txt

6. Configure environment variables:

   - DJANGO_SECRET_KEY
   - RAZORPAY_KEY_ID
   - RAZORPAY_KEY_SECRET
   - GOOGLE_OAUTH2_KEY
   - GOOGLE_OAUTH2_SECRET

7. Run migrations:

   python manage.py migrate

8. Start the development server:

   python manage.py runserver

9. Open in browser:

   http://127.0.0.1:8000/

## Admin Panel

Create an admin account:

python manage.py createsuperuser

Admin URL:

http://127.0.0.1:8000/admin/

## Project

StayFinder – Find your perfect stay.
