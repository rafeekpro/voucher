# PRD: Fullstack Fitness & Wellness Booking Platform

---
status: draft
priority: P0
created: 2025-10-01T00:00:00.000Z
author: rla
timeline: Q1 2025 (MVP)
---

## Executive Summary

Platforma do zarządzania rezerwacjami i sprzedaży karnetów dla firm fitness (siłownie, joga, crossfit). System umożliwia firmom sprzedaż karnetów i zarządzanie grafikiem zajęć, a klientom – zakup karnetów, rezerwacje i otrzymywanie powiadomień. Działa na desktop i mobile, lokalnie (Docker) oraz w chmurze (Kubernetes).

**Kluczowe rezultaty biznesowe (OKR/KPI):**
- Zmniejszenie no-show o ≥15% dzięki przypomnieniom e-mail/SMS
- ≥95% rezerwacji i zakupów wykonanych samoobsługowo
- Uptime ≥99.9% (prod) w godzinach 6:00–23:00
- Czas rezerwacji < 10s E2E (p50), < 2s API (p95)

## Problem Statement

### Background
Firmy fitness borykają się z:
- Manualnym zarządzaniem rezerwacjami i konfliktami w grafiku
- Wysokim no-show (nieobecności bez odwołania)
- Brakiem efektywnego systemu sprzedaży i zarządzania karnetami
- Ograniczoną dostępnością dla klientów (tylko w godzinach pracy)

Klienci potrzebują:
- Prostego systemu rezerwacji dostępnego 24/7
- Przejrzystego zarządzania karnetami i ich wykorzystaniem
- Automatycznych przypomnień o nadchodzących zajęciach
- Integracji z osobistym kalendarzem

### Current State
- Rezerwacje telefoniczne lub mailowe (czasochłonne)
- Brak centralnego systemu zarządzania dostępnością
- Manualne śledzenie wykorzystania karnetów
- Wysokie ryzyko konfliktów zasobów (sale, instruktorzy)
- Brak automatycznych przypomnień → wysoki no-show

### Desired State
- Samoobsługowa platforma rezerwacji 24/7
- Automatyczne zarządzanie dostępnością i konfliktami
- Cyfrowe karnety z real-time tracking wykorzystania
- Zintegrowane płatności online (Stripe)
- Automatyczne powiadomienia e-mail/SMS
- Synchronizacja z Google Calendar

## Target Users

### User Personas

#### 1. Administrator Systemu
- **Rola**: Zarządza całą platformą, moderacja, whitelist użytkowników
- **Potrzeby**:
  - Zarządzanie firmami i użytkownikami
  - Globalne ustawienia i integracje
  - Monitoring i audyt systemu
- **Pain points**: Potrzeba kontroli nad nowymi rejestracjami, zapewnienie bezpieczeństwa

#### 2. Administrator Firmy (Owner)
- **Przykład**: Właściciel siłowni, studia jogi
- **Potrzeby**:
  - Zarządzanie zasobami (sale, sprzęt)
  - Definiowanie oferty zajęć i karnetów
  - Zarządzanie pracownikami i instruktorami
  - Przegląd finansów i raportów
- **Pain points**: Czasochłonne zarządzanie grafikami, konflikty rezerwacji

#### 3. Pracownik Firmy (Instruktor/Staff)
- **Przykład**: Trener personalny, instruktor jogi
- **Potrzeby**:
  - Zarządzanie własnymi zajęciami
  - Przegląd list uczestników
  - Możliwość odwołania/zmiany zajęć
- **Pain points**: Brak widoczności listy uczestników, trudność w komunikacji

#### 4. Klient (End User)
- **Przykład**: Osoba ćwicząca regularnie lub okazjonalnie
- **Potrzeby**:
  - Łatwe przeglądanie i rezerwacja zajęć
  - Zarządzanie karnetami i ich stanem
  - Przypomnienia o zajęciach
  - Integracja z kalendarzem
- **Pain points**: Trudności w rezerwacji, brak przypomnieć, nieczytelny stan karnetu

## User Stories

### Autoryzacja i Rejestracja
- Jako **nowy użytkownik** rejestruję się przez e-mail/hasło lub Google OAuth
- Jako **Administrator systemu** zatwierdzam nowych użytkowników przed ich pierwszym logowaniem (whitelist/approval flow)
- Jako **użytkownik** mogę zresetować hasło poprzez link e-mail z tokenem czasowym

### Firmy i Zasoby
- Jako **Administrator firmy** definiuję zasoby (sale, sprzęt) z pojemnością i dostępnością
- Jako **Administrator firmy** dodaję instruktorów i przypisuję im umiejętności/tagi
- Jako **Administrator firmy** zarządzam pracownikami i ich uprawnieniami

