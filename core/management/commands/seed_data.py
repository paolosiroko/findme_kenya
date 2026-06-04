import random
import requests
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.files.base import ContentFile
from missing.models import MissingPerson
from found.models import FoundPerson
from core.models import CaseInformationMessage

User = get_user_model()

COUNTIES = [
    'Nairobi', 'Mombasa', 'Kiambu', 'Machakos', 'Nakuru',
    'Kisumu', 'Uasin Gishu', 'Kajiado', 'Kilifi', 'Nyeri'
]
MALE_NAMES = ['John Omondi', 'Kamau Mwangi', 'Juma Ali', 'David Kiprop', 'Peter Wafula', 'Brian Mutua']
FEMALE_NAMES = ['Grace Wanjiku', 'Asha Omar', 'Mary Atieno', 'Mercy Chepngetich', 'Faith Muthoni', 'Joy Nafula']
STATIONS = ['Central Police Station', 'Kasarani Police Station', 'Kilimani Police Post', 'Makadara Station', 'Changamwe Police Station']
COMMENTS_POOL = [
    "Spotted someone matching this exact description near the stage matatu terminus yesterday evening around 6:00 PM.",
    "Please check with the local sub-county hospital referral wing. Saw a similar person being assisted there by Good Samaritans.",
    "I believe I saw this individual boarding a shuttle heading towards town early Tuesday morning."
]

