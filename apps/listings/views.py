from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.conf import settings

from .models import Listing, Location
from .forms import ListingForm, ListingImageFormSet, ListingSearchForm


def home(request):
    form = ListingSearchForm(request.GET or None)
    featured = Listing.objects.filter(
        status=Listing.STATUS_AVAILABLE,
        is_verified=True,
    ).prefetch_related('images').select_related('location')[:4]

    if not featured:
        featured = Listing.objects.filter(
            status=Listing.STATUS_AVAILABLE,
        ).prefetch_related('images').select_related('location')[:4]

    popular_areas = Location.objects.all()[:6]

    return render(request, 'listings/home.html', {
        'form': form,
        'featured_listings': featured,
        'popular_areas': popular_areas,
    })


def listing_list(request):
    form = ListingSearchForm(request.GET or None)
    qs = Listing.objects.filter(
        status=Listing.STATUS_AVAILABLE
    ).prefetch_related('images').select_related('location')

    q = request.GET.get('q', '').strip()
    city = request.GET.get('city', '').strip()
    property_type = request.GET.get('property_type', '').strip()
    price_min = request.GET.get('price_min', '').strip()
    price_max = request.GET.get('price_max', '').strip()

    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
    if city:
        qs = qs.filter(location__city=city)
    if property_type:
        qs = qs.filter(property_type=property_type)
    if price_min:
        try:
            qs = qs.filter(price__gte=int(price_min))
        except ValueError:
            pass
    if price_max:
        try:
            qs = qs.filter(price__lte=int(price_max))
        except ValueError:
            pass

    paginator = Paginator(qs, getattr(settings, 'LISTINGS_PER_PAGE', 9))
    page_obj = paginator.get_page(request.GET.get('page'))

    active_filters = []
    if city:
        active_filters.append(('city', city))
    if property_type:
        active_filters.append(('type', property_type))
    if price_min and price_max:
        active_filters.append(('price', f'{price_min}–{price_max} FCFA'))
    elif price_min:
        active_filters.append(('price', f'From {price_min} FCFA'))
    elif price_max:
        active_filters.append(('price', f'Up to {price_max} FCFA'))

    return render(request, 'listings/listing_list.html', {
        'form': form,
        'page_obj': page_obj,
        'total_count': paginator.count,
        'active_filters': active_filters,
        'search_city': city,
        'q': q,
    })


def listing_detail(request, pk):
    listing = get_object_or_404(
        Listing.objects.prefetch_related('images').select_related('location', 'owner'),
        pk=pk,
    )
    show_phone = request.GET.get('show_phone') == '1'
    return render(request, 'listings/listing_detail.html', {
        'listing': listing,
        'show_phone': show_phone,
    })


@login_required
def listing_create(request):
    form = ListingForm(request.POST or None)
    formset = ListingImageFormSet(request.POST or None, request.FILES or None)

    if request.method == 'POST' and form.is_valid() and formset.is_valid():
        listing = form.save(commit=False)
        listing.owner = request.user
        listing.save()
        formset.instance = listing
        formset.save()
        messages.success(request, 'Your listing has been published!')
        return redirect('listings:detail', pk=listing.pk)

    return render(request, 'listings/listing_form.html', {
        'form': form,
        'formset': formset,
        'action': 'Create',
    })


@login_required
def listing_edit(request, pk):
    listing = get_object_or_404(Listing, pk=pk, owner=request.user)
    form = ListingForm(request.POST or None, instance=listing)
    formset = ListingImageFormSet(
        request.POST or None,
        request.FILES or None,
        instance=listing,
    )

    if request.method == 'POST' and form.is_valid() and formset.is_valid():
        form.save()
        formset.save()
        messages.success(request, 'Listing updated successfully.')
        return redirect('listings:detail', pk=listing.pk)

    return render(request, 'listings/listing_form.html', {
        'form': form,
        'formset': formset,
        'listing': listing,
        'action': 'Edit',
    })


@login_required
def listing_delete(request, pk):
    listing = get_object_or_404(Listing, pk=pk, owner=request.user)
    if request.method == 'POST':
        listing.delete()
        messages.success(request, 'Listing deleted.')
        return redirect('listings:dashboard')
    return render(request, 'listings/listing_confirm_delete.html', {'listing': listing})


@login_required
def dashboard(request):
    user_listings = Listing.objects.filter(
        owner=request.user
    ).prefetch_related('images').select_related('location').order_by('-created_at')

    total = user_listings.count()
    available_count = user_listings.filter(status=Listing.STATUS_AVAILABLE).count()
    rented_count = user_listings.filter(status=Listing.STATUS_RENTED).count()

    return render(request, 'listings/dashboard.html', {
        'listings': user_listings,
        'total': total,
        'available_count': available_count,
        'rented_count': rented_count,
    })
