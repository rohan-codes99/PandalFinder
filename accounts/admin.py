from django.contrib import admin

from .models import FounderProfile, Pandal, UserProfile


@admin.register(Pandal)
class PandalAdmin(admin.ModelAdmin):
    list_display = ('name', 'name_marathi', 'festival_category', 'city', 'area')
    list_filter = ('festival_category', 'city')
    search_fields = ('name', 'name_marathi', 'city', 'area', 'address')
    ordering = ('city', 'name')


@admin.register(FounderProfile)
class FounderProfileAdmin(admin.ModelAdmin):
    list_display = ('name', 'role')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('display_name', 'user', 'city', 'updated_at')
    search_fields = ('display_name', 'user__username', 'user__email', 'city')
