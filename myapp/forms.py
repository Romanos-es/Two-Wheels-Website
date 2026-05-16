from django import forms
from django.contrib.auth.models import User


class RegistrationForm(forms.ModelForm):
    full_name = forms.CharField(
        label='Full name',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Your full name'})
    )
    email = forms.EmailField(
        label='Email',
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'})
    )
    password1 = forms.CharField(
        label='Password',
        strip=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'Create a password'})
    )
    password2 = forms.CharField(
        label='Confirm password',
        strip=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'Repeat your password'})
    )

    class Meta:
        model = User
        fields = ['email']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('A user with that email already exists.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'The two password fields didn’t match.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        email = self.cleaned_data['email']
        full_name = self.cleaned_data['full_name'].strip()
        user.username = email
        user.email = email
        if ' ' in full_name:
            first_name, last_name = full_name.split(' ', 1)
            user.first_name = first_name
            user.last_name = last_name
        else:
            user.first_name = full_name
            user.last_name = ''
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


class CheckoutForm(forms.Form):
    full_name = forms.CharField(
        label='Full name',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Name on order', 'class': 'form-control'})
    )
    email = forms.EmailField(
        label='Email',
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com', 'class': 'form-control'})
    )
    payment_method = forms.ChoiceField(
        label='Payment method',
        choices=[
            ('card', 'Credit / Debit Card'),
            ('mpesa', 'M-Pesa'),
            ('cod', 'Cash on Delivery'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'payment-methods'}),
        initial='card',
    )
    notes = forms.CharField(
        label='Order notes',
        required=False,
        widget=forms.Textarea(attrs={'placeholder': 'Leave a note for delivery or payment', 'class': 'form-control', 'rows': 4}),
    )