class Command(BaseCommand):
    help = 'Seeds the database dynamically and downloads real profile photo streams'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Clearing existing records...'))
        CaseInformationMessage.objects.all().delete()
        MissingPerson.objects.all().delete()
        FoundPerson.objects.all().delete()
        User.objects.filter(is_superuser=False).delete()

        self.stdout.write(self.style.SUCCESS('Database cleaned. Generating seed objects...'))

        # 1. Create System Users
        reporters = []
        for i in range(5):
            user = User.objects.create_user(
                username=f"reporter_{i+1}",
                email=f"reporter_{i+1}@findmekenya.test",
                password='Password123!',
                first_name=random.choice(['Paolo', 'Juma', 'Mwangi', 'Atieno']),
                last_name='TestUser'
            )
            try:
                user.phone_number = f"+25471234560{i}"
                user.county = random.choice(COUNTIES)
                user.is_verified = True
                user.save()
            except AttributeError:
                pass
            reporters.append(user)

        self.stdout.write('✓ Created 5 test reporter accounts')

        # Helper function to dynamically map data to whatever field names exist
        def build_dynamic_kwargs(model, mapping):
            valid_fields = {f.name for f in model._meta.fields}
            kwargs = {}
            for possible_names, value_func in mapping.items():
                matched_field = next((name for name in possible_names if name in valid_fields), None)
                if matched_field:
                    kwargs[matched_field] = value_func()
            return kwargs

        # Helper function to download real profile image variants securely over HTTP
        def fetch_live_avatar(gender_seed):
            # Using random curated high-quality IDs to avoid abstract images
            random_id = random.randint(10, 300)
            url = f"https://picsum.photos/id/{random_id}/400/400"
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    return ContentFile(response.content, name=f"seed_profile_{random_id}.jpg")
            except Exception:
                pass
            return None

        # 2. Seed Missing Person Folders
        for i in range(6):
            gender = random.choice(['M', 'F'])
            name = random.choice(MALE_NAMES) if gender == 'M' else random.choice(FEMALE_NAMES)
            reporter = random.choice(reporters)
            phone = getattr(reporter, 'phone_number', f"+25471234560{i}")
            ref = f"FMK-M-2026-{10000 + i}"
            status_choice = random.choice(['Verified', 'Verified', 'Pending', 'Resolved'])

            missing_mapping = {
                ('user', 'reporter', 'author', 'created_by'): lambda: reporter,
                ('full_name', 'name', 'title'): lambda: name,
                ('age',): lambda: random.randint(5, 75),
                ('gender', 'sex'): lambda: gender,
                ('last_seen_date', 'date_missing', 'missing_since', 'date'): lambda: timezone.now().date() - timezone.timedelta(days=random.randint(2, 20)),
                ('last_seen_location', 'location', 'last_seen'): lambda: f"Near the shopping center, {random.choice(COUNTIES)} County",
                ('county',): lambda: random.choice(COUNTIES),
                ('description', 'details', 'notes', 'bio'): lambda: "Wearing a dark blue jacket, black trousers, and white sneakers. Speaks fluent Swahili and English.",
                ('police_station', 'station', 'reported_at'): lambda: random.choice(STATIONS),
                ('ob_number', 'ob_no', 'case_number'): lambda: f"OB {random.randint(10, 99)}/{random.randint(1, 12)}/2026",
                ('contact_phone', 'phone', 'phone_number'): lambda: phone,
                ('contact_email', 'email', 'email_address'): lambda: reporter.email,
                ('status', 'state'): lambda: status_choice,
                ('reference_number', 'ref_number', 'reference', 'slug'): lambda: ref,
                # Live dynamic photo attachment assignment
                ('photo', 'image', 'picture'): lambda: fetch_live_avatar(gender)
            }

            kwargs = build_dynamic_kwargs(MissingPerson, missing_mapping)
            missing_case = MissingPerson.objects.create(**kwargs)

            actual_status = next((getattr(missing_case, f, None) for f in ['status', 'state']), None)
            actual_ref = next((getattr(missing_case, f, None) for f in ['reference_number', 'ref_number', 'reference']), ref)

            if actual_status in ['Verified', 'Active']:
                for _ in range(random.randint(1, 2)):
                    CaseInformationMessage.objects.create(
                        case_reference=actual_ref,
                        informant_name=random.choice(MALE_NAMES + FEMALE_NAMES),
                        informant_phone=f"+254722000{random.randint(100,999)}",
                        information_details=random.choice(COMMENTS_POOL)
                    )

        self.stdout.write('✓ Seeded Missing Person records with real downloaded photos')

        # 3. Seed Found Person Profiles
        for i in range(4):
            reporter = random.choice(reporters)
            phone = getattr(reporter, 'phone_number', f"+25473312345{i}")
            ref = f"FMK-F-2026-{20000 + i}"
            status_choice = random.choice(['Verified', 'Verified', 'Pending'])

            found_mapping = {
                ('user', 'reporter', 'author', 'created_by'): lambda: reporter,
                ('found_location', 'location', 'last_seen_location'): lambda: f"Stage terminus inside {random.choice(COUNTIES)} County",
                ('county',): lambda: random.choice(COUNTIES),
                ('estimated_age_group', 'age_group', 'age'): lambda: random.choice(['CHILD', 'YOUTH', 'ADULT']),
                ('date_found', 'found_date', 'date'): lambda: timezone.now().date() - timezone.timedelta(days=random.randint(1, 10)),
                ('gender', 'sex'): lambda: random.choice(['M', 'F', 'U']),
                ('current_location_details', 'current_location', 'status_details'): lambda: "Currently safe under temporary protective care custody locally.",
                ('description', 'details', 'notes'): lambda: "Responding calmly to local greetings but looking for family contact updates.",
                ('police_station', 'station'): lambda: random.choice(STATIONS),
                ('ob_number', 'ob_no', 'case_number'): lambda: f"OB {random.randint(10, 99)}/{random.randint(1, 12)}/2026",
                ('contact_phone', 'phone'): lambda: phone,
                ('contact_email', 'email'): lambda: reporter.email,
                ('status', 'state'): lambda: status_choice,
                ('reference_number', 'ref_number', 'reference'): lambda: ref,
                ('photo', 'image', 'picture'): lambda: fetch_live_avatar('U')
            }

            kwargs = build_dynamic_kwargs(FoundPerson, found_mapping)
            found_case = FoundPerson.objects.create(**kwargs)

            actual_status = next((getattr(found_case, f, None) for f in ['status', 'state']), None)
            actual_ref = next((getattr(found_case, f, None) for f in ['reference_number', 'ref_number', 'reference']), ref)

            if actual_status in ['Verified', 'Active']:
                CaseInformationMessage.objects.create(
                    case_reference=actual_ref,
                    informant_name=random.choice(MALE_NAMES),
                    informant_phone=f"+254733000{random.randint(100,999)}",
                    information_details="I think this individual matches a neighborhood report from a nearby local area cluster group."
                )

        self.stdout.write('✓ Seeded Found Person records with real downloaded photos')
        self.stdout.write(self.style.SUCCESS('Successfully completed FindMe Kenya platform seeding!'))