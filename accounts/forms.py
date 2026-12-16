from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import UserProfile


class SignUpForm(UserCreationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'autocomplete': 'username', 'autocapitalize': 'none'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'autocomplete': 'email'}))

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email


class LoginForm(forms.Form):
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'autocomplete': 'username', 'autocapitalize': 'none'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}))


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ('display_name', 'profile_photo', 'city', 'bio')
        labels = {
            'display_name': 'Name',
            'profile_photo': 'Profile picture',
            'city': 'City',
            'bio': 'About you',
        }
        widgets = {
            'display_name': forms.TextInput(attrs={'placeholder': 'Your name', 'autocomplete': 'name'}),
            'profile_photo': forms.FileInput(attrs={
                'accept': 'image/jpeg,image/png,image/webp,image/gif',
            }),
            'city': forms.TextInput(attrs={'placeholder': 'Your city', 'autocomplete': 'address-level2'}),
            'bio': forms.Textarea(attrs={'placeholder': 'A little about yourself…', 'rows': 4}),
        }

    def clean_profile_photo(self):
        photo = self.cleaned_data.get('profile_photo')
        if not photo or photo is False:
            return photo
        if photo.size > 5 * 1024 * 1024:
            raise forms.ValidationError('Choose an image smaller than 5 MB.')
        signature = photo.read(12)
        photo.seek(0)
        valid_image = (
            signature.startswith(b'\xff\xd8\xff') or
            signature.startswith(b'\x89PNG\r\n\x1a\n') or
            signature.startswith((b'GIF87a', b'GIF89a')) or
            (signature.startswith(b'RIFF') and signature[8:12] == b'WEBP')
        )
        if not valid_image:
            raise forms.ValidationError('Upload a JPG, PNG, WEBP, or GIF image.')
        return photo
