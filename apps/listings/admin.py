from django.contrib import admin
from .models import Listing, ListingImage, Location


class ListingImageInline(admin.TabularInline):
    model = ListingImage
    extra = 1
    fields = ('image', 'is_primary', 'order')


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('neighborhood', 'city')
    list_filter = ('city',)
    search_fields = ('neighborhood', 'city')


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'owner', 'property_type', 'price',
        'location', 'status', 'is_verified', 'created_at',
    )
    list_filter = ('status', 'is_verified', 'property_type', 'location__city')
    search_fields = ('title', 'description', 'owner__email', 'location__neighborhood')
    list_editable = ('is_verified', 'status')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [ListingImageInline]
    actions = ['mark_verified', 'mark_unverified']

    @admin.action(description='Mark selected listings as Verified')
    def mark_verified(self, request, queryset):
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} listing(s) marked as verified.')

    @admin.action(description='Remove verification from selected listings')
    def mark_unverified(self, request, queryset):
        updated = queryset.update(is_verified=False)
        self.message_user(request, f'{updated} listing(s) marked as unverified.')


@admin.register(ListingImage)
class ListingImageAdmin(admin.ModelAdmin):
    list_display = ('listing', 'is_primary', 'order')
    list_filter = ('is_primary',)
