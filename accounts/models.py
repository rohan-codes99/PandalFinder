from django.conf import settings
from django.db import models


class Pandal(models.Model):
    class Category(models.TextChoices):
        GANPATI = 'ganpati', 'Ganpati pandals'
        DURGA_DEVI = 'durga_devi', 'Durga Devi pandals'

    festival_category = models.CharField(
        max_length=24,
        choices=Category.choices,
        default=Category.GANPATI,
        db_index=True,
    )
    name = models.CharField(max_length=140)
    name_marathi = models.CharField(max_length=140, blank=True, default='')
    city = models.CharField(max_length=100, db_index=True)
    area = models.CharField(max_length=120, blank=True)
    address = models.CharField(max_length=240, blank=True)
    description = models.TextField(blank=True)
    photo = models.FileField(upload_to='pandals/', blank=True)
    latitude = models.DecimalField(max_digits=18, decimal_places=15, blank=True, null=True)
    longitude = models.DecimalField(max_digits=18, decimal_places=15, blank=True, null=True)
    website_url = models.URLField(blank=True)
    contact_email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=32, blank=True)
    favorites = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='saved_pandals', blank=True)
    created_at = models.DateTimeField(auto_now_add=True) 
    
    class Meta: 
        ordering = ('city', 'name')

    def __str__(self):
        return f'{self.name} — {self.city}'


class FounderProfile(models.Model):
    name = models.CharField(max_length=120, default='Rohan Rajguru')
    role = models.CharField(max_length=120, default='Founder, PandalFinder')
    story = models.TextField(default='I started PandalFinder to make it easier for people to discover the pandals and celebrations around them.')
    photo = models.FileField(upload_to='founder/', blank=True)
    instagram_url = models.URLField(blank=True)
    whatsapp_url = models.URLField(blank=True)

    class Meta:
        verbose_name = 'Founder profile'
        verbose_name_plural = 'Founder profile'

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    display_name = models.CharField(max_length=120, blank=True)
    profile_photo = models.FileField(upload_to='profiles/', blank=True)
    city = models.CharField(max_length=100, blank=True)
    bio = models.CharField(max_length=500, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.display_name or self.user.get_username()