### Zajęcia i Harmonogram
- Jako **Administrator/Pracownik** tworzę zajęcia cykliczne (np. pn/śr 18-20) z regułami recurrence
- Jako **Administrator** definiuję wyjątki w harmonogramie (święta, urlopy instruktorów)
- Jako **Klient** przeglądam kalendarz zajęć z filtrami (poziom, kategoria, tagi)
- Jako **Klient** widzę szczegóły zajęć (opis, zdjęcie, instruktor, dostępność miejsc)

### Karnety i Zakup
- Jako **Administrator firmy** definiuję typy karnetów z:
  - Liczbą wejść podstawowych i rezerwowych
  - Okresem ważności (dni lub data końcowa)
  - Ograniczeniami dostępności (dni tygodnia, godziny, tagi zajęć)
- Jako **Klient** kupuję karnet przez Stripe i otrzymuję potwierdzenie + aktywację
- Jako **Klient** widzę stan mojego karnetu:
  - Wykorzystane wejścia (podstawowe/rezerwowe)
  - Pozostałe wejścia
  - Data wygaśnięcia
  - Powiadomienie o zbliżającym się wygaśnięciu

### Rezerwacje
- Jako **Klient** rezerwuję zajęcia używając najpierw wejść podstawowych, potem rezerwowych
- Jako **Klient** mogę odwołać rezerwację zgodnie z polityką (≥12h przed zajęciami)
- Jako **Klient** jestem dodawany na listę oczekujących gdy zajęcia są pełne
- Jako **Klient** otrzymuję powiadomienie gdy miejsce się zwolni (z listy oczekujących)
- Jako **Administrator/Pracownik** widzę listę uczestników i mogę oznaczyć no-show

### Integracje i Powiadomienia
- Jako **Klient** po rezerwacji automatycznie otrzymuję:
  - Wydarzenie w Google Calendar
  - E-mail potwierdzający
  - SMS przypomnienie (opcjonalnie)
- Jako **Instruktor** otrzymuję synchronizację zajęć w moim kalendarzu
- Jako **Klient** otrzymuję przypomnienia (24h i 3h przed zajęciami)
- Jako **Klient** otrzymuję powiadomienie o zbliżającym się wygaśnięciu karnetu

## Key Features

### Must Have (P0) - MVP

#### Authentication & Authorization
- [x] OAuth2/JWT authentication
- [x] Google OAuth 2.0 login
- [x] User registration with admin approval flow (whitelist)
- [x] Password reset with email token
- [x] RBAC (4 role: System Admin, Company Admin, Staff, Client)

#### Company Management
- [x] Multi-tenant architecture (multiple companies)
- [x] Company profile (name, timezone, currency, branding)
- [x] Resource management (rooms, equipment) with capacity
- [x] Staff and instructor management

#### Class Management
- [x] Class types (group/individual, levels, categories, tags)
- [x] Schedule rules (recurrence: weekly patterns, exceptions)
- [x] Class sessions with instructor and resource assignment
- [x] Capacity management and conflict detection

#### Pass System (Karnety)
- [x] Pass types configuration:
  - Basic entries count
  - Reserve entries count
  - Validity period (days or end date)
  - Availability constraints (days of week, hours, tags)
- [x] Pass purchase through Stripe
- [x] Pass state tracking (used_basic, used_reserve, expiration)
- [x] Pass expiration notifications (T-7 days, T-1 day)

#### Booking System
- [x] Booking creation with pass validation
- [x] Basic entries consumed first, then reserve entries
- [x] Booking cancellation with policy enforcement (≥12h before)
- [x] No-show marking by staff
- [x] Waitlist (optional, feature flag enabled)

#### Payment Integration
- [x] Stripe integration:
  - Payment intents
  - Webhooks (payment_intent.succeeded, payment_failed, refunded)
  - Multi-currency support (per company)

#### Notifications
- [x] SendGrid email integration:
  - Purchase confirmation
  - Booking confirmation
  - Reminders (24h, 3h before)
  - Cancellation confirmation
  - Pass expiration warnings
- [x] Twilio SMS integration (critical notifications, opt-in)
- [x] Template system with variables
- [x] Quiet hours enforcement (no SMS at night)

#### Calendar Integration
- [x] Google Calendar sync:
  - OAuth per user account
  - Create/update/cancel events
  - Bidirectional sync (basic)
  - Meet links (optional)

#### Security & Compliance
- [x] HTTPS everywhere with HSTS
- [x] CORS configuration per environment
- [x] Rate limiting (per IP, per account)
- [x] Password hashing (Argon2id/Bcrypt)
- [x] Audit logs (who, what, when)
- [x] GDPR compliance basics:
  - Marketing consent management
  - Data export/deletion
  - Retention policy

