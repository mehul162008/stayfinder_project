
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile



class SignupForm(UserCreationForm):

    email = forms.EmailField(required=True)

    username = forms.CharField(
        required=False,
        widget=forms.HiddenInput()
    )

    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)

    role = forms.ChoiceField(
        choices=[
            ('Owner', 'Owner'),
            ('Tenant', 'Tenant')
        ],
        required=True
    )

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']

        if commit:
            user.save()

        return user


class OTPForm(forms.Form):

    otp = forms.CharField(max_length=6)

class ProfileForm(forms.ModelForm):

    class Meta:

        model = Profile

        fields = ['full_name', 'phone', 'photo']

def clean_photo(self):

    photo = self.cleaned_data.get('photo')

    if photo and hasattr(photo, 'content_type'):

        if photo.content_type not in ['image/jpeg', 'image/png']:

            raise forms.ValidationError("Only JPG, JPEG and PNG files are allowed.")

        if photo.size > 1024 * 1024:

            raise forms.ValidationError("Image size must be less than 1 MB.")

    return photo