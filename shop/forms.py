from django import forms


class CheckoutForm(forms.Form):
    full_name = forms.CharField(
        max_length=160,
        label='Full name',
        widget=forms.TextInput(attrs={'autocomplete': 'name', 'placeholder': 'Your name'}),
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'autocomplete': 'email', 'placeholder': 'you@example.com'}),
    )
    address = forms.CharField(
        max_length=240,
        label='Address',
        widget=forms.TextInput(attrs={'autocomplete': 'street-address', 'placeholder': 'Street and number'}),
    )
    city = forms.CharField(
        max_length=120,
        label='City',
        widget=forms.TextInput(attrs={'autocomplete': 'address-level2', 'placeholder': 'City'}),
    )
    country = forms.CharField(
        max_length=120,
        label='Country',
        widget=forms.TextInput(attrs={'autocomplete': 'country-name', 'placeholder': 'Country'}),
    )
