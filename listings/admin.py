
from django.contrib import admin
from .models import Locality, PG, Booking

# Register your models here.

@admin.register(Locality)
class LocalityAdmin(admin.ModelAdmin):
    list_display = ('name', 'city')
    search_fields = ('name', 'city')


@admin.register(PG)
class PGAdmin(admin.ModelAdmin):
    list_display = ('name', 'locality', 'monthly_rent', 'gender_type', 'available_beds', 'rent_band')
    list_filter = ('gender_type', 'locality')
    search_fields = ('name', 'locality__name')
    ordering = ('monthly_rent',)

    fields = (
        'name',
        'locality',
        'monthly_rent',
        'gender_type',
        'available_beds',
        'photo',
        'owner',
        'latitude',
        'longitude',
    )

    def rent_band(self, obj):
        if obj.monthly_rent < 8000:
            return "Budget"
        elif obj.monthly_rent <= 12000:
            return "Moderate"
        else:
            return "Premium"

    rent_band.short_description = "Rent Category"


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('tenant', 'pg', 'token_amount', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('tenant__username', 'pg__name')
