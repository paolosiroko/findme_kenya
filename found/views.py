from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.db.models import Q
from .models import FoundPerson
from .forms import FoundPersonForm
from core.models import COUNTY_CHOICES, GENDER_CHOICES,CaseInformationMessage


def found_list(request):
    queryset = FoundPerson.objects.filter(status='Verified').order_by('-created_at')

    search_query = request.GET.get('search', '')
    county_query = request.GET.get('county', '')
    gender_query = request.GET.get('gender', '')

    if search_query:
        queryset = queryset.filter(Q(description__icontains=search_query) | Q(reference_number__icontains=search_query))
    if county_query:
        queryset = queryset.filter(county=county_query)
    if gender_query:
        queryset = queryset.filter(gender=gender_query)

    paginator = Paginator(queryset, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'counties': COUNTY_CHOICES,
        'genders': GENDER_CHOICES,
    }
    return render(request, 'found/list.html', context)


def found_detail(request, pk):
    report = get_object_or_404(FoundPerson, pk=pk)
    report.views_count += 1
    report.save(update_fields=['views_count'])

    # FETCH LEADS: Get all logged messages for this case reference
    leads = CaseInformationMessage.objects.filter(case_reference=report.reference_number).order_by('-created_at')

    related_cases = FoundPerson.objects.filter(county=report.county, status='Verified').exclude(id=report.id)[:3]

    return render(request, 'found/case_detail_v2.html', {
        'report': report,
        'related_cases': related_cases,
        'leads': leads  # Pass them to the context
    })
@login_required
def create_found(request):
    if request.method == 'POST':
        form = FoundPersonForm(request.POST, request.FILES)
        if form.is_valid():
            new_report = form.save(commit=False)
            new_report.reporter = request.user
            new_report.status = 'Pending'
            new_report.save()

            send_mail(
                'Found Case Processed',
                f'The found report you made has been created under code: {new_report.reference_number}.',
                'noreply@findmekenya.org',
                [new_report.contact_email],
                fail_silently=True,
            )
            messages.success(request, "Found report submission captured safely. Pending moderation.")
            return redirect('accounts:dashboard')
    else:
        form = FoundPersonForm()
    return render(request, 'found/form.html', {'form': form, 'title': 'Report Found/Unidentified Person'})


@login_required
def edit_found(request, pk):
    report = get_object_or_404(FoundPerson, pk=pk, reporter=request.user)
    if request.method == 'POST':
        form = FoundPersonForm(request.POST, request.FILES, instance=report)
        if form.is_valid():
            form.save()
            messages.success(request, "Report details adjusted successfully.")
            return redirect('accounts:dashboard')
    else:
        form = FoundPersonForm(instance=report)
    return render(request, 'found/form.html', {'form': form, 'title': 'Edit Found Report Details'})


@login_required
def resolve_found(request, pk):
    report = get_object_or_404(FoundPerson, pk=pk, reporter=request.user)
    report.status = 'Resolved'
    report.save()
    messages.success(request, "Found report marked successfully as Resolved.")
    return redirect('accounts:dashboard')


def abuse_found(request, pk):
    report = get_object_or_404(FoundPerson, pk=pk)
    report.abuse_reports += 1
    report.save()
    messages.warning(request, "Abuse flag recorded for admin review triage.")
    return redirect('found:found_detail', pk=pk)