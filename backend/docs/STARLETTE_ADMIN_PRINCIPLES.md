# Starlette Admin Implementation Guide (Provider‑Agnostic)

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Technology Stack Comparison](#2-technology-stack-comparison)
3. [UI Evolution Strategy](#3-ui-evolution-strategy)
4. [Step-by-Step Implementation Plan](#4-step-by-step-implementation-plan)
5. [Current Setup Status](#5-current-setup-status)
6. [Authentication Architecture](#6-authentication-architecture)
7. [Technical Implementation Details](#7-technical-implementation-details)
8. [UI Conversion Strategy](#8-ui-conversion-strategy)
9. [Testing & Deployment](#9-testing--deployment)
10. [Success Metrics](#10-success-metrics)
11. [Next Steps](#11-next-steps)

---

## 1. Project Overview

This document outlines a provider‑agnostic **Starlette Admin v0.15.1** integration with **SQLAlchemy/SQLModel** and **PostgreSQL**. The approach emphasizes a working best‑practice solution first, then iterating towards a Tailwind/React UI conversion. Avoid coupling to specific cloud providers to keep deployment options open.

We've decided to use Starlette-Admin as our primary admin interface, with heavy integration of custom views and pages that embed React components for enhanced functionality. This hybrid approach allows us to leverage Starlette-Admin's built-in CRUD features while incorporating dynamic React elements, all deployed on the same FastAPI server. React components will be bundled as static files (JS/CSS) and served directly by FastAPI, eliminating the need for a separate frontend server. This keeps deployment simple: a single Docker container for the entire backend + admin.

For admin UI templates in React, we will create reusable React components styled with Tailwind CSS and integrate them directly into Starlette-Admin via custom views and field renderers. As a starting point, consider adapting layouts and components from [TailAdmin](https://tailadmin.com/pricing) (pre-built Tailwind UI), and reference open-source React admin dashboards such as [React Dashboards](https://github.com/admin-dashboards/react-dashboards?utm_source=chatgpt.com) for inspiration.

Instead of adopting a full React-Admin stack (e.g., [React-Admin](https://marmelab.com/react-admin/?utm_source=chatgpt.com)), we will incrementally build our own admin templates in React, embedding them as static assets served by FastAPI. This approach keeps the backend and admin UI unified in a single server, while allowing us to progressively enhance the admin interface with custom React/Tailwind templates as needed.

### Why Starlette Admin vs SQLAdmin

**SQLAdmin** is a deliberately lean admin backend for FastAPI/Starlette that closely follows Flask-Admin, uses WTForms and a server-side rendered Tabler UI.

**Starlette-Admin**, on the other hand, offers a complete, JavaScript-heavy admin framework with DataTables-supported list views, batch and row actions, multi-ORM support (SQLAlchemy / SQLModel / MongoEngine / ODMantic), and official Auth-Pluggable functionality.

If you primarily need quick CRUD interfaces and only occasionally want to integrate a custom Jinja template or small React widget, SQLAdmin is the easier entry point. However, if you plan a Tailwind-redesigned UI with React components and possibly NoSQL backends, Starlette-Admin provides the more flexible foundation through its component-oriented field and action API.

---

## 2. Technology Stack Comparison

### Feature Comparison

| Category | SQLAdmin | Starlette-Admin | Explanation |
|----------|----------|-----------------|-------------|
| Release / Stars (07 / 2025) | 0.21 · ≈ 2.3k ⭐ | 0.11 · ≈ 0.8k ⭐ | Similar maturity level, SQLAdmin slightly more popular |
| Supported Backends | SQLAlchemy (sync/async) & SQLModel | SQLAlchemy, SQLModel, MongoEngine, ODMantic | Broader DB coverage in Starlette-Admin |
| UI Stack | Server-side Jinja2 + Tabler CSS | Jinja2 + Tabler CSS + DataTables JS | DataTables provides search, sorting & paging in frontend |
| List Features | Search, sorting, filter, pagination; CSV/JSON export | Search, sorting, filter, pagination, batch & row actions, export (CSV/Excel/PDF) | Actions out-of-the-box only in Starlette-Admin |
| Form Engine | WTForms; field tweaks via form_widget_args | Custom field classes, validation via Pydantic; Custom-Field-API | React widgets can be registered as fields |
| Authentication | Delegated to FastAPI middleware — no UI provided | Plug-in-Auth (login interface, ACL) | Advantage for Starlette-Admin |
| Export Formats | CSV + optional JSON | CSV, Excel, PDF (via Actions) | |
| Template Overrides | Complete templates/sqladmin/… directory | Per-view override via template_path; Jinja2 blocks | Fine-grained in Starlette-Admin |
| JS/React Integration | Scripts via Jinja block tail or complete template substitution | Official JS hooks (custom_render_js) & field renderer | Cleaner integration path in Starlette-Admin |

### Strengths & Weaknesses

#### SQLAdmin
**Strengths:**
- + Lean codebase, fast integration with FastAPI
- + CSV/JSON export at the click of a button

**Weaknesses:**
- - Few frontend hooks; complex React widgets only via template fork
- - Dependent on Tabler classes – for a complete Tailwind skin, many CSS classes need to be replaced

#### Starlette-Admin
**Strengths:**
- + Component-oriented (Fields, Actions, Views) – ideal for React/Tailwind
- + Multi-language & Auth provider out of the box
- + DataTables provides instant search, multi-column sort & row reorder

**Weaknesses:**
- - Larger package & more JS dependencies
- - Smaller ecosystem (GitHub stars) than SQLAdmin

---

## 3. UI Evolution Strategy

Based on our analysis, our approach is:

1. **Phase 1**: Working Starlette Admin with default Tabler UI (security-first) ✅ **COMPLETED**
2. **Phase 2**: Tailwind CSS integration (styling consistency) 📋 **PLANNED**
3. **Phase 3**: React component integration via custom views (enhanced UX with static React bundles) 📋 **PLANNED**

This ensures we have a functional admin interface from day one, then enhance it incrementally with a hybrid Starlette-Admin + React setup.

---

## 4. Step-by-Step Implementation Plan

### Phase 1: Foundation Setup ✅ **COMPLETED**

#### Step 1: Dependencies Installation ✅
**Goal**: Add all required packages for SQLModel, PostgreSQL, and Starlette Admin

**Dependencies Added**:
```toml
# Database & ORM
sqlmodel = "^0.0.24"           # SQLModel for ORM
psycopg2-binary = "^2.9.10"     # PostgreSQL adapter
alembic = "^1.16.4"            # Database migrations
asyncpg = ">=0.30.0"          # Async PostgreSQL support

# Admin Interface
starlette-admin = "^0.15.1"    # Admin interface
jinja2 = "^3.1.0"             # Template engine
itsdangerous = "^2.2.0"       # Session security
```

#### Step 2: Database Configuration ✅
**Goal**: Set up PostgreSQL connection with local/Neon/Supabase support

**Files Created**:
- `backend/core/database.py` - Database connection and session management
- `backend/core/config.py` - Updated with database settings

**Database Support**:
```python
# Local Development
DATABASE_URL = "postgresql://jensbosseparra@localhost:5432/fastmcp_dev"
# Neon: postgresql://user:password@ep-xxx.neon.tech:5432/database
# Supabase: postgresql://postgres:password@host.supabase.co:5432/database
```

#### Step 3: SQLModel Models Setup ✅
**Goal**: Create initial database models for demonstration

**Models Created**:
- `backend/models/base.py` - Base model classes with timestamps
- `backend/models/user.py` - User model for admin and future Supabase integration
- `backend/models/paper.py` - Paper model for arXiv integration

**Model Features**:
- Proper relationships between models
- Pydantic V2 validation integration
- Timestamp fields (created_at, updated_at)
- JSON field support for flexible data

#### Step 4: Starlette Admin Integration ✅
**Goal**: Create basic admin interface with authentication

**Files Created**:
- `backend/admin/admin_app.py` - Main admin application
- `backend/admin/auth.py` - Authentication system
- `backend/admin/views.py` - Admin view definitions

**Admin Features Implemented**:
- SQLModel model registration
- Basic authentication (admin/admin123)
- CRUD operations for all models
- Search and filtering via DataTables
- Session-based authentication

#### Step 5: FastAPI Integration ✅
**Goal**: Mount admin interface to main FastAPI application

**Integration Results**:
- Admin interface mounted at `/admin`
- Shared database session with main app
- Authentication separation from MCP auth
- CORS configuration for admin
- Successfully accessible at http://localhost:8000/admin/

---

## 5. Current Setup Status

### ✅ **COMPLETED: Admin Interface Fully Functional**

#### **Local PostgreSQL Successfully Configured**
- ✅ **Database Created**: `fastmcp_dev` using Postgres.app
- ✅ **Connection Working**: `postgresql://jensbosseparra@localhost:5432/fastmcp_dev`
- ✅ **SQLModel Models**: User and Paper models fully functional
- ✅ **Table Creation**: Automatic table creation from SQLModel models
- ✅ **CRUD Operations**: Successfully tested Create, Read, Delete operations
- ✅ **Admin Interface**: Accessible at http://localhost:8000/admin/
- ✅ **Authentication**: Working with admin/admin123 credentials
- ✅ **User Management**: Full CRUD operations through web interface

#### **SQLModel vs SQLAlchemy Clarification**

**Important**: SQLModel is NOT a replacement for SQLAlchemy - it's built ON TOP of SQLAlchemy.

#### **The Relationship:**
- **SQLModel**: Modern, type-safe API layer with Pydantic integration
- **SQLAlchemy**: Underlying database engine, ORM, and toolkit

#### **Best Practice Approach:**
```python
# Use SQLModel first (preferred)
from sqlmodel import SQLModel, Field, Session, select

# Use SQLAlchemy when needed for advanced features
from sqlalchemy import Column, JSON, DateTime, func
```

#### **When to Use Each:**
- **SQLModel First**: Model definitions, basic queries, CRUD operations
- **SQLAlchemy When Needed**: Advanced column types (JSON, DateTime), server defaults, raw SQL

This hybrid approach gives us modern type safety with powerful database features.

#### **Major Issues Resolved**

1. **SQLModel Syntax**: Fixed `table=True` parameter usage
2. **Database Connection**: PostgreSQL connection working perfectly
3. **Admin Mounting**: Fixed `allow_routes` attribute error in auth provider
4. **Pydantic V2 Migration**: Completed migration to Pydantic 2.11.7
5. **Model Validation**: All models working with proper validation

### 📋 **PENDING: Future Enhancements**

#### Alembic Migration Setup
- [ ] Initialize Alembic configuration
- [ ] Configure SQLModel metadata integration
- [ ] Generate initial migration files
- [ ] Test migration up/down operations

#### Testing and Documentation
- [ ] Create comprehensive test suite
- [ ] Test admin functionality end-to-end
- [ ] Document setup and configuration
- [ ] Create development workflow guide

---

## 6. Authentication Architecture

### Current Authentication Systems

#### 6.1 Admin Authentication (Currently Implemented)
**Implementation**: Session-based authentication in `backend/admin/auth.py`
- **Method**: Username/Password (admin/admin123)
- **Storage**: Server-side sessions with signed cookies
- **Scope**: Admin interface only (`/admin/*`)
- **Technology**: Starlette sessions + custom `AdminAuthProvider`

```python
# Current admin auth flow
class AdminAuthProvider(AuthProvider):
    async def login(self, username: str, password: str, ...):
        # Validates against hardcoded admin credentials
        request.session["admin_user"] = {
            "username": username,
            "is_authenticated": True,
            "roles": ["admin"]
        }
```

#### 6.2 MCP Authentication (Currently Implemented)
**Implementation**: Bearer token authentication for MCP endpoints
- **Method**: JWT Bearer tokens
- **Scope**: MCP server endpoints (`/mcp/*`)
- **Technology**: FastAPI security schemes + JWT validation

#### 6.3 REST API Authentication (Currently Implemented)
**Implementation**: Optional bearer token for REST endpoints
- **Method**: JWT Bearer tokens
- **Scope**: REST API endpoints (`/api/*`)
- **Technology**: FastAPI security dependencies

### Future Supabase Integration Plan

#### 6.4 Frontend User Authentication (Planned - Supabase)
**Implementation**: Supabase Auth for React frontend users
- **Method**: Supabase Auth (OAuth, Email/Password, Magic Links)
- **Storage**: Supabase-managed sessions + JWTs
- **Scope**: Frontend application user authentication
- **Technology**: Supabase JS SDK + React integration

```javascript
// Planned frontend auth flow
import { createClient } from '@supabase/supabase-js'

const supabase = createClient(SUPABASE_URL, SUPABASE_ANON_KEY)

// User login
const { data, error } = await supabase.auth.signInWithPassword({
  email: 'user@example.com',
  password: 'password'
})
```

#### 6.5 Backend User Authentication (Planned - Supabase Integration)
**Implementation**: Supabase JWT validation in FastAPI backend
- **Method**: Supabase JWT validation
- **Storage**: Stateless JWT validation
- **Scope**: User-specific API endpoints
- **Technology**: FastAPI + Supabase JWT verification

```python
# Planned backend Supabase auth integration
from supabase import create_client
from fastapi import Depends, HTTPException

async def get_current_user(token: str = Depends(bearer_scheme)):
    # Validate Supabase JWT
    user = supabase.auth.get_user(token)
    if not user:
        raise HTTPException(401, "Invalid token")
    return user
```

### Authentication Architecture Best Practices

#### 6.6 Separation of Concerns Strategy

**Recommendation**: Keep authentication systems **SEPARATE** for different use cases:

1. **Admin Authentication**:
   - **Purpose**: Internal team access to admin panel
   - **Method**: Session-based (current implementation)
   - **Migration Plan**: Consider Supabase admin users or keep separate

2. **Frontend User Authentication**:
   - **Purpose**: Customer/end-user access to application
   - **Method**: Supabase Auth (planned)
   - **Integration**: JWT-based API access

3. **MCP Authentication**:
   - **Purpose**: Server-to-server MCP protocol
   - **Method**: Bearer tokens (current implementation)
   - **Migration Plan**: No change needed

#### 6.7 Database User Management Integration

**Current State**: Admin panel manages `User` model with basic fields
**Future Integration**: Two approaches for Supabase integration:

##### Option A: Dual User System (Recommended)
```sql
-- Admin users (internal team)
CREATE TABLE admin_users (
    id SERIAL PRIMARY KEY,
    username VARCHAR UNIQUE,
    password_hash VARCHAR,
    roles JSON
);

-- Application users (Supabase managed)
CREATE TABLE app_users (
    id UUID PRIMARY KEY,  -- Supabase user ID
    email VARCHAR,
    supabase_user_id UUID,
    profile_data JSON,
    created_at TIMESTAMP
);
```

##### Option B: Unified User System
```sql
-- Single user table with auth provider distinction
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR,
    auth_provider VARCHAR,  -- 'supabase' | 'admin'
    supabase_user_id UUID NULL,
    admin_credentials JSON NULL,
    roles JSON,
    created_at TIMESTAMP
);
```

**Recommendation**: **Option A (Dual System)** provides better separation of concerns and security isolation.

### 6.8 Implementation Roadmap

#### Phase 1: Current State ✅ **COMPLETED**
- [x] Admin authentication working
- [x] MCP authentication working
- [x] REST API basic structure

#### Phase 2: Supabase Frontend Integration 📋 **PLANNED**
- [ ] Set up Supabase project
- [ ] Implement React frontend authentication
- [ ] Add user registration/login UI
- [ ] Connect frontend auth to Supabase

#### Phase 3: Backend Supabase Integration 📋 **PLANNED**
- [ ] Add Supabase JWT validation to FastAPI
- [ ] Create user-specific API endpoints
- [ ] Implement user data synchronization
- [ ] Add user management to admin panel

#### Phase 4: Customer Document Integration 📋 **NEXT PRIORITY**
- [ ] Create customer document model
- [ ] Connect MCP document uploads to database
- [ ] Display real customer data in admin panel
- [ ] Implement user-document relationships

### 6.9 Customer Document Integration Test Case

To demonstrate the full data flow (Frontend → MCP → Database → Admin), let's implement customer document storage:

#### Proposed Implementation:
```python
# backend/models/customer_document.py
class CustomerDocument(BaseModel, table=True):
    __tablename__ = "customer_documents"

    id: int = Field(primary_key=True)
    filename: str
    content_type: str
    file_size: int
    content: str  # Processed document content
    metadata: dict = Field(default={}, sa_column=Column(JSON))
    uploaded_by_user_id: Optional[UUID] = None  # Link to future Supabase user
    upload_source: str = Field(default="mcp")  # mcp | frontend | api

    # Relationships
    extraction_results: List["DocumentExtraction"] = Relationship(back_populates="document")
```

#### Admin Panel Integration:
- View all uploaded documents
- See document processing results
- Track which user uploaded what
- Monitor MCP server activity

This would provide a real-world test case showing data flowing from the MCP server into the database and being manageable through the admin interface.

---

## 7. Technical Implementation Details

### Database Provider Support (Generic)

#### Local Development Configuration
```python
# Environment variables for local development (example)
DATABASE_URL = "postgresql://user@localhost:5432/app_dev"
```

#### Managed/Postgres-as-a-Service
- Use your provider's standard PostgreSQL connection string
- Keep credentials in environment variables; never commit secrets

### Starlette Admin Features Implemented

#### Core Features ✅ **COMPLETED**
- [x] **Multi-ORM Support**: SQLModel integration
- [x] **Authentication**: Username/password with session management
- [x] **CRUD Operations**: Auto-generated from SQLModel models
- [x] **Search & Filter**: Built-in DataTables functionality
- [x] **User Management**: Full user CRUD operations
- [x] **Admin Interface**: Accessible at `/admin`

#### Advanced Features 📋 **PLANNED**
- [ ] **Custom Fields**: React component integration
- [ ] **Custom Actions**: Workflow automation
- [ ] **File Upload**: Document management
- [ ] **Batch Operations**: Multi-record operations
- [ ] **Export**: CSV/Excel export capabilities
- [ ] **Internationalization**: Multi-language support
- [ ] **Real-time Updates**: WebSocket integration

---

## 8. UI Conversion Strategy

### Approach for Tailwind/React Redesign

**Goal:** Replace existing Tabler UI with Tailwind + custom React widgets.

#### Phase 2: Tailwind Integration
**Estimated Effort**: 4-6 days

**Approach**:
1. **Build Pipeline**: Configure Vite/ESBuild, Tailwind generates app.css; JS bundle app.js
2. **Base Layout**: Override `base.html` and replace Tabler classes with Tailwind utilities
3. **Component Styling**: Replace DataTables theme with Tailwind-styled components
4. **Theme System**: Implement consistent design tokens
5. **Responsive Design**: Mobile-first approach

#### Phase 3: React Components
**Estimated Effort**: 1-2 weeks

**Approach**:
1. **Component Mapping**: Map admin components to React
2. **Custom Fields**: Define CustomField with React form template
3. **Interactive Elements**: Enhanced UX with React widgets
4. **Real-time Features**: WebSocket integration for live updates
5. **State Management**: Client-side state handling

### React Integration in Custom Views

To heavily integrate React while keeping everything on one server:

- **Custom Views Setup**: Use Starlette-Admin's CustomView to create pages that embed React. For example, add a dashboard view that loads a React app for charts/analytics.
- **React Bundling**: Build React components with Vite (or similar) to generate static bundles (e.g., bundle.js, styles.css). Copy to a static directory like `backend/static/admin/`.
- **Embedding in Templates**: In Jinja templates for custom views, add mount points like `<div id="react-root"></div>` and script tags to load bundles.
- **Tailwind + React**: Draw from [TailAdmin](https://tailadmin.com/pricing) for pre-built components; customize with Tailwind classes in React.
- **Deployment**: FastAPI serves static files via `StaticFiles`. All runs in one process—no separate React server needed. This contrasts with full frameworks like [React-Admin](https://marmelab.com/react-admin/?utm_source=chatgpt.com), which we'd avoid for simplicity.
- **Benefits**: Heavy React use without splitting services; easy to Dockerize as one container.

### Build Pipeline

#### Vite/Tailwind Configuration
- Configure Vite/ESBuild for bundling
- Tailwind CSS compilation pipeline
- Hot reload for development
- Asset optimization for production

#### Template Structure for Conversion
```
backend/admin/templates/
├── base.html                  # TODO: Tailwind conversion
├── layout.html               # TODO: Tailwind conversion
├── components/               # TODO: React components
│   ├── forms/               # TODO: React form components
│   ├── tables/              # TODO: React table components
│   └── modals/              # TODO: React modal components
└── pages/                   # TODO: Page-specific templates
    ├── users/               # TODO: User management pages
    └── papers/              # TODO: Paper management pages
```

### React Mount Points
- Insert `<div id="app"></div>` in templates
- Load bundle in Jinja block tail
- Use render_function_key per field to render React component directly in DataTable

### Forms & Tables
- Keep Starlette-Admin field system and enhance with Tailwind classes
- Define custom CustomField with React form template
- Override DataTables theme or integrate complete React datagrid as CustomView

---

## 9. Testing & Deployment

### Testing Strategy

#### Current Testing Status
- ✅ Database connection tests
- ✅ Admin interface manual testing
- ✅ Model CRUD operations verified
- ✅ Authentication flow tested

#### Planned Testing
- [ ] Automated admin interface tests
- [ ] Model validation and relationships tests
- [ ] Authentication flow automation tests
- [ ] Integration with existing MCP/REST APIs
- [ ] Performance testing with larger datasets

### Deployment Preparation

#### Environment Variables
```bash
# Database
DATABASE_URL=postgresql://user:password@host:port/database

# Admin
ADMIN_SECRET_KEY=your-secret-key-here
ADMIN_USERNAME=admin
ADMIN_PASSWORD=secure-password

# Existing MCP variables
FASTMCP_AUTH_BEARER_PUBLIC_KEY=...
FASTMCP_AUTH_BEARER_ISSUER=...
FASTMCP_AUTH_BEARER_AUDIENCE=...
```

#### Production Deployment
- Database migration strategy
- Environment configuration
- Security hardening
- Monitoring and logging setup

---

## 10. Success Metrics

### Phase 1 Success Criteria ✅ **ACHIEVED**
- [x] Working admin interface accessible at `/admin`
- [x] User authentication and session management
- [x] CRUD operations for all models
- [x] Database integration working
- [x] Integration with existing FastAPI app
- [x] Local PostgreSQL database operational

### Phase 2 Success Criteria 📋 **PLANNED**
- [ ] Tailwind CSS fully integrated
- [ ] Consistent styling across all admin pages
- [ ] Mobile-responsive design
- [ ] Custom design system implementation

### Phase 3 Success Criteria 📋 **PLANNED**
- [ ] React components integrated
- [ ] Enhanced UX with interactive elements
- [ ] Real-time updates working
- [ ] Custom workflows implemented

### Customer Data Integration Success Criteria 📋 **NEXT PRIORITY**
- [ ] Customer document model created
- [ ] MCP uploads saving to database
- [ ] Real customer data visible in admin panel
- [ ] Full data flow demonstrated (Frontend → MCP → DB → Admin)

---

## 11. Next Steps

### Immediate Priorities

#### 1. React Integration Prototype 🎯 **HIGH PRIORITY**
- Create sample custom view with embedded React component.
- Set up Vite build pipeline for static bundles.
- Test serving React statics via FastAPI.

#### 2. Customer Document Integration 🎯 **HIGH PRIORITY**
Implement the full data flow demonstration:
- Create `CustomerDocument` model
- Connect MCP document uploads to PostgreSQL
- Add customer document admin view
- Test with real uploaded data from frontend

#### 3. Supabase Authentication Planning 📋 **MEDIUM PRIORITY**
- Set up Supabase project
- Plan user authentication architecture
- Design user management integration
- Prepare frontend authentication UI

#### 4. Admin Interface Enhancements 📋 **LOW PRIORITY**
- Add more admin views for other models
- Implement batch operations
- Add export functionality
- Improve user experience with React-enhanced custom pages

### Development Workflow

#### Quick Start Commands
```bash
# Install dependencies
uv sync

# Start development server
uv run uvicorn app.main:app --reload

# Access admin interface
open http://localhost:8000/admin/
# Login: admin / admin123
```

#### Current Working Environment
- ✅ **Backend Server**: Running on port 8000
- ✅ **Frontend Server**: React development server
- ✅ **Database**: Local PostgreSQL `fastmcp_dev`
- ✅ **Admin Interface**: http://localhost:8000/admin/

### Long-term Vision

1. **Functional Foundation** ✅: Working admin with local database
2. **Data Integration** 🔄: Real customer data flowing through system
3. **UI Enhancement** 📋: Tailwind/React conversion
4. **Production Ready** 📋: Supabase integration and deployment

The foundation is solid and ready for the next phase of real data integration!

---

## Recommendation: Prefer Starlette‑Admin for Admin Interfaces

When an administrative interface is required, prefer using Starlette‑Admin due to its:
- Component‑oriented design (Fields, Actions, Views) suitable for Tailwind/React evolution
- Built‑in authentication provider support
- Multi‑ORM support (SQLAlchemy/SQLModel)
- Rich list capabilities (search, sorting, filtering, batch actions)

This recommendation is provider‑agnostic and works across deployment environments.

---

## Appendix: Related Files

- `backend/docs/FASTAPI_PRINCIPLES.md` - Updated technology stack principles
- `backend/core/database.py` - Database connection utilities
- `backend/models/` - SQLModel model definitions
- `backend/admin/` - Starlette Admin implementation
- `pyproject.toml` - Updated dependencies
