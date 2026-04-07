from django.db import models
from django.conf import settings
from cloudinary.models import CloudinaryField


class Location(models.Model):
    CITY_CHOICES = [
        ('Douala', 'Douala'),
        ('Yaoundé', 'Yaoundé'),
        ('Bafoussam', 'Bafoussam'),
        ('Garoua', 'Garoua'),
        ('Bamenda', 'Bamenda'),
    ]

    city = models.CharField(max_length=100, choices=CITY_CHOICES)
    neighborhood = models.CharField(max_length=100)

    class Meta:
        ordering = ['city', 'neighborhood']
        unique_together = ('city', 'neighborhood')

    def __str__(self):
        return f"{self.neighborhood}, {self.city}"


class Listing(models.Model):
    TYPE_STUDIO = 'studio'
    TYPE_APARTMENT = 'apartment'
    TYPE_ROOM = 'room'
    TYPE_HOUSE = 'house'

    PROPERTY_TYPE_CHOICES = [
        (TYPE_STUDIO, 'Studio'),
        (TYPE_APARTMENT, 'Apartment'),
        (TYPE_ROOM, 'Room'),
        (TYPE_HOUSE, 'House / Villa'),
    ]

    STATUS_AVAILABLE = 'available'
    STATUS_RENTED = 'rented'

    STATUS_CHOICES = [
        (STATUS_AVAILABLE, 'Available'),
        (STATUS_RENTED, 'Rented'),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='listings',
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.PositiveIntegerField(help_text='Monthly rent in FCFA')
    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name='listings',
    )
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE)
    contact_phone = models.CharField(max_length=20)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_primary_image(self):
        img = self.images.filter(is_primary=True).first()
        if not img:
            img = self.images.first()
        return img

    @property
    def is_available(self):
        return self.status == self.STATUS_AVAILABLE

    def formatted_price(self):
        return f"{self.price:,}".replace(',', '.')


class ListingImage(models.Model):
    listing = models.ForeignKey(
        Listing,
        on_delete=models.CASCADE,
        related_name='images',
    )
    image = CloudinaryField('image')
    is_primary = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-is_primary', 'order']

    def __str__(self):
        return f"Image for {self.listing.title}"