#### Deployment
- [x] Docker development environment
- [x] Docker Compose orchestration
- [x] Database migrations (Alembic)
- [x] Kubernetes deployment (Helm charts)
- [x] Health checks and monitoring

### Should Have (P1) - Near MVP

- [ ] Automatic waitlist promotion when slot becomes available
- [ ] Refund processing through admin panel
- [ ] Advanced cancellation policies per class type
- [ ] Multi-language support (i18n: PL, EN)
- [ ] Mobile app (React Native)

### Nice to Have (P2) - Post-MVP

- [ ] PayPal payment integration
- [ ] Outlook Calendar integration
- [ ] Mailgun, Nexmo alternative providers
- [ ] Promo codes and discounts
- [ ] Dynamic pricing
- [ ] Class ratings and reviews
- [ ] Personalized recommendations
- [ ] QR code check-in / kiosk mode
- [ ] Financial reports and instructor payouts
- [ ] Advanced analytics dashboard

## Success Metrics

### Business KPIs
- **No-show Reduction**: ≥15% reduction through automated reminders
- **Self-Service Rate**: ≥95% of bookings/purchases without staff intervention
- **System Uptime**: ≥99.9% during business hours (6:00-23:00 company timezone)
- **Customer Satisfaction**: NPS ≥50

### Performance KPIs
- **Booking E2E Time**: < 10s (p50), < 20s (p95)
- **API Response Time**: < 2s (p95), < 5s (p99)
- **Payment Success Rate**: ≥98%
- **Email Delivery Rate**: ≥99%

### Adoption Metrics
- **Weekly Active Companies**: Track growth
- **Weekly Active Clients**: Per company average
- **Booking Conversion Rate**: Browse → Book ≥30%
- **Pass Purchase Conversion**: Browse → Purchase ≥15%

### Quality Metrics
- **Test Coverage**: ≥80% for domain services
- **Bug Escape Rate**: < 2 critical bugs per sprint
- **Security Vulnerabilities**: 0 high/critical in production

## Technical Requirements

### Architecture

#### Backend (FastAPI)
- **Framework**: FastAPI (Python 3.11+)
- **API Design**: RESTful + OpenAPI/Swagger
- **Architecture Pattern**: Layered (API → Services → Repositories → Models)
- **ORM**: SQLAlchemy 2.0
- **Migrations**: Alembic
- **Validation**: Pydantic v2
- **Testing**: pytest, pytest-asyncio

#### Frontend (React)
- **Framework**: React 18+ with TypeScript
- **UI Library**: Material-UI (MUI)
- **State Management**: React Query (TanStack Query)
- **Routing**: React Router v6
- **Forms**: React Hook Form + Zod
- **i18n**: react-i18next (PL, EN)
- **Build**: Vite

#### Database
- **Primary DB**: PostgreSQL 15+
- **Schema**: Multi-tenant with company_id isolation
- **Indexes**: Optimized for queries on schedules, bookings, passes
- **Backups**: Daily automated, 30-day retention

#### Infrastructure
- **Development**: Docker + Docker Compose
- **Production**: Kubernetes (GKE/EKS/AKS)
- **Container Registry**: Cloud provider registry
- **Secrets**: KMS / Cloud Secrets Manager
- **Object Storage**: S3/GCS/Azure Blob (images, attachments)
- **CDN**: CloudFront/CloudCDN (static assets)

#### Task Queue
- **Queue**: Celery + Redis/RabbitMQ
- **Tasks**: Email sending, SMS sending, calendar sync, reminders scheduling

#### Observability
- **Metrics**: Prometheus + Grafana
- **Logging**: Structured JSON logs
- **Tracing**: OpenTelemetry
- **Alerting**: Based on SLOs (latency, error rate, webhook failures)

### Non-Functional Requirements

#### Performance
- API p95 latency: < 2s
- API p99 latency: < 4s
- Database query time: < 500ms (p95)
- Horizontal scaling capability (stateless API)

#### Security
- HTTPS with TLS 1.3
- OAuth2 + JWT (short-lived access tokens, refresh tokens)
- JWKS key rotation
- Password complexity enforcement
- Account lockout after 5 failed attempts
- Data encryption at rest (database, backups)
- RBAC enforcement at API layer
- Audit logs for sensitive operations

#### Reliability
- 99.9% uptime SLA (business hours)
- Automated health checks
- Circuit breakers for external services
- Graceful degradation (e.g., continue without SMS if Twilio fails)
- Database connection pooling

#### Scalability
- Stateless API (can scale horizontally)
- Worker queue for async tasks
- Database read replicas (future)
- Caching layer (Redis) for frequent queries

#### Compliance
- GDPR compliance:
  - Consent management for marketing
  - Right to data export
  - Right to deletion (anonymization)
  - Data retention policies (24 months)
