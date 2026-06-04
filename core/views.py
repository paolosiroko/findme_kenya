from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.generic import TemplateView
from django.http import JsonResponse
from django.urls import reverse

from missing.models import MissingPerson
from found.models import FoundPerson
from core.models import CaseInformationMessage

class MainLandingView(TemplateView):
    template_name = 'core/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Pull recent entries to match your previous home context variables
        context['latest_missing'] = MissingPerson.objects.filter(status='Verified').order_by('-created_at')[:3]
        context['latest_found'] = FoundPerson.objects.filter(status='Verified').order_by('-created_at')[:3]

        # Consolidated unified statistics matrix engine supporting both cases types
        total_m_resolved = MissingPerson.objects.filter(status='Resolved').count()
        total_f_resolved = FoundPerson.objects.filter(status='Resolved').count()

        context['stats'] = {
            'active_missing': MissingPerson.objects.filter(status='Verified').count(),
            'found_reported': FoundPerson.objects.filter(status='Verified').count(),
            'reunited': total_m_resolved + total_f_resolved,
            'counties_covered': MissingPerson.objects.values('county').distinct().count(),
        }

        # Safe fallback: Pull banner alerts checking both case variants if verified
        context['urgent_alerts'] = MissingPerson.objects.filter(
            status='Verified'
        ).order_by('-created_at')[:3]

        return context


def submit_lead(request):
    """
    Saves anonymous details from citizens providing tips regarding dynamic safety reports.
    """
    if request.method == "POST":
        ref = request.POST.get('case_reference')
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        details = request.POST.get('details')

        CaseInformationMessage.objects.create(
            case_reference=ref,
            informant_name=name,
            informant_phone=phone,
            information_details=details
        )
        messages.success(request, "Your lead comment has been added successfully.")

        if "FMK-M-" in ref:
            case_obj = MissingPerson.objects.filter(reference_number=ref).first()
            if case_obj:
                return redirect('missing:missing_detail', pk=case_obj.pk)
        elif "FMK-F-" in ref:
            case_obj = FoundPerson.objects.filter(reference_number=ref).first()
            if case_obj:
                return redirect('found:found_detail', pk=case_obj.pk)

    return redirect('core:home')


def map_markers_geojson_api(request):
    """
    Generates an optimized GeoJSON feature stream map feed for Leaflet to consume
    """
    cases = MissingPerson.objects.filter(status='Verified').exclude(latitude__isnull=True)
    features = []

    for case in cases:
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [float(case.longitude), float(case.latitude)]
            },
            "properties": {
                "name": case.full_name,
                "location": f"{case.location_details}, {case.county if case.county else ''}",
                # Fallback handler if detail route name uses missing_detail
                "url": reverse('missing:missing_detail', kwargs={'pk': case.id})
            }
        })

    return JsonResponse({
        "type": "FeatureCollection",
        "features": features
    }, safe=False)