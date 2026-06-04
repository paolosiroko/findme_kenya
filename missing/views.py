from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.db.models import Q
from .models import MissingPerson
from .forms import MissingPersonForm
from core.models import COUNTY_CHOICES, GENDER_CHOICES, CaseInformationMessage
from django.views.generic import ListView, DetailView



def missing_list(request):
    # Only verified reports shown to regular visitors by default
    queryset = MissingPerson.objects.filter(status='Verified').order_by('-created_at')

    # Advanced Filter processing
    search_query = request.GET.get('search', '')
    county_query = request.GET.get('county', '')
    gender_query = request.GET.get('gender', '')

    if search_query:
        queryset = queryset.filter(Q(full_name__icontains=search_query) | Q(reference_number__icontains=search_query))
    if county_query:
        queryset = queryset.filter(county=county_query)
    if gender_query:
        queryset = queryset.filter(gender=gender_query)

    paginator = Paginator(queryset, 6)  # Small numbers ideal for lightweight paging
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'counties': COUNTY_CHOICES,
        'genders': GENDER_CHOICES,
    }
    return render(request, 'missing/list.html', context)


def missing_detail(request, pk):
    report = get_object_or_404(MissingPerson, pk=pk)

    # Simple Tracking Metrics Increment
    report.views_count += 1
    report.save(update_fields=['views_count'])
    # FETCH LEADS: Get all logged messages for this case reference
    leads = CaseInformationMessage.objects.filter(case_reference=report.reference_number).order_by('-created_at')

    related_cases = MissingPerson.objects.filter(county=report.county, status='Verified').exclude(id=report.id)[:3]

    return render(request, 'missing/case_detail_v2.html', {
        'report': report,
        'related_cases': related_cases,
        'leads': leads  # Pass them to the context
    })


@login_required
def create_missing(request):
    if request.method == 'POST':
        form = MissingPersonForm(request.POST, request.FILES)
        if form.is_valid():
            new_report = form.save(commit=False)
            new_report.reporter = request.user
            new_report.status = 'Pending'  # Needs moderation checklist clear
            new_report.save()

            # Send Notification confirmation
            send_mail(
                'Missing Case Received Successfully',
                f'Thank you for reporting. Your Reference is {new_report.reference_number}. It is pending review.',
                'noreply@findmekenya.org',
                [new_report.contact_email],
                fail_silently=True,
            )
            messages.success(request, "Report submitted successfully! It is currently awaiting validation review.")
            return redirect('accounts:dashboard')
    else:
        form = MissingPersonForm()
    return render(request, 'missing/form.html', {'form': form, 'title': 'Report Missing Person'})


@login_required
def edit_missing(request, pk):
    report = get_object_or_404(MissingPerson, pk=pk, reporter=request.user)
    if request.method == 'POST':
        form = MissingPersonForm(request.POST, request.FILES, instance=report)
        if form.is_valid():
            form.save()
            messages.success(request, "Report record updated successfully.")
            return redirect('accounts:dashboard')
    else:
        form = MissingPersonForm(instance=report)
    return render(request, 'missing/form.html', {'form': form, 'title': 'Edit Missing Report'})


@login_required
def resolve_missing(request, pk):
    report = get_object_or_404(MissingPerson, pk=pk, reporter=request.user)
    report.status = 'Resolved'
    report.save()
    messages.success(request, "Case marked as resolved.")
    return redirect('accounts:dashboard')


def abuse_missing(request, pk):
    report = get_object_or_404(MissingPerson, pk=pk)
    report.abuse_reports += 1
    report.save()
    messages.warning(request, "Thank you. This record has been reported to administration verification officials.")
    return redirect('missing:missing_detail', pk=pk)


# missing/views.py

class AdvancedSearchPortal(ListView):
    model = MissingPerson
    context_object_name = 'cases'

    def get_template_names(self):
        if self.request.headers.get('HX-Request') == 'true':
            return ['missing/partials/case_cards_grid.html']
        return ['missing/search_portal.html']

    def get_queryset(self):
        # FIX: Changed .order_id to .order_by
        queryset = MissingPerson.objects.filter(status='Verified').order_by("-created_at")

        name_query = self.request.GET.get('name', '').strip()
        county_query = self.request.GET.get('county', '').strip()
        gender_query = self.request.GET.get('gender', '').strip()

        if name_query:
            queryset = queryset.filter(full_name__icontains=name_query)
        if county_query:
            queryset = queryset.filter(county__iexact=county_query)
        if gender_query:
            queryset = queryset.filter(gender__iexact=gender_query)

        return queryset