- PCI DSS: Use Stripe hosted payment (no card data stored)

### Dependencies

#### External Services
- **Stripe**: Payment processing
- **SendGrid**: Email delivery
- **Twilio**: SMS delivery
- **Google Calendar API**: Calendar synchronization
- **Google OAuth**: Authentication

#### Internal Components
- PostgreSQL database
- Redis (caching, queue)
- Object storage (images)

### Integration Requirements

#### Stripe
- Payment Intents API
- Webhooks: payment_intent.succeeded, payment_intent.payment_failed, charge.refunded
- Multi-currency support
- Idempotency keys for retries

#### SendGrid
- Transactional email API
- Template management
- Webhook for delivery status (optional)
- Suppression list management

#### Twilio
- SMS API
- Opt-in/opt-out management
- Cost capping per company
- Delivery status webhooks

#### Google Calendar
- OAuth 2.0 per user
- Calendar API: create/update/delete events
- Refresh token management
- Rate limiting handling

## Pass Logic & Algorithm

### Pass Model
```
Pass:
  - total_basic: int (liczba wejść podstawowych)
  - total_reserve: int (liczba wejść rezerwowych)
  - used_basic: int
  - used_reserve: int
  - valid_from: datetime
  - valid_to: datetime | null
  - valid_days: int | null (alternatywnie: liczba dni od aktywacji)
  - constraints: JSON
    - days_of_week: [1,3,5] (pn, śr, pt)
    - hours: ["18:00", "20:00"]
    - tags: ["yoga", "pilates"]
```

### Booking Algorithm

```python
def create_booking(user, session, pass_obj):
    # 1. Validate pass
    if not pass_obj.is_valid():
        raise PassExpiredError()

    # 2. Check constraints
    if not pass_obj.allows_session(session):
        raise ConstraintViolationError()

    # 3. Check capacity
    if session.is_full():
        if waitlist_enabled:
            add_to_waitlist(user, session)
        else:
            raise SessionFullError()

    # 4. Consume entry
    if pass_obj.used_basic < pass_obj.total_basic:
        pass_obj.used_basic += 1
        entry_type = "basic"
    elif pass_obj.used_reserve < pass_obj.total_reserve:
        pass_obj.used_reserve += 1
        entry_type = "reserve"
    else:
        raise NoEntriesLeftError()

    # 5. Create booking
    booking = Booking(
        user=user,
        session=session,
        pass=pass_obj,
        entry_type=entry_type,
        status="confirmed"
    )

    # 6. Trigger notifications & calendar sync
    send_booking_confirmation(booking)
    sync_to_calendar(booking)

    return booking
```

### Cancellation Algorithm

```python
def cancel_booking(booking, cancellation_policy):
    time_until_session = booking.session.start_at - now()

    # 1. Check cancellation policy
    if time_until_session < cancellation_policy.min_hours:
        # Late cancellation - no refund
        booking.status = "cancelled_late"
        # Entry is NOT refunded
    else:
        # Valid cancellation - refund entry
        booking.status = "cancelled"

        if booking.entry_type == "basic":
            booking.pass.used_basic -= 1
        else:  # reserve
            booking.pass.used_reserve -= 1

    # 2. Free up capacity
    if waitlist_enabled:
        promote_from_waitlist(booking.session)

    # 3. Notify user & update calendar
    send_cancellation_confirmation(booking)
    remove_from_calendar(booking)
```

### Expiration Logic

```python
def check_pass_expiration(pass_obj):
    if pass_obj.valid_to:
        if now() > pass_obj.valid_to:
            pass_obj.status = "expired"
    elif pass_obj.valid_days:
        expiry = pass_obj.activated_at + timedelta(days=pass_obj.valid_days)
        if now() > expiry:
            pass_obj.status = "expired"

    # Send warnings
    if pass_obj.days_until_expiry() == 7:
        send_expiration_warning(pass_obj, days=7)
    elif pass_obj.days_until_expiry() == 1:
        send_expiration_warning(pass_obj, days=1)
```

## Data Model

### Core Entities

#### User
```
id: UUID
email: string (unique)
password_hash: string
status: enum (pending, active, suspended)
role: enum (system_admin, company_admin, staff, client)
created_at: timestamp
last_login: timestamp
```

#### Company
```
id: UUID
name: string
slug: string (unique)
timezone: string
currency: string (default: USD)
branding: JSON (logo, colors)
settings: JSON
created_at: timestamp
```

#### Staff
```
id: UUID
user_id: FK(User)
company_id: FK(Company)
role: enum (admin, staff)
bio: text
photo_url: string
skills: array<string>
status: enum (active, inactive)
```

