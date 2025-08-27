<!--
LLM CHEATSHEET (Enforceable Guardrails)

Purpose:
- Condensed, enforceable rule set for all frontend work. Apply these rules to
  EVERY frontend prompt, edit, and PR to keep code stable, secure, and maintainable.
  Favor minimal, targeted changes with strong tests and clear logging.

Scope and structure:
- Mirrors EXACTLY the Table of Contents of the canonical Principles document:
  frontend/docs/REACT_FRONTEND_PRINCIPLES.md
- Keep this file and the Principles in lockstep. When a new chapter is added to
  the Principles, add the corresponding section here with concise bullets.

Edit format:
- Use directive verbs in bullets: Always / Never / Prefer / Use / Avoid.
- Keep bullets concise, high-signal, and actionable for an LLM.
- If additional context is necessary, add a short rationale on a new line.

Change policy:
- Default to minimal code changes; add structured logs where helpful; keep tests green.
- Update this cheat sheet FIRST when introducing or revising a guardrail, then
  reflect details in frontend/docs/REACT_FRONTEND_PRINCIPLES.md.
- Ensure terminology and ToC section numbering match the Principles exactly.
-->

# React Frontend Cheat Sheet (LLM Guardrails)

## 1. Project Architecture Overview
- **Baseline Policy**: React 19; Vite; TanStack Router (TanStack Start for SSR/SEO when justified); TypeScript everywhere; Tailwind v4; Bun; Vitest/RTL; Playwright.
- **Always**: Use TanStack Router (and Start for SSR); follow feature-first organization.
- **Never**: Next.js App Router or React Router; mixing routing paradigms.

### Recommended File Structure
- **Prefer**: Feature-based layout (`components/features/*`, co-locate hooks/types/tests).
- **Keep**: Global providers and routing in `src/main.tsx` and `routes/*`.

### Barrel-file Best Practices
- **Always**: Explicit named exports in barrels.
- **Never**: `export *` or re-exporting barrels across directories; avoid cycles.

## 2. Component Architecture Principles

### 1. Component Organization Patterns
- **Prefer**: Feature-first folders; co-locate tests and stories.
- **Avoid**: Type-based folders for complex features.

### 2. TypeScript Component Patterns
- **Always**: Strict prop interfaces; default parameter values vs. `defaultProps`.
- **Never**: Legacy lifecycles or deprecated APIs; implicit `any`.

### 3. Routing with TanStack Router
- **Always**: Use file routes, loaders, typed search params; prefetch with `defaultPreload="intent"`.
- **Never**: Ad-hoc route state in global stores.

### 4. DOM and Ref Notes (React 19)
- **Prefer**: `forwardRef`, modern JSX transform; test with RTL.
- **Never**: `findDOMNode` or legacy context.

### 5. Prefetching and Data Loading Strategy
- **Always**: Fetch route-critical data in loaders; align with TanStack Query cache via `ensureQueryData`.
- **Use**: `useQuery` for non-blocking component data.

## 3. Data Management & Fetching

### 1. API Layer Architecture
- **Prefer**: Native `fetch` wrapper with typed endpoints; attach JWT in header when needed.
- **SSR-first**: With TanStack Start, fetch server-side and cache via HTTP headers.

### 2. Modern Data Fetching Patterns
- **Use**: TanStack Query for server state, invalidation, background refetch.
- **Set**: Thoughtful `staleTime/gcTime`; deterministic query keys.

### 3. Optimistic UI (React 19)
- **Prefer**: `useOptimistic` for low-risk mutations; robust rollback on failure.

### 4. State Management Architecture
- **Order**: Local state → URL state (router) → TanStack Query (server state) → Zustand (UI cross-route).
- **Never**: Store server data or URL params in global stores.

## 4. Form Handling & Validation

### 1. React Hook Form Integration
- **Use**: RHF + Zod for complex validation; accessible labels/errors.

### 2. Advanced Form Component
- **Always**: Error handling with structured messages; disable buttons during submit.

### 3. React 19 Form Actions
- **Prefer**: `useActionState` + `useFormStatus` for simple forms.

## 5. Styling Architecture (Tailwind CSS)

### 1. Tailwind Configuration (v4)
- **Always**: Tailwind v4; tokens in `@theme`; avoid legacy config.

### 2. UI Library Strategy
- **Prefer**: Tailwind-only components; copy-in minimal shadcn as needed.
- **Avoid**: Heavy deps and global Radix; import per-component when required for a11y.

### 3. Component Variant Patterns
- **Use**: CVA + `cn` for variants; keep classnames minimal and consistent.

## 6. Performance Optimization

### 1. Code Splitting & Lazy Loading
- **Always**: Lazy-load heavy routes/components; keep skeletons lightweight.

### 2. Memoization Patterns
- **Default**: Enable React Compiler; add `memo/useMemo/useCallback` only when profiling shows wins.

### 3. Image Optimization
- **Prefer**: AVIF → WebP → JPG/PNG via `<picture>`; responsive `srcset/sizes`.
- **Always**: Set dimensions/aspect-ratio; `loading="lazy"`, `decoding="async"`.

### 4. Caching & Edge Functions
- **Use**: HTTP caching (`Cache-Control`, `ETag`); align client prefetch with cache.

### 5. Measuring & Auditing Performance
- **Measure**: Lighthouse/PageSpeed (CWV); React Profiler for targeted traces.

### 6. Font Loading Strategy (System-first)
- **Default**: System fonts; self-host minimal WOFF2 if needed with `font-display: swap`.

### 7. Guardrails & When to Optimize
- **Policy**: Measure first; remove stale memoization; keep bundle budgets.

## 7. Error Handling & Observability

