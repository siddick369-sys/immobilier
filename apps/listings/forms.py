from django import forms
from django.forms import inlineformset_factory
from .models import Listing, ListingImage, Location


INPUT_CLASS = 'w-full h-14 bg-surface-container-high border-none rounded-lg px-4 font-body text-on-surface placeholder:text-outline focus:ring-2 focus:ring-primary/20 transition-all'
SELECT_CLASS = 'w-full h-14 bg-surface-container-high border-none rounded-lg px-4 font-body text-on-surface appearance-none focus:ring-2 focus:ring-primary/20 cursor-pointer'
TEXTAREA_CLASS = 'w-full bg-surface-container-high border-none rounded-lg p-4 font-body text-on-surface focus:ring-2 focus:ring-primary/20 transition-all'


class ListingForm(forms.ModelForm):
    city = forms.ChoiceField(
        choices=[('', 'Select city…')] + Location.CITY_CHOICES,
        widget=forms.Select(attrs={'class': SELECT_CLASS, 'id': 'id_city'}),
    )
    neighborhood = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': INPUT_CLASS,
            'placeholder': 'e.g. Bastos',
            'id': 'id_neighborhood',
        }),
    )

    class Meta:
        model = Listing
        fields = [
            'title', 'property_type', 'city', 'neighborhood',
            'price', 'description', 'contact_phone', 'status',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': INPUT_CLASS,
                'placeholder': 'e.g. Modern 3-Bedroom Apartment in Bastos',
            }),
            'property_type': forms.Select(attrs={'class': SELECT_CLASS}),
            'price': forms.NumberInput(attrs={
                'class': 'w-full h-14 bg-surface-container-high border-none rounded-lg px-4 font-headline text-lg font-bold text-primary focus:ring-2 focus:ring-primary/20 transition-all',
                'placeholder': '250000',
            }),
            'description': forms.Textarea(attrs={
                'class': TEXTAREA_CLASS,
                'rows': 5,
                'placeholder': "Describe the property's unique features, proximity to roads, security details, and amenities...",
            }),
            'contact_phone': forms.TextInput(attrs={
                'class': INPUT_CLASS,
                'placeholder': '+237 6XX XXX XXX',
            }),
            'status': forms.Select(attrs={'class': SELECT_CLASS}),
        }

    def __init__(self, *args, **kwargs):
        instance = kwargs.get('instance')
        initial = kwargs.get('initial', {})
        if instance and instance.pk:
            initial.setdefault('city', instance.location.city)
            initial.setdefault('neighborhood', instance.location.neighborhood)
        kwargs['initial'] = initial
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        listing = super().save(commit=False)
        city = self.cleaned_data['city']
        neighborhood = self.cleaned_data['neighborhood'].strip()
        location, _ = Location.objects.get_or_create(city=city, neighborhood=neighborhood)
        listing.location = location
        if commit:
            listing.save()
        return listing


class ListingSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'bg-transparent border-none focus:ring-0 w-full text-on-surface font-medium placeholder:text-outline',
            'placeholder': 'e.g. Bastos, Yaoundé',
        }),
    )
    city = forms.ChoiceField(
        required=False,
        choices=[('', 'Any city')] + Location.CITY_CHOICES,
        widget=forms.Select(attrs={
            'class': 'bg-transparent border-none focus:ring-0 w-full text-on-surface font-medium placeholder:text-outline text-sm',
        }),
    )
    property_type = forms.ChoiceField(
        required=False,
        choices=[('', 'Any type')] + Listing.PROPERTY_TYPE_CHOICES,
        widget=forms.Select(attrs={
            'class': 'bg-transparent border-none focus:ring-0 w-full text-on-surface font-medium text-sm',
        }),
    )
    price_min = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'bg-transparent border-none focus:ring-0 w-full text-on-surface font-medium placeholder:text-outline text-sm',
            'placeholder': 'Min',
        }),
    )
    price_max = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'bg-transparent border-none focus:ring-0 w-full text-on-surface font-medium placeholder:text-outline text-sm',
            'placeholder': 'Max',
        }),
    )


ListingImageFormSet = inlineformset_factory(
    Listing,
    ListingImage,
    fields=['image', 'is_primary'],
    extra=4,
    max_num=10,
    can_delete=True,
    widgets={
        'image': forms.FileInput(attrs={
            'class': 'hidden',
            'accept': 'image/*',
        }),
        'is_primary': forms.CheckboxInput(attrs={
            'class': 'rounded border-outline-variant',
        }),
    },
)