#### Resource
```
id: UUID
company_id: FK(Company)
name: string
type: enum (room, equipment)
capacity: int
status: enum (active, maintenance, inactive)
```

#### ClassType
```
id: UUID
company_id: FK(Company)
name: string
description: text
level: enum (beginner, intermediate, advanced)
category: string
tags: array<string>
default_duration_minutes: int
photo_url: string
```

#### ClassSession
```
id: UUID
class_type_id: FK(ClassType)
start_at: timestamp
end_at: timestamp
resource_id: FK(Resource)
instructor_id: FK(Staff)
capacity: int
current_bookings: int
status: enum (scheduled, ongoing, completed, cancelled)
description: text (override)
```

#### ScheduleRule
```
id: UUID
class_type_id: FK(ClassType)
rrule: string (iCalendar RRULE)
exceptions: array<date>
resource_id: FK(Resource)
instructor_id: FK(Staff)
capacity: int
```

#### PassType
```
id: UUID
company_id: FK(Company)
name: string
description: text
price: decimal
currency: string
total_basic: int
total_reserve: int
valid_days: int | null
valid_from_date: date | null
valid_to_date: date | null
constraints: JSON {
  days_of_week: [int],
  hours: [string],
  tags: [string]
}
status: enum (active, inactive)
```

#### Pass
```
id: UUID
user_id: FK(User)
company_id: FK(Company)
pass_type_id: FK(PassType)
activated_at: timestamp
valid_to: timestamp
used_basic: int
used_reserve: int
status: enum (pending, active, expired, refunded)
payment_id: FK(Payment)
```

#### Booking
```
id: UUID
user_id: FK(User)
session_id: FK(ClassSession)
pass_id: FK(Pass)
entry_type: enum (basic, reserve)
status: enum (confirmed, waitlisted, cancelled, cancelled_late, no_show)
created_at: timestamp
cancelled_at: timestamp | null
```

#### Payment
```
id: UUID
user_id: FK(User)
company_id: FK(Company)
amount: decimal
currency: string
provider: enum (stripe, paypal)
provider_ref: string (payment_intent_id)
status: enum (pending, succeeded, failed, refunded)
metadata: JSON
created_at: timestamp
```

#### Notification
```
id: UUID
user_id: FK(User)
channel: enum (email, sms, in_app)
template_id: string
status: enum (scheduled, sent, failed)
scheduled_at: timestamp
sent_at: timestamp | null
variables: JSON
```

#### IntegrationToken
```
id: UUID
user_id: FK(User) | null
company_id: FK(Company) | null
provider: enum (google, outlook)
scopes: array<string>
access_token_hash: string
refresh_token_hash: string
expires_at: timestamp
```

#### AuditLog
```
id: UUID
user_id: FK(User) | null
company_id: FK(Company)
action: string
entity_type: string
entity_id: UUID
changes: JSON
ip_address: string
created_at: timestamp
```

## API Contracts (Summary)

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - Login with email/password
- `POST /auth/google` - Google OAuth callback
- `POST /auth/refresh` - Refresh access token
- `POST /auth/forgot` - Request password reset
- `POST /auth/reset` - Reset password with token

### Admin - User Management
- `GET /admin/users?status=pending` - List pending users
- `POST /admin/users/{id}/approve` - Approve user
- `POST /admin/users/{id}/suspend` - Suspend user

### Companies
- `POST /companies` - Create company (System Admin)
- `GET /companies/{id}` - Get company details
- `PATCH /companies/{id}` - Update company
- `GET /companies/{id}/stats` - Company statistics

### Resources
- `POST /companies/{id}/resources` - Create resource
- `GET /companies/{id}/resources` - List resources
- `PATCH /resources/{id}` - Update resource
- `DELETE /resources/{id}` - Delete resource

### Staff
- `POST /companies/{id}/staff` - Add staff member
- `GET /companies/{id}/staff` - List staff
- `PATCH /staff/{id}` - Update staff
- `DELETE /staff/{id}` - Remove staff

### Class Types
- `POST /classes/types` - Create class type
- `GET /classes/types` - List class types
- `GET /classes/types/{id}` - Get class type details
- `PATCH /classes/types/{id}` - Update class type

### Schedule Rules
- `POST /classes/rules` - Create schedule rule
- `GET /classes/rules` - List rules
- `PATCH /classes/rules/{id}` - Update rule
- `DELETE /classes/rules/{id}` - Delete rule

### Sessions
- `POST /classes/sessions` - Create session (one-time)
- `GET /classes/sessions?from=&to=&company_id=&filters=` - List sessions
- `GET /classes/sessions/{id}` - Get session details
- `PATCH /classes/sessions/{id}` - Update session
- `DELETE /classes/sessions/{id}` - Cancel session