### 1. Error Boundaries
- **Always**: Class-based boundary until function boundaries stabilize; user-friendly fallback.

### 2. API Error Handling
- **Use**: Structured `ApiError`; include `traceId` (`X-Request-ID`) in errors/logs.

### 3. Structured Logging & Custom Telemetry
- **Prefer**: Local console + beacon/fetch to FastAPI `/api/v1/log`; minimal, privacy-first payloads.

### 4. Real User Monitoring (RUM)
- **Track**: Core Web Vitals with `web-vitals`; send lightweight metrics.

### 5. Platform vs. User Analytics
- **Separate**: Observability (errors/perf) from product analytics (out of scope here).

### 6. Error Taxonomy & Traceability
- **Require**: `message`, `statusCode`, optional `code/details`, and `traceId` for all API errors.

## 8. Security Best Practices

### 1. XSS Prevention
- **Always**: Sanitize any HTML (`isomorphic-dompurify`); strict CSP in production.

### 2. Secure Storage
- **Never**: Store access tokens in `localStorage`; prefer in‑memory or short-lived `sessionStorage` only when unavoidable.

### 3. Authentication Patterns
- **Use**: Bearer JWT in headers; short-lived access with backend refresh flow; strict CORS and strong XSS prevention.

### 4. CSRF Protection
- **Note**: Not required for header-based JWT; if using cookies, enable CSRF only for those endpoints.

## 9. Accessibility (a11y)

### 1. ARIA Patterns
- **Always**: Semantic HTML; ARIA only to fill gaps; accessible dialog patterns.

### 2. Keyboard Navigation
- **Ensure**: Focus management; keyboard shortcuts opt-in and discoverable.

### 3. Testing Accessibility
- **Use**: `jest-axe` for unit/integration; Playwright a11y checks for pages.

## 10. Internationalization (i18n)

### 1. i18n Library and Configuration
- **Use**: `react-i18next` + language detector; primary persistence via URL param (`lng`).

### 2. Usage in Components
- **Always**: Wrap strings with `t()`; keep translation keys stable and descriptive.

### 3. Routing and Language Persistence
- **Prefer**: Update search params via router; avoid global store for language.

### 4. Backend Considerations (FastAPI)
- **Align**: Send `Accept-Language`; backend may return localized errors/content.

## 11. SSR with TanStack Start

### 1. Server-Side Data Loading & Auth
- **Always**: Validate session server-side; redirect before render.

### 2. Server Functions (Mutations)
- **Prefer**: Server functions for sensitive mutations; keep client thin.

### 3. Caching and Revalidation
- **Use**: HTTP cache headers; explicit revalidation where appropriate.

## 12. Development Workflow

### 1. TypeScript Configuration
- **Always**: `strict`, `noEmit`, modern module/JSX; path aliases for features.

### 2. Justfile Commands
- **Use**: `just` targets for install/test/build/ci; keep DX centralized.

### 3. Environment Configuration
- **Separate**: Frontend `VITE_*` from backend secrets; validate with Zod.

### 4. Developer Tooling & Debugging
- **Bun-only**: `bun install`, `bun run`, `bunx`; no npm/pnpm/yarn.
- **Prefer**: Console + lightweight debug logs; avoid noisy production logs.

## 13. CI/CD, Deployment & Testing Strategy

### 1. CI/CD Philosophy
- **Shift-left**: Pre-commit hooks; PR checks for type/lint/tests/build/audits.

### 2. Branching Strategy
- **Use**: GitHub Flow; small, descriptive feature branches; green main.

### 3. Environment Promotion
- **Default**: Main → production; add staging later if needed.

### 4. Deployment Patterns
- **SPA**: Static `dist/` to static hosts; **SSR**: containerized Node service (Start).

### 5. Automated Performance Audits
- **Run**: Lighthouse CI with budgets per PR; fail or warn on regressions.

### 6. Testing Strategy
- **Pyramid**: Unit (Vitest) + Integration (RTL+MSW) + E2E (Playwright) with focus on critical flows.

### 7. Component Testing Patterns
- **Use**: Custom render with providers; stable fixtures; minimal mocking.

### 8. E2E Testing with Playwright
- **Cover**: Auth, navigation, critical user journeys; cross-browser where feasible.

### 9. Vitest Configuration
- **Always**: `jsdom`, setup files, CSS enabled when necessary.

### 10. Mocking API with MSW
- **Prefer**: Mock at network boundary; avoid mocking fetch directly.

### 11. Testing Policy and Guardrails
- **Targets**: Integration-heavy coverage (≈75–85%); update tests with each change.

### 12. Storybook (optional)
- **Optional**: Keep lean; colocate stories with components.

## 14. Integrating React with FastAPI Backend

### 1. CORS for SPA
- **Always**: Explicit allowed origins; omit credentials for header-based JWT.

### 2. Vite Dev Proxy
- **Use**: Proxy `/api` to FastAPI in dev to avoid CORS preflights.

### 3. Authentication Alignment
- **Cookieless**: Access tokens via header; 401 → refresh → retry → login.

### 4. Caching and Revalidation
- **Coordinate**: Backend cache headers with client prefetch and query staleness.

## 15. Best Practices Checklist
- **Enforce**: TS strictness, Tailwind v4, typed APIs, error boundaries, a11y, tests.
- **Optimize**: Images, code-splitting, caching; track CWV; keep bundles lean.

## 16. React 19 Updates

### 1. Actions and Form Actions
- **Prefer**: Function actions + `useActionState`; minimal client-side ceremony.

### 2. Optimistic UI and Form Status
- **Use**: `useOptimistic` + `useFormStatus` for responsive UX.

### 3. DOM and Ref Notes
- **Always**: Modern JSX; `forwardRef`; RTL over legacy test renderers.
