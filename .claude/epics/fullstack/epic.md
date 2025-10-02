---
name: fullstack
status: backlog
created: 2025-10-02T21:42:33.406Z
progress: 0%
prd: .claude/prds/fullstack.md
github: [Will be updated when synced to GitHub]
priority: P0
---

# Epic: fullstack

## Overview
### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - Login with email/password
- `POST /auth/google` - Google OAuth callback
- `POST /auth/refresh` - Refresh access to

### Vision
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


## Architecture Decisions

### Technology Stack
- **Frontend**: Modern component-based UI
- **Backend**: RESTful API services
- **Data**: Persistent storage with appropriate database
- **Infrastructure**: Cloud-native deployment

### Design Patterns
- Separation of concerns
- API-first development
- Test-driven development
- Progressive enhancement

## Technical Approach

### Frontend Components
- Component for: [x] Resource management (rooms, equipment) with capacity
- Component for: [x] Quiet hours enforcement (no SMS at night)
- Component for: [ ] Class ratings and reviews

### Backend Services
- Service for: [ ] Refund processing through admin panel

### Data Models
- Storage for: [x] Database migrations (Alembic)

### Security Controls
- Security for: [x] OAuth2/JWT authentication
- Security for: [x] Google OAuth 2.0 login


### Infrastructure
- Development environment setup
- Testing infrastructure
- Deployment pipeline
- Monitoring and logging

## Implementation Strategy

### Phase 1: Foundation
- Set up project structure
- Configure development environment
- Establish CI/CD pipeline

### Phase 2: Core Implementation
- Build core functionality
- Implement data models
- Create API endpoints

### Phase 3: Integration
- Connect frontend and backend
- Implement authentication
- Add error handling

### Phase 4: Polish
- Performance optimization
- Security hardening
- Documentation

## Task Breakdown

### TASK-1: Project setup and configuration
- **Type**: setup
- **Effort**: 2h
- **Status**: Not Started

### TASK-2: Implement UI components
- **Type**: frontend
- **Effort**: 1d
- **Status**: Not Started

### TASK-3: Implement backend services
- **Type**: backend
- **Effort**: 2d
- **Status**: Not Started

### TASK-4: Set up data models and persistence
- **Type**: backend
- **Effort**: 1d
- **Status**: Not Started

### TASK-5: Integration and API connections
- **Type**: integration
- **Effort**: 1d
- **Status**: Not Started

### TASK-6: Write tests and documentation
- **Type**: testing
- **Effort**: 1d
- **Status**: Not Started

### TASK-7: Deployment and release preparation
- **Type**: deployment
- **Effort**: 4h
- **Status**: Not Started

## Dependencies

### External Dependencies
- Framework libraries
- Database system
- Authentication service

### Internal Dependencies
- Shared components
- Common utilities
- API contracts

## Success Criteria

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

## Estimated Effort

**Total**: 1w 1d

### Breakdown by Type:
- Setup: 2h
- Frontend: 1d
- Backend: 3d
- Integration: 1d
- Testing: 1d
- Deployment: 4h

## Notes

- This epic was automatically generated from the PRD
- Review and adjust estimates based on team capacity
- Consider breaking down large tasks further
- Update progress as tasks are completed

---

*Generated on 2025-10-02T21:42:33.406Z by PM System*