### Pass Types
- `POST /passes/types` - Create pass type
- `GET /passes/types?company_id=` - List pass types
- `GET /passes/types/{id}` - Get pass type details
- `PATCH /passes/types/{id}` - Update pass type

### Passes
- `GET /passes` - List my passes
- `GET /passes/{id}` - Get pass details (state, entries)
- `POST /passes/purchase` - Purchase pass (creates Payment → Pass)
- `GET /companies/{id}/passes` - List company passes (Admin)

### Bookings
- `POST /bookings` - Create booking
- `GET /bookings/my` - List my bookings
- `GET /bookings/{id}` - Get booking details
- `DELETE /bookings/{id}` - Cancel booking
- `POST /bookings/{id}/no-show` - Mark as no-show (Staff)

### Payments
- `POST /payments/stripe/intent` - Create payment intent
- `POST /webhooks/stripe` - Stripe webhook handler
- `GET /payments/{id}` - Get payment status

### Notifications
- `POST /notifications/test` - Test notification template
- `GET /notifications/my` - List my notifications
- `POST /webhooks/sendgrid` - SendGrid webhook
- `POST /webhooks/twilio` - Twilio webhook

### Calendar Integration
- `POST /integrations/google/connect` - Start OAuth flow
- `POST /integrations/google/callback` - OAuth callback
- `POST /integrations/google/disconnect` - Disconnect
- `POST /webhooks/google/calendar` - Google Calendar webhook

## UX/UI Guidelines

### Design System
- **Library**: Material-UI (MUI) v5
- **Theme**: Customizable per company (primary color, logo)
- **Typography**: Roboto (default), customizable
- **Mobile-first**: Responsive breakpoints (xs, sm, md, lg, xl)

### Key Views

#### Public Views
1. **Landing Page** - Company selection, feature highlights
2. **Class Catalog** - Grid/list view, filters, search
3. **Class Details** - Photo, description, instructor, schedule, book button
4. **Calendar View** - Week/month view with sessions
5. **Pass Shop** - Pass types with pricing, purchase flow
6. **Checkout** - Stripe payment form

#### Client Dashboard
1. **My Bookings** - Upcoming, past, cancelled
2. **My Passes** - Active passes with state visualization
3. **Profile** - Personal info, password change
4. **Integrations** - Connect Google Calendar
5. **Notifications Settings** - Email/SMS preferences

#### Staff Dashboard
1. **Session Management** - Create, edit, view participants
2. **Participant Lists** - Check-in, mark no-show
3. **Schedule Overview** - Week/month calendar

#### Company Admin Dashboard
1. **Dashboard** - Key metrics, recent bookings
2. **Resources** - Manage rooms, equipment
3. **Staff** - Manage instructors, assignments
4. **Class Types** - Create and manage class offerings
5. **Schedule Rules** - Define recurring patterns
6. **Sessions** - View and manage all sessions
7. **Pass Types** - Configure pass offerings
8. **Clients** - View client list, pass usage
9. **Payments** - Transaction history, refunds
10. **Settings** - Company profile, integrations, branding

#### System Admin Dashboard
1. **Companies** - Manage all companies
2. **Users** - Approve/suspend users
3. **System Settings** - Global configuration
4. **Audit Logs** - System-wide activity

### Mobile Considerations
- Bottom navigation for primary actions
- Large touch targets (min 44x44px)
- Simplified forms with smart defaults
- Quick booking flow (< 3 taps from catalog to confirm)
- Offline state indicators

### Accessibility
- WCAG 2.1 AA compliance
- Keyboard navigation support
- Screen reader compatibility
- Sufficient color contrast (4.5:1 for text)
- Alt text for images

## Implementation Plan

### Phase 1: Foundation (Weeks 1-3)
- [ ] Project setup (Docker, Docker Compose)
- [ ] Database schema design and Alembic setup
- [ ] Authentication system (OAuth2/JWT, Google OAuth)
- [ ] User management with approval flow
- [ ] RBAC implementation
- [ ] Basic API structure (FastAPI + OpenAPI)
- [ ] Frontend setup (React + MUI + routing)

### Phase 2: Core Domain (Weeks 4-6)
- [ ] Company and resource management
- [ ] Staff and instructor management
- [ ] Class types and categories
- [ ] Schedule rules (RRULE support)
- [ ] Session generation from rules
- [ ] Conflict detection (resource, instructor)

### Phase 3: Pass System (Weeks 7-8)
- [ ] Pass type configuration
- [ ] Pass purchase flow
- [ ] Stripe integration (payment intents, webhooks)
- [ ] Pass state tracking
- [ ] Constraint validation logic

### Phase 4: Booking System (Weeks 9-10)
- [ ] Booking creation with pass consumption
- [ ] Basic → Reserve entry logic
- [ ] Cancellation with policy enforcement
- [ ] Waitlist implementation (feature flag)
- [ ] No-show marking

### Phase 5: Integrations (Weeks 11-12)
- [ ] SendGrid email templates
- [ ] Twilio SMS setup
- [ ] Google Calendar OAuth flow
- [ ] Calendar event creation/sync
- [ ] Notification scheduling system

### Phase 6: Polish & Deploy (Weeks 13-14)
- [ ] UI refinement and testing
- [ ] Performance optimization
- [ ] Security audit
- [ ] Documentation (API, deployment)
- [ ] Kubernetes deployment (Helm charts)
- [ ] Monitoring and alerting setup
- [ ] Load testing

### Phase 7: MVP Launch (Week 15)
- [ ] Beta testing with 2-3 companies
- [ ] Bug fixes and refinements
- [ ] Production deployment
- [ ] Go-live support

## Acceptance Criteria

### Pass System
- ✅ User with `total_basic=10, total_reserve=2` can book 12 sessions total
- ✅ 13th booking attempt is rejected with clear error
- ✅ Basic entries are consumed first, then reserve entries
- ✅ Pass expiration after `valid_to` or `valid_days` prevents new bookings
- ✅ Constraint violations (wrong day, wrong hours, wrong tags) are rejected

### Booking System
- ✅ Booking ≥12h before start allows full cancellation with entry refund
- ✅ Booking <12h before start marks as "cancelled_late" with no refund
- ✅ Cancelled booking frees capacity and triggers waitlist promotion
- ✅ Session at full capacity adds to waitlist (if enabled)
- ✅ No-show marking by staff does not refund entry

### Payments
- ✅ Successful Stripe payment activates pass immediately
- ✅ Failed payment shows clear error and allows retry
- ✅ Webhook `payment_intent.succeeded` creates and activates pass
- ✅ Refund webhook marks pass as "refunded" and notifies user

### Notifications
- ✅ Booking confirmation email sent within 1 minute
- ✅ Reminder at T-24h and T-3h sent correctly
- ✅ Pass expiration warning at T-7 days and T-1 day
- ✅ SMS opt-in respected (no SMS if not opted in)
- ✅ Quiet hours enforced (no SMS between 22:00-08:00 local time)

### Calendar Integration
- ✅ Google Calendar event created upon booking confirmation
- ✅ Event includes class details, instructor, location (resource)
- ✅ Event cancelled in calendar when booking is cancelled
- ✅ Instructor receives event in their calendar
- ✅ OAuth refresh token used for long-term access

### Security
- ✅ Password must meet complexity requirements (min 8 chars, uppercase, number, special)
- ✅ Account locked after 5 failed login attempts
- ✅ JWT access token expires after 15 minutes
- ✅ Refresh token rotation on each use
- ✅ CORS restricts access to allowed origins
- ✅ Rate limiting: 100 req/min per IP, 1000 req/hour per user
- ✅ Audit log records all pass purchases, booking changes, cancellations

### Performance
- ✅ API response time p95 < 2s for booking creation
- ✅ Session list query with filters < 500ms (p95)
- ✅ Pass purchase flow E2E < 10s (p50)
- ✅ Webhook processing < 5s from receipt to pass activation

## Risks and Mitigation

### Technical Risks

#### Risk 1: Calendar API Rate Limits
**Impact**: High (core feature failure)
**Probability**: Medium
**Mitigation**:
- Implement exponential backoff with jitter
- Queue calendar sync operations
- Batch operations where possible
- Monitor quota usage with alerts
- Fallback: ICS file email if API unavailable

#### Risk 2: Webhook Delivery Failures
**Impact**: High (payment not processed, pass not activated)
**Probability**: Medium
**Mitigation**:
- Implement webhook signature verification
- Idempotent webhook handlers
- Dead letter queue for failed webhooks
- Manual reconciliation tools for admins
- Regular sync jobs to catch missed webhooks

#### Risk 3: Complex Pass Logic Bugs
**Impact**: High (incorrect entry consumption, customer complaints)
**Probability**: Medium
**Mitigation**:
- Comprehensive unit tests for pass logic (>95% coverage)
- E2E tests for all booking scenarios
- Detailed audit logs for debugging
- Admin tools to manually adjust pass state
- Clear error messages for constraint violations

#### Risk 4: Database Performance
**Impact**: Medium (slow queries, poor UX)
**Probability**: Low
**Mitigation**:
- Proper indexing strategy (company_id, user_id, dates)
- Query optimization with EXPLAIN ANALYZE
- Database connection pooling
- Read replicas for reporting (future)
- Regular performance monitoring

#### Risk 5: Notification Delivery
**Impact**: Medium (missed reminders, low engagement)
**Probability**: Low
**Mitigation**:
- Multiple notification channels (email + SMS)
- Retry logic for failed sends
- Monitor delivery rates
- Suppression list management
- In-app notifications as backup

### Business Risks

#### Risk 1: Low Adoption by Companies
**Impact**: High
**Probability**: Medium
**Mitigation**:
- Beta program with 3-5 early adopter companies
- Gather feedback and iterate
- Clear onboarding documentation and tutorials
- Dedicated support during first month
- Showcase ROI metrics (no-show reduction, time savings)

#### Risk 2: Complex Feature Requests
**Impact**: Medium (scope creep, delays)
**Probability**: High
**Mitigation**:
- Clear MVP scope definition
- Feature request process with prioritization
- Modular architecture for future extensions
- Quarterly roadmap reviews
- "Post-MVP" backlog for future enhancements

#### Risk 3: GDPR/Privacy Compliance
**Impact**: High (legal liability)
**Probability**: Low
**Mitigation**:
- Privacy policy and terms of service
- Consent checkboxes for marketing
- Data export and deletion tools
- Regular compliance audits
- Legal review before launch

#### Risk 4: Payment Processing Issues
**Impact**: High (revenue loss, customer frustration)
**Probability**: Low
**Mitigation**:
- Use Stripe (PCI-compliant, robust)
- Test mode for thorough testing
- Webhook validation and reconciliation
- Clear error handling and user messaging
- Support process for payment disputes

## Open Questions

### Product
- [ ] **Cancellation Refund Policy**: Should late cancellations (< 12h) forfeit the entry completely, or should there be partial credit?
- [ ] **No-Show Penalty**: Should repeated no-shows incur penalties (e.g., temporary booking restrictions)?
- [ ] **Waitlist Priority**: Should waitlist be FIFO, or should pass holders with more remaining entries get priority?
- [ ] **Multi-Currency**: Do we need dynamic currency conversion, or just per-company fixed currency?
- [ ] **Family Accounts**: Should multiple users be able to share a single pass?

### Technical
- [ ] **Calendar Sync Frequency**: Real-time (webhooks) or periodic (every 15 minutes)?
- [ ] **Data Retention**: How long should we keep cancelled bookings, expired passes, audit logs?
- [ ] **Multi-Region Deployment**: Do we need to support data residency requirements (EU, US)?
- [ ] **Offline Mode**: Should mobile app support offline booking (sync when online)?

### Business
- [ ] **Pricing Model**: Subscription per company? Per-booking transaction fee? Flat rate?
- [ ] **White-Label**: Will companies want custom domains and full branding?
- [ ] **Revenue Sharing**: For payment processing, do we take a percentage or fixed fee?
- [ ] **Support Model**: Self-service only, or do we provide customer support for end clients?

## Modular PRD Structure

Per recommendation in Appendix A, this comprehensive PRD should be broken down into focused module PRDs (2-4 pages each):

### Proposed Module PRDs
1. **Auth & User Management** (registration, Google OAuth, approval, RBAC)
2. **Company & Resource Management**
3. **Class Types & Scheduling**
4. **Pass System & Policies**
5. **Booking System & Waitlist**
6. **Payment Integration (Stripe)**
7. **Notification System (Email/SMS)**
8. **Calendar Integration (Google)**
9. **Security & Compliance**
10. **Infrastructure & Deployment**

Each module PRD should include:
- Scope (MUST/SHOULD/COULD)
- User stories
- API contracts (detailed)
- Data model (detailed)
- Acceptance criteria
- Monitoring & alerts
- Risks & decisions

## Appendix

### References
- Stripe API Documentation: https://stripe.com/docs/api
- SendGrid API: https://docs.sendgrid.com/
- Twilio SMS API: https://www.twilio.com/docs/sms
- Google Calendar API: https://developers.google.com/calendar
- FastAPI Documentation: https://fastapi.tiangolo.com/
- React Documentation: https://react.dev/
- Material-UI: https://mui.com/

### Glossary
- **Pass (Karnet)**: Prepaid package of class entries with expiration
- **Basic Entries**: Primary entries consumed first
- **Reserve Entries**: Backup entries consumed after basic entries are exhausted
- **Session**: A scheduled instance of a class type
- **No-Show**: User doesn't attend booked session without cancellation
- **Waitlist**: Queue for users when session is at full capacity
- **Resource**: Physical asset (room, equipment) required for a session
- **RRULE**: iCalendar recurrence rule format (RFC 5545)
- **RBAC**: Role-Based Access Control

### Changelog
- 2025-10-01: Initial comprehensive PRD created
- Based on detailed Polish specification
- MVP scope defined with 3-phase roadmap

---

*This PRD is a living document. Updates should be tracked in this changelog section.*
