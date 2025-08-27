<!--
PRINCIPLES (Canonical Reference; Enforceable Guidance)

Purpose:
- Full source of truth for React frontend architecture, security, performance,
  testing, and workflow. Apply these rules to EVERY frontend change to keep
  code stable, secure, and maintainable with minimal diffs and strong tests.

Relationship to the Cheat Sheet:
- Mirrors EXACTLY the Table of Contents used by the condensed guardrails file:
  frontend/docs/REACT_FRONTEND_CHEATSHEET.md
- Keep both documents in lockstep. When adding a chapter/rule here, update the
  cheat sheet with concise bullets in the same section number.

Edit format:
- Use directive verbs in per‑chapter guideline blocks: Always / Never / Prefer / Use / Avoid.
- Provide explanations, examples, and rationale here; keep the cheat sheet terse.
- Baseline (React 19, Vite, TanStack Router/Start, Tailwind v4, Bun, Vitest/RTL,
  Playwright) is summarized in Chapter 1 and elaborated in relevant chapters.

Change policy:
- Default to minimal, focused changes; add structured logging where helpful; keep tests green.
- Maintain ToC alignment and consistent terminology across both documents.
-->

# React Frontend Architecture & Best Practices Guide

This document provides comprehensive best practices for React development (with TanStack Router/Start and Vite), focusing on TypeScript integration, component architecture, and project structure that can be followed for consistent development across projects.

This guide is deployment-agnostic. Patterns and examples avoid any provider-specific assumptions (e.g., Vercel/Netlify/Cloudflare). Use environment variables and standard build tooling so the same codebase can be deployed to any platform.


# Core Guidelines

Note: The Core Guidelines are now integrated into the relevant chapters below
as explicit guideline blocks using the format: Always / Never / Prefer / Use / Avoid.
Refer to Chapter 1 for the baseline stack policy and to Chapter 8 for security/auth.

1) **Routing Strategy:** Standardize on **TanStack Router** (and **TanStack Start** where SSR/SEO is needed) with **Vite** as our build tool.
   - We **do not** use Next.js App Router.
   - We **do not** use React Router or any other custom routing library.
   - TanStack Router gives us strong type safety, modern freshness, and avoids the heavier, more outdated approach of Next.js routing.
   - With TanStack Start, we have the "new kid on the block" meta-framework that works seamlessly with Vite and offers built-in SSR support for SEO-sensitive pages.
   - If we only use TanStack Router (without Start), we may not need to deploy a separate Node.js server and can serve the app on our current platform.
 - Use TanStack Start specifically when SSR/SEO benefits justify the extra Node.js server deployment.

  **1a)** **React version policy (React 19 only)**
  - Use React 19 stable APIs exclusively across the codebase.
  - Do not introduce legacy React 17/18 patterns or deprecated APIs (see Guardrails → Never for concrete examples).
  - Prefer React 19 form actions (`useActionState`, `useFormStatus`) for simple forms; keep React Hook Form + Zod for complex validation flows.
  - When available, adopt the React Compiler to reduce manual memoization. Enable it at the project level (Vite) and use escape hatches sparingly; document any deviations.

  **1b)** *Use TanStack Query for server state; use component/local state (or a light store) for UI state.*

2) **Styling:** This project uses only Tailwind CSS v4—no legacy Tailwind (e.g., v3.x) code or configuration is permitted. All styles, utilities, and configuration must be fully upgraded to Tailwind 4. Review and refactor any old patterns to ensure complete compatibility with Tailwind 4 features and best practices.

3) **Build Tooling:** Do not use Create React App (CRA). Avoid Webpack where possible. Prefer Vite as our build tool. For SSR/SEO use-cases, use TanStack Start (Vite-powered SSR). We do not use Next.js App Router.

4) **Hooks & E2E Runner:** Use `pre-commit` as the single hook runner for the entire repo; Husky is not used. For E2E, we standardize on Playwright (WebKit/Firefox/Chromium support). Cypress is not used.

5) **Test Runner:** Use Vitest for Vite-based frontend projects. If a package is not Vite-based (e.g., Node utility libs), Jest is fine. Default to Vitest in this repo.

6) **Tooling & Package Manager (Bun-only):** We standardize on Bun for all Node.js runtime and package management tasks. Do not use `npm`, `pnpm`, or `yarn` commands anywhere in this project.
   - Use `bun install`, `bun run <script>`, and `bunx <cli>`.
   - Enforce versions via `package.json`:

   ```json
   {
     "packageManager": "bun@1.1.0",
     "engines": {
       "node": ">=20 <23",
       "bun": ">=1.1.0"
     }
   }
   ```
   - Keep the `Justfile` as the primary DX surface; it already uses Bun.

7) **Performance Optimization (React 19, Compiler-first):**
   - We enable the **React Compiler** by default to minimize unnecessary re-renders.
   - We measure with **Lighthouse/PageSpeed Insights** (Core Web Vitals) and use the **React DevTools Profiler** for targeted diagnostics; **React Scan** is optional during development.
   - We **do not** add manual memoization (`React.memo`/`useMemo`/`useCallback`) by default; only add it when measurements show it helps beyond the Compiler.
   - We **do not** rely on Next.js-specific tooling (e.g., Next.js Analytics) since we use Vite/TanStack.
   - See: Performance Optimization → Memoization Patterns and Measuring & Auditing.

8) **Image Optimization (native + CDN/responsive):**
   - We serve **AVIF** when supported, then **WebP**, with **JPEG/PNG** fallback via `<picture>` and responsive `srcset`/`sizes`.
   - We prevent CLS with explicit dimensions or aspect-ratio and use `loading="lazy"`/`decoding="async"`; consider `fetchpriority="high"` + preload for a single LCP hero.
   - We prefer a **CDN with on-the-fly resizing/format negotiation**; if self-hosting, pre-generate variants, use hashed filenames, and long cache headers.
   - We **do not** use Next.js `<Image>` (not applicable in Vite/TanStack) and **do not** ship oversized, non-responsive images.
   - See: Performance Optimization → Image Optimization.

### LLM Guardrails: Always / Never / Choose X vs Y

- **Always**
  - **React 19 only**: Use React 19 APIs and patterns throughout. Remove or reject legacy 17/18-era code in reviews.
  - **TypeScript everywhere**: Define explicit prop interfaces for all components.
  - **Feature-first organization**: Use `components/features/*` and co-locate related hooks/types with the feature.
  - **Auth via Bearer JWT in Authorization header (cookieless)**: Send access tokens in the `Authorization: Bearer <token>` header. No CSRF is required for header-based auth; enforce strict CORS and prioritize XSS prevention. See [backend/docs/SECURITY.md](../../backend/docs/SECURITY.md#oauth2-with-jwt-authentication) and the FastAPI tutorial on Bearer JWTs ([OAuth2 with JWT](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)).
  - **Styling via Tailwind v4**: Use utilities and `@theme` tokens; use CVA for variants and `cn` for class merging.
  - **Testing with RTL/Vitest**: Use MSW to mock network at the boundary for unit/integration tests.

- **Never**
  - **Store access tokens in `localStorage`** (even encrypted). Prefer in‑memory storage; if persistence is unavoidable, use short‑lived `sessionStorage`. Never store refresh tokens client-side.
  - **Use `export *` in barrels** or re-export barrels across directories.
  - **Mix server and client fetching for the same resource** without a strong reason and clear separation.
  - **Add heavy dependencies for trivial problems**; prefer native APIs and small utilities.
  - **Use legacy React APIs/patterns** from React 17/18: `ReactDOM.render`, `hydrate`, legacy context (`contextTypes`/`childContextTypes`), `findDOMNode`, `defaultProps` on function components, legacy lifecycles (`componentWillMount/ReceiveProps/Update`, any `UNSAFE_*`).
  - **Include `'use client'` directives**. We don't use RSC/Next.js in this stack; the directive is unnecessary in Vite projects.
  - **Over-memoize by default**. Prefer the React Compiler where enabled; add `React.memo`/`useMemo`/`useCallback` only when profiling shows a benefit.

  Legacy vs React 19 entrypoint example:

  ```tsx
  // ❌ Legacy (avoid)
  // ReactDOM.render(<App />, document.getElementById('root'))

  // ✅ React 19
  import React from 'react'
  import ReactDOM from 'react-dom/client'
  import { App } from './App'

  ReactDOM.createRoot(document.getElementById('root')!).render(
    <React.StrictMode>
      <App />
    </React.StrictMode>
  )
  ```

  Additional example (defaults):

  ```tsx
  // ❌ Legacy (avoid)
  // Function component defaultProps are deprecated
  function Button({ size }: { size?: 'sm' | 'md' | 'lg' }) {}
  ;(Button as any).defaultProps = { size: 'md' }

  // ✅ React 19 / TypeScript defaults
  function Button({ size = 'md' }: { size?: 'sm' | 'md' | 'lg' }) {}
  ```

- **When choosing between X and Y**
  - **Fetching preference order**: server fetch (SSR with TanStack Start) > server actions/mutations (forms) > TanStack Query (client-interactive/live data) > Axios only if interceptors are required; otherwise prefer `fetch`.
  - **State Management Policy (in order of preference):**
    1. **Local State:** Use `useState`/`useReducer` for component-specific state.
    2. **URL State:** Use **TanStack Router** search params for filters, tabs, etc.
    3. **Server State Cache:** Use **TanStack Query** for all API data.
    4. **Global UI State:** Use **Zustand** for cross-route UI state (e.g., theme, sidebar status).
    - Do **not** put server data or URL parameters in the global store. See the full policy below.
  - **Forms**: React 19 form actions (`useActionState`) for simple forms; React Hook Form + Zod for complex validation flows.


## 📑 **Table of Contents**

1. [Project Architecture Overview](#project-architecture-overview)
   - [Recommended File Structure](#recommended-file-structure)
   - [Barrel-file Best Practices](#barrel-file-best-practices)
2. [Component Architecture Principles](#component-architecture-principles)
   - [1. Component Organization Patterns](#1-component-organization-patterns)
   - [2. TypeScript Component Patterns](#2-typescript-component-patterns)
   - [3. Routing with TanStack Router](#3-routing-with-tanstack-router)
   - [4. DOM and Ref Notes (React 19)](#4-dom-and-ref-notes-react-19)
   - [5. Prefetching and Data Loading Strategy](#5-prefetching-and-data-loading-strategy)
3. [Data Management & Fetching](#data-management--fetching)
   - [1. API Layer Architecture](#1-api-layer-architecture)
   - [2. Modern Data Fetching Patterns](#2-modern-data-fetching-patterns)
   - [3. Optimistic UI (React 19)](#3-optimistic-ui-react-19)
   - [4. State Management Architecture](#4-state-management-architecture)
4. [Form Handling & Validation](#form-handling--validation)
   - [1. React Hook Form Integration](#1-react-hook-form-integration)
   - [2. Advanced Form Component](#2-advanced-form-component)
   - [3. React 19 Form Actions](#3-react-19-form-actions)
5. [Styling Architecture (Tailwind CSS)](#styling-architecture-tailwind-css)
   - [1. Tailwind Configuration](#1-tailwind-configuration)
   - [2. UI Library Strategy (shadcn/ui, minimal dependencies)](#2-ui-library-strategy-shadcnui-minimal-dependencies)
   - [3. Component Variant Patterns](#3-component-variant-patterns)
6. [Performance Optimization](#performance-optimization)
   - [1. Code Splitting & Lazy Loading](#1-code-splitting--lazy-loading)
   - [2. Memoization Patterns](#2-memoization-patterns)
   - [3. Image Optimization](#3-image-optimization)
   - [4. Caching & Edge Functions](#4-caching--edge-functions)
   - [5. Measuring & Auditing Performance](#5-measuring--auditing-performance)
   - [6. Font Loading Strategy (System-first)](#6-font-loading-strategy-system-first)
   - [7. Guardrails & When to Optimize](#7-guardrails--when-to-optimize)
7. [Error Handling & Observability](#error-handling--observability)
   - [1. Error Boundaries](#1-error-boundaries)
   - [2. API Error Handling](#2-api-error-handling)
   - [3. Structured Logging & Custom Telemetry](#3-structured-logging--custom-telemetry)
   - [4. Real User Monitoring (RUM)](#4-real-user-monitoring-rum)
   - [5. Platform vs. User Analytics](#5-platform-vs-user-analytics)
   - [6. Error Taxonomy & Traceability](#6-error-taxonomy--traceability)
8. [Security Best Practices](#security-best-practices)
   - [1. XSS Prevention](#1-xss-prevention)
   - [2. Secure Storage](#2-secure-storage)
   - [3. Authentication Patterns](#3-authentication-patterns)
   - [4. CSRF Protection](#4-csrf-protection)
9. [Accessibility (a11y)](#accessibility-a11y)
    - [1. ARIA Patterns](#1-aria-patterns)
    - [2. Keyboard Navigation](#2-keyboard-navigation)
    - [3. Testing Accessibility](#3-testing-accessibility)
10. [Internationalization (i18n)](#internationalization-i18n)
    - [1. i18n Library and Configuration](#1-i18n-library-and-configuration)
    - [2. Usage in Components](#2-usage-in-components)
    - [3. Routing and Language Persistence](#3-routing-and-language-persistence)
    - [4. Backend Considerations (FastAPI)](#4-backend-considerations-fastapi)
11. [SSR with TanStack Start](#ssr-with-tanstack-start)
    - [1. Server-Side Data Loading & Auth](#1-server-side-data-loading--auth)
    - [2. Server Functions (Mutations)](#2-server-functions-mutations)
    - [3. Caching and Revalidation](#3-caching-and-revalidation)
12. [Development Workflow](#development-workflow)
    - [1. TypeScript Configuration](#1-typescript-configuration)
    - [2. Justfile Commands](#2-justfile-commands)
    - [3. Environment Configuration](#3-environment-configuration)
    - [4. Developer Tooling & Debugging](#4-developer-tooling--debugging)
13. [CI/CD, Deployment & Testing Strategy](#cicd-deployment--testing-strategy)
    - [1. CI/CD Philosophy: Heavy Pre-Commit and PR Validation](#1-cicd-philosophy-heavy-pre-commit-and-pr-validation)
    - [2. Branching Strategy: GitHub Flow](#2-branching-strategy-github-flow)
    - [3. Environment Promotion](#3-environment-promotion)
    - [4. Deployment Patterns (Deployment-Agnostic)](#4-deployment-patterns-deployment-agnostic)
    - [5. Automated Performance Audits](#5-automated-performance-audits)
    - [6. Testing Strategy](#6-testing-strategy)
    - [7. Component Testing Patterns](#7-component-testing-patterns)
    - [8. E2E Testing with Playwright](#8-e2e-testing-with-playwright)
    - [9. Vitest Configuration (Vite projects)](#9-vitest-configuration-vite-projects)
    - [10. Mocking API with MSW (Integration tests)](#10-mocking-api-with-msw-integration-tests)
    - [11. Testing Policy and Guardrails](#11-testing-policy-and-guardrails)
    - [12. Storybook (optional)](#12-storybook-optional)
14. [Integrating React with FastAPI Backend](#integrating-react-with-fastapi-backend)
    - [1. CORS for SPA](#1-cors-for-spa)
    - [2. Vite Dev Proxy](#2-vite-dev-proxy)
    - [3. Authentication Alignment](#3-authentication-alignment)
    - [4. Caching and Revalidation](#4-caching-and-revalidation)
15. [Best Practices Checklist](#best-practices-checklist)
16. [React 19 Updates](#react-19-updates)
    - [1. Actions and Form Actions](#1-actions-and-form-actions)
    - [2. Optimistic UI and Form Status](#2-optimistic-ui-and-form-status)
    - [3. DOM and Ref Notes](#3-dom-and-ref-notes)

---

## 🏗️ **Project Architecture Overview**

Guidelines
- **Always**: Use React 19, Vite, TypeScript, and TanStack Router; adopt TanStack Start when SSR/SEO benefits justify it.
- **Prefer**: Feature-first organization with co-located hooks/types/tests.
- **Never**: Next.js App Router, React Router, or mixing routing paradigms.
**Routing Strategy:** Standardize on **TanStack Router** (and **TanStack Start** where SSR/SEO is needed) with **Vite** as our build tool.
   - We **do not** use Next.js App Router.
   - We **do not** use React Router or any other custom routing library.
   - TanStack Router gives us strong type safety, modern freshness, and avoids the heavier, more outdated approach of Next.js routing.
   - With TanStack Start, we have the "new kid on the block" meta-framework that works seamlessly with Vite and offers built-in SSR support for SEO-sensitive pages.
   - If we only use TanStack Router (without Start), we may not need to deploy a separate Node.js server and can serve the app on our current platform.
   - Use TanStack Start specifically when SSR/SEO benefits justify the extra Node.js server deployment.

### **Recommended File Structure**
```
frontend/
├── README.md                     # Project overview and quick start
├── package.json                  # Dependencies and scripts
├── vite.config.ts              # Vite configuration
├── tsconfig.json                # TypeScript configuration
├── .eslintrc.json              # ESLint configuration
├── vitest.config.ts              # Vitest testing configuration
├── playwright.config.ts        # Playwright E2E testing
├── Justfile                    # Development commands
├── .env.local                  # Environment variables (local)
├── .env.example               # Environment variables template
├── src/                      # Application source
│   ├── app.css              # Global styles
│   ├── main.tsx             # App bootstrap
│   ├── routes/              # TanStack Router routes
│   │   ├── __root.tsx       # Root route layout
│   │   ├── index.tsx        # Home route
│   │   ├── dashboard/       # Nested routes
│   │   │   ├── index.tsx
│   │   │   └── settings.tsx
│   │   └── auth/
│   │       ├── login.tsx
│   │       └── register.tsx
├── components/               # Reusable UI components
│   ├── ui/                  # Base UI components (shadcn/ui style)
│   ├── tailwind-only/       # Dependency-free, Tailwind-only components (safe above-the-fold)
│   │   ├── __tests__/      # Component-specific tests
│   │   │   ├── button.test.tsx
│   │   │   └── card.test.tsx
│   │   ├── button.tsx      # Button component
│   │   ├── card.tsx        # Card component
│   │   ├── input.tsx       # Input component
│   │   ├── modal.tsx       # Modal component
│   │   └── index.ts        # Barrel exports
│   ├── forms/              # Form components
│   │   ├── LoginForm.tsx
│   │   ├── ProfileForm.tsx
│   │   └── ContactForm.tsx
│   ├── layout/             # Layout components
│   │   ├── Header.tsx
│   │   ├── Footer.tsx
│   │   ├── Sidebar.tsx
│   │   └── Navigation.tsx
│   ├── features/           # Feature-specific components
│   │   ├── auth/
│   │   │   ├── AuthProvider.tsx
│   │   │   ├── LoginButton.tsx
│   │   │   └── UserProfile.tsx
│   │   ├── dashboard/
│   │   │   ├── DashboardCard.tsx
│   │   │   └── MetricsChart.tsx
│   │   └── chat/
│   │       ├── ChatMessage.tsx
│   │       ├── ChatInput.tsx
│   │       └── MessageList.tsx
│   └── common/             # Common/shared components
│       ├── LoadingSpinner.tsx
│       ├── ErrorBoundary.tsx
│       └── PageTitle.tsx
├── hooks/                  # Custom React hooks
│   ├── useAuth.ts         # Authentication hook
│   ├── useLocalStorage.ts # Local storage hook
│   ├── useApi.ts          # API interaction hook
│   ├── useDebounce.ts     # Debounce hook
│   └── index.ts           # Barrel exports
├── lib/                   # Utility libraries and configurations
│   ├── utils.ts          # Utility functions
│   ├── constants.ts      # Application constants
│   ├── validations.ts    # Form validation schemas
│   ├── api.ts            # API client configuration
│   ├── auth.ts           # Authentication utilities
│   └── db.ts             # Database client (if applicable)
├── types/                # TypeScript type definitions
│   ├── index.ts          # Common types
│   ├── api.ts            # API response types
│   ├── auth.ts           # Authentication types
│   ├── user.ts           # User-related types
│   └── jest-dom.d.ts     # Testing type extensions
├── styles/               # Styling files
│   ├── globals.css       # Global styles (if not in app/)
│   ├── components.css    # Component-specific styles
│   └── utilities.css     # Utility classes
├── public/               # Static assets
│   ├── images/          # Image assets
│   │   ├── logo.svg
│   │   ├── hero-bg.jpg
│   │   └── icons/       # Icon assets
│   ├── fonts/           # Custom fonts (if not using web fonts)
│   └── manifest.json    # PWA manifest
├── __tests__/           # Global test utilities and setup
│   ├── setup.ts         # Test setup configuration
│   ├── mocks/           # Test mocks
│   │   ├── api.ts
│   │   └── router.ts
│   └── utils/           # Test utilities
│       ├── render.tsx   # Custom render function
│       └── fixtures.ts  # Test data fixtures
├── e2e/                 # End-to-end tests
│   ├── auth.spec.ts     # Authentication E2E tests
│   ├── dashboard.spec.ts # Dashboard E2E tests
│   └── user-flow.spec.ts # Complete user flow tests
├── docs/                # Project documentation
│   ├── COMPONENT_GUIDE.md      # Component development guide
│   ├── TESTING_STRATEGY.md     # Testing approach and patterns
│   ├── DEPLOYMENT.md           # Deployment instructions
│   └── STYLING_GUIDE.md        # Styling conventions
└── coverage/            # Test coverage reports (generated)
```

### **Barrel-file Best Practices**

> ⚠️ **Barrel-file Caveats**
> We use `index.ts` barrel files for cleaner imports, but they must be used thoughtfully:
> -   **Avoid `export *`**: Prefer explicit named exports (`export { Button } from './Button'`). This makes the dependency graph clearer and helps bundlers with tree-shaking.
> -   **Watch for Circular Dependencies**: Never have two barrels import from each other. Our ESLint configuration (`import/no-cycle`) is enabled to catch these mistakes automatically.
> -   **Keep Barrels Shallow**: A barrel file should only export modules from its own directory. Avoid creating barrels that re-export other barrels from deeper in the file tree.

---

## 🧩 **Component Architecture Principles**

Guidelines
- **Always**: Use strict TypeScript props and defaults; prefer accessibility and semantic HTML.
- **Prefer**: Feature-first component organization with co-located tests/stories.
- **Never**: Legacy lifecycle APIs, `defaultProps` on functions, or `findDOMNode`.

### **1. Component Organization Patterns**

#### **By Feature vs. By Type**
```typescript
// ✅ PREFERRED - Feature-based organization
components/
├── features/
│   ├── auth/
│   │   ├── LoginForm.tsx
│   │   ├── AuthProvider.tsx
│   │   └── useAuth.ts        # Co-locate related hooks
│   ├── dashboard/
│   │   ├── DashboardCard.tsx
│   │   ├── MetricsChart.tsx
│   │   └── useDashboard.ts
│   └── chat/
│       ├── ChatMessage.tsx
│       ├── ChatInput.tsx
│       └── types.ts          # Feature-specific types

// ❌ AVOID - Type-based organization (for complex features)
components/
├── forms/
│   ├── LoginForm.tsx
│   ├── DashboardForm.tsx
│   └── ChatForm.tsx          # Mixed concerns
```

### **2. TypeScript Component Patterns**

#### **Functional Components with Strict TypeScript**
```typescript
// components/ui/Button.tsx
import { ButtonHTMLAttributes, forwardRef } from 'react'
import { cn } from '@/lib/utils'
import { cva, type VariantProps } from 'class-variance-authority'

const buttonVariants = cva(
  'inline-flex items-center justify-center rounded-md text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:opacity-50 disabled:pointer-events-none ring-offset-background',
  {
    variants: {
      variant: {
        default: 'bg-primary text-primary-foreground hover:bg-primary/90',
        destructive: 'bg-destructive text-destructive-foreground hover:bg-destructive/90',
        outline: 'border border-input hover:bg-accent hover:text-accent-foreground',
        secondary: 'bg-secondary text-secondary-foreground hover:bg-secondary/80',
        ghost: 'hover:bg-accent hover:text-accent-foreground',
        link: 'underline-offset-4 hover:underline text-primary',
      },
      size: {
        default: 'h-10 py-2 px-4',
        sm: 'h-9 px-3 rounded-md',
        lg: 'h-11 px-8 rounded-md',
        icon: 'h-10 w-10',
      },
    },
    defaultVariants: {
      variant: 'default',
      size: 'default',
    },
  }
)

export interface ButtonProps
  extends ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  loading?: boolean
}

const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, loading, children, ...props }, ref) => {
    return (
      <button
        className={cn(buttonVariants({ variant, size, className }))}
        ref={ref}
        disabled={loading || props.disabled}
        aria-busy={loading}
        {...props}
      >
        {loading ? <LoadingSpinner className="mr-2" /> : null}
        {children}
      </button>
    )
  }
)
Button.displayName = 'Button'

export { Button, buttonVariants }
```

### **3. Routing with TanStack Router**

```tsx
// src/main.tsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import { createRouter, RouterProvider } from '@tanstack/react-router'
import { routeTree } from './routeTree.gen'

const router = createRouter({ routeTree })

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router
  }
}

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>,
)
```

#### Loaders, typed search params, and SEO

- Use route loaders to fetch data that belongs to the route; co-locate loader and UI for clarity.
- Prefer typed search params for state that should live in the URL.
- For SPA-only apps, manage `<title>`/meta via `react-helmet-async` and prerender if needed.
- When SSR/SEO and TTFB matter, use TanStack Start (Streaming SSR + server functions) instead of client-only SPA.

Example guard using a loader redirect:

```ts
// src/routes/dashboard/index.tsx
import { createFileRoute, redirect } from '@tanstack/react-router'
import { getSession } from '@/lib/auth/session'

export const Route = createFileRoute('/dashboard')({
  loader: async () => {
    const session = await getSession()
    if (!session) {
      throw redirect({ to: '/auth/login', search: { redirectTo: '/dashboard' } })
    }
  },
  component: DashboardPage,
})
```

> RSC note: We do not use React Server Components in this stack. For SSR/SEO we use TanStack Start's Streaming SSR and server functions, keeping Vite's DX with typed routing.

### **4. DOM and Ref Notes (React 19)**

- Prefer the modern JSX transform (required in React 19 projects).
- Access refs via component props (e.g., `props.ref` when forwarding) and continue to use `forwardRef` for custom components.
- Testing: prefer React Testing Library over `react-test-renderer` for future compatibility.

### **5. Prefetching and Data Loading Strategy**

A coherent data loading strategy is key to performance. TanStack Router and TanStack Query should work together to prevent redundant data fetching.

- **Prefetching on Hover**: Enable prefetching on links to load route code and data before the user clicks. This makes navigation feel instantaneous. Configure this in your `RouterProvider`.

  ```tsx
  <RouterProvider router={router} defaultPreload="intent" />
  ```
  `'intent'` is a good default: it prefetches on hover or touchstart.

- **Route Loaders vs. `useQuery`**:
  - **Use Route Loaders for Critical Data**: Data that is essential for a route to render should be fetched in the route's `loader` function. The router will ensure this data is loaded (and can show a pending state) before rendering the component.
  - **Use `useQuery` for Component-Level Data**: Data that is not critical for the initial render, is interactive (e.g., depends on user input), or is needed by a reusable component can be fetched with `useQuery`.
  - **Cache Alignment**: TanStack Router's loaders and TanStack Query share the same underlying `QueryClient`. To avoid double-fetching, use `queryClient.ensureQueryData()` inside your loader. This pattern checks the cache for fresh data first and only fetches if the data is stale or missing.

  ```ts
  // src/routes/posts/[postId].tsx
  import { queryOptions, createFileRoute } from '@tanstack/react-router'
  import { queryClient, getPostQueryOptions } from '@/lib/queries'

  export const Route = createFileRoute('/posts/$postId')({
    // Loader fetches critical data, aligning with the query cache
    loader: ({ params }) =>
      queryClient.ensureQueryData(getPostQueryOptions(params.postId)),
    component: PostComponent,
  })

  function PostComponent() {
    const { postId } = Route.useParams()
    // The data is already in the cache from the loader, so this call is instant.
    const { data: post } = useSuspenseQuery(getPostQueryOptions(postId))

    return <div>...</div>
  }
  ```

---

## 📊 **Data Management & Fetching**

Guidelines
- **Always**: Use TanStack Query for server state and invalidation; align loaders with the query cache.
- **Prefer**: Native `fetch` wrapper with typed endpoints; SSR/server functions when appropriate.
- **Never**: Mirror server data in global stores; duplicate URL state in stores.

### **1. API Layer Architecture**

- **Server-first (TanStack Start SSR/server functions):** Prefer fetching on the server with caching/revalidation and pass data to the client via SSR. Use HTTP caching headers or framework cache where applicable.
- **Client (SPA/CSR portions):** Use the unified `api` client below, built on native `fetch`. Introduce **TanStack Query** when you need invalidation, background refetch, live updates, or optimistic UI.

```ts
// lib/api/client.ts - Unified fetch-based API Client
import { env } from '@/lib/env'
import { ApiError, handleApiError } from '@/lib/errors'
// import { getAccessToken } from '@/lib/auth/token' // Implement per your auth flow

// Extend the RequestInit type to include a custom 'auth' property
interface CustomRequestInit extends RequestInit {
  auth?: boolean
}

async function api<T>(
  endpoint: string,
  options: CustomRequestInit = {}
): Promise<T> {
  const { auth = true, ...fetchOptions } = options

  const headers = new Headers(fetchOptions.headers || {})
  headers.set('Content-Type', 'application/json')

  // Cookieless JWT: attach Authorization header
  if (auth) {
    // const token = getAccessToken()
    // if (token) headers.set('Authorization', `Bearer ${token}`)
  }

  try {
    const response = await fetch(`${env.VITE_API_URL}${endpoint}`, {
      ...fetchOptions,
      // For cookieless JWT, do not include cookies by default
      headers,
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      throw new ApiError(
        errorData.message || `HTTP error! Status: ${response.status}`,
        response.status,
        errorData.code,
        errorData.details
      )
    }

    // Handle cases where the response is empty (e.g., 204 No Content)
    if (response.status === 204) {
      return null as T
    }

    return (await response.json()) as T
  } catch (error) {
    throw handleApiError(error)
  }
}

export const apiClient = {
  get: <T>(endpoint: string, options?: CustomRequestInit) =>
    api<T>(endpoint, { ...options, method: 'GET' }),
  post: <T>(endpoint:string, body: any, options?: CustomRequestInit) =>
    api<T>(endpoint, { ...options, method: 'POST', body: JSON.stringify(body) }),
  put: <T>(endpoint: string, body: any, options?: CustomRequestInit) =>
    api<T>(endpoint, { ...options, method: 'PUT', body: JSON.stringify(body) }),
  patch: <T>(endpoint: string, body: any, options?: CustomRequestInit) =>
    api<T>(endpoint, { ...options, method: 'PATCH', body: JSON.stringify(body) }),
  delete: <T>(endpoint: string, options?: CustomRequestInit) =>
    api<T>(endpoint, { ...options, method: 'DELETE' }),
}

// lib/api/endpoints.ts - Type-safe API endpoints
export const apiEndpoints = {
  auth: {
    login: '/auth/login',
    logout: '/auth/logout',
    refresh: '/auth/refresh',
    profile: '/auth/profile',
  },
  users: {
    list: '/users',
    get: (id: string) => `/users/${id}`,
    update: (id: string) => `/users/${id}`,
    delete: (id: string) => `/users/${id}`,
  },
  products: {
    list: '/products',
    get: (id: string) => `/products/${id}`,
    create: '/products',
    update: (id: string) => `/products/${id}`,
  },
} as const
```

### **2. Modern Data Fetching Patterns**

#### **Using TanStack Query (React Query)**
```typescript
// lib/queries/products.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '@/lib/api/client'
import { apiEndpoints } from '@/lib/api/endpoints'
import { Product, CreateProductDto } from '@/types/product'

// Query keys factory
export const productKeys = {
  all: ['products'] as const,
  lists: () => [...productKeys.all, 'list'] as const,
  list: (filters: string) => [...productKeys.lists(), { filters }] as const,
  details: () => [...productKeys.all, 'detail'] as const,
  detail: (id: string) => [...productKeys.details(), id] as const,
}

// Fetch products hook
export function useProducts(filters?: string) {
  return useQuery({
    queryKey: productKeys.list(filters || ''),
    queryFn: () => {
      // Construct the URL with query parameters
      const endpoint = filters
        ? `${apiEndpoints.products.list}?${new URLSearchParams({ filters })}`
        : apiEndpoints.products.list
      return apiClient.get<Product[]>(endpoint)
    },
    staleTime: 5 * 60 * 1000, // 5 minutes
    gcTime: 10 * 60 * 1000, // 10 minutes (formerly cacheTime)
  })
}

// Get single product
export function useProduct(id: string) {
  return useQuery({
    queryKey: productKeys.detail(id),
    queryFn: () => apiClient.get<Product>(apiEndpoints.products.get(id)),
    enabled: !!id,
  })
}

// Create product mutation
export function useCreateProduct() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (newProduct: CreateProductDto) =>
      apiClient.post<Product>(apiEndpoints.products.create, newProduct),
    onSuccess: () => {
      // Invalidate and refetch
      queryClient.invalidateQueries({ queryKey: productKeys.lists() })
    },
    onError: (error) => {
      console.error('Failed to create product:', error)
    },
  })
}

// Usage in component
export function ProductList() {
  const { data: products, isLoading, error } = useProducts()
  const createProduct = useCreateProduct()

  if (isLoading) return <ProductSkeleton />
  if (error) return <ErrorMessage error={error} />

  return (
    <div>
      {products?.map(product => (
        <ProductCard key={product.id} product={product} />
      ))}
    </div>
  )
}
```

### **3. Optimistic UI (React 19)**

- **`useOptimistic`**: Use for immediate UI updates while an async operation is pending. It's a great fit for mutations (e.g., likes, toggles) where you want the UI to feel instant.
- **`useFormStatus`**: Use inside form subtrees to react to submission state without prop drilling.
- Prefer optimistic updates for low-risk operations and ensure robust rollback on failure.

```tsx
import { useOptimistic } from 'react'

export function LikeButton({ initialCount, submit }: { initialCount: number; submit: () => Promise<void> }) {
  const [optimisticCount, addOptimistic] = useOptimistic(initialCount, (state, delta: number) => state + delta)

  return (
    <button
      onClick={async () => {
        addOptimistic(1)
        try { await submit() } catch { addOptimistic(-1) }
      }}
      className="btn"
    >
      ❤️ {optimisticCount}
    </button>
  )
}
```

### **4. State Management Architecture**

#### **State Management Policy (Layers & Defaults)**

**Layered approach**
- **Server state (authoritative API data):** Use **TanStack Query** for fetching, caching, revalidation, and mutations. Do **not** mirror server data in any global store.
- **URL / Route state:** Use **TanStack Router** (typed search params, loaders). Do **not** duplicate route params in a store.
- **Cross‑route UI / client state:** Default to a light client store. Our default is **Zustand**.

**Why Zustand by default**
- Minimal API, tiny bundle, selector‑based updates, good DevTools, easy persistence. Works seamlessly with Vite and complements TanStack Query/Router without ceremony.

**Jotai (first alternative, not default)**
- Choose **Jotai** when you want **fine‑grained, atom‑level updates** and **composable derived state** for small shared bits (theme, feature flags, wizard steps) sprinkled across many components.
- Great TypeScript ergonomics; only components that use an atom re‑render. Prefer Jotai when a single global store feels too coarse.

**Redux Toolkit (avoid by default; use when justified)**
- Use **RTK** only when team/process requirements demand **strict structure, middleware, time‑travel debugging, traceable actions**, or when integrating with an existing Redux ecosystem.
- Trade‑off: more ceremony and boilerplate than Zustand/Jotai.

**XState (avoid by default; use for complex workflows)**
- Use **XState** for **explicit state machines/statecharts** in complex flows (multi‑step wizards, async orchestration, recoverable error flows). Scope machines to the feature; do not use as a global store.

**Rules of thumb**
- Prefer **local component state** first; reach for a store only when state spans routes or components.
- Do **not** store server data in client stores; use TanStack Query.
- Do **not** mirror router state in stores; prefer typed search params.
- If you pick **Jotai/RTK/XState** over Zustand, add a short justification in the PR description (what requirement it meets).

```tsx
// Jotai sample (atoms for small shared UI state)
import { atom, useAtom } from 'jotai'

export const themeAtom = atom<'light' | 'dark'>('light')
export const isDarkAtom = atom((get) => get(themeAtom) === 'dark')

export function ThemeToggle() {
  const [theme, setTheme] = useAtom(themeAtom)
  return (
    <button onClick={() => setTheme(theme === 'light' ? 'dark' : 'light')}>
      Theme: {theme}
    </button>
  )
}
```

#### **Zustand for Global State**
```typescript
// stores/useUiStore.ts
// This store is for UI state that is shared across routes.
// Avoid storing server state or route parameters here.
import { create } from 'zustand'
import { devtools, persist } from 'zustand/middleware'
import { immer } from 'zustand/middleware/immer'

type Theme = 'light' | 'dark' | 'system'

interface UiState {
  // State
  theme: Theme
  sidebarOpen: boolean

  // Actions
  setTheme: (theme: Theme) => void
  toggleSidebar: () => void
  reset: () => void
}

const initialState = {
  theme: 'system' as const,
  sidebarOpen: true,
}

export const useUiStore = create<UiState>()(
  devtools(
    persist(
      immer((set) => ({
        ...initialState,

        setTheme: (theme) =>
          set((state) => {
            state.theme = theme
          }),

        toggleSidebar: () =>
          set((state) => {
            state.sidebarOpen = !state.sidebarOpen
          }),

        reset: () => set(initialState),
      })),
      {
        name: 'ui-store',
        // Only persist the theme preference
        partialize: (state) => ({ theme: state.theme }),
      }
    ),
    {
      name: 'UiStore',
    }
  )
)

// Selectors for convenience
export const useTheme = () => useUiStore((state) => state.theme)
export const useSidebarOpen = () => useUiStore((state) => state.sidebarOpen)
```

---

## 📝 **Form Handling & Validation**

Guidelines
- **Always**: Use RHF + Zod for complex forms; label inputs and expose errors accessibly.
- **Prefer**: React 19 `useActionState`/`useFormStatus` for simple forms.
- **Never**: Inline HTML without sanitization; missing `aria-*` for errors.

### **1. React Hook Form Integration**

```typescript
// lib/validations/auth.ts - Zod schemas
import { z } from 'zod'

export const loginSchema = z.object({
  email: z.string().email('Invalid email address'),
  password: z.string().min(8, 'Password must be at least 8 characters'),
  remember: z.boolean().optional(),
})

export const registerSchema = z.object({
  name: z.string().min(2, 'Name must be at least 2 characters'),
  email: z.string().email('Invalid email address'),
  password: z.string()
    .min(8, 'Password must be at least 8 characters')
    .regex(/[A-Z]/, 'Password must contain at least one uppercase letter')
    .regex(/[a-z]/, 'Password must contain at least one lowercase letter')
    .regex(/[0-9]/, 'Password must contain at least one number'),
  confirmPassword: z.string(),
}).refine((data) => data.password === data.confirmPassword, {
  message: "Passwords don't match",
  path: ['confirmPassword'],
})

export type LoginFormData = z.infer<typeof loginSchema>
export type RegisterFormData = z.infer<typeof registerSchema>
```

### **2. Advanced Form Component**

```typescript
// components/features/auth/LoginForm.tsx
import { useState } from 'react'
import { useNavigate } from '@tanstack/react-router'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { loginSchema, type LoginFormData } from '@/lib/validations/auth'
import { useAuth } from '@/hooks/useAuth'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Checkbox } from '@/components/ui/checkbox'
import { Alert } from '@/components/ui/alert'

interface LoginFormProps {
  redirectTo?: string
  className?: string
}

export function LoginForm({ redirectTo = '/dashboard', className }: LoginFormProps) {
  const [isLoading, setIsLoading] = useState(false)
  const navigate = useNavigate()
  const { login } = useAuth()

  const {
    register,
    handleSubmit,
    formState: { errors },
    setError,
  } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: '',
      password: '',
      remember: false,
    },
  })

  const onSubmit = async (data: LoginFormData) => {
    setIsLoading(true)
    try {
      await login(data)
      navigate({ to: redirectTo })
    } catch (error) {
      if (error.response?.status === 401) {
        setError('root', {
          type: 'manual',
          message: 'Invalid email or password'
        })
      } else {
        setError('root', {
          type: 'manual',
          message: 'An unexpected error occurred. Please try again.'
        })
      }
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className={className}>
      {errors.root && (
        <Alert variant="destructive" className="mb-4">
          {errors.root.message}
        </Alert>
      )}

      <div className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="email">Email</Label>
          <Input
            id="email"
            type="email"
            placeholder="you@example.com"
            {...register('email')}
            aria-invalid={errors.email ? 'true' : 'false'}
            aria-describedby={errors.email ? 'email-error' : undefined}
          />
          {errors.email && (
            <p id="email-error" className="text-sm text-destructive">
              {errors.email.message}
            </p>
          )}
        </div>

        <div className="space-y-2">
          <Label htmlFor="password">Password</Label>
          <Input
            id="password"
            type="password"
            {...register('password')}
            aria-invalid={errors.password ? 'true' : 'false'}
            aria-describedby={errors.password ? 'password-error' : undefined}
          />
          {errors.password && (
            <p id="password-error" className="text-sm text-destructive">
              {errors.password.message}
            </p>
          )}
        </div>

        <div className="flex items-center space-x-2">
          <Checkbox id="remember" {...register('remember')} />
          <Label htmlFor="remember" className="text-sm font-normal">
            Remember me
          </Label>
        </div>
      </div>

      <Button
        type="submit"
        className="w-full mt-6"
        loading={isLoading}
        disabled={isLoading}
      >
        Sign In
      </Button>
    </form>
  )
}
```

### **3. React 19 Form Actions**

- **Function actions for forms**: In React 19, forms can submit directly to functions (`action`/`formAction`). Prefer this over ad-hoc loading state and manual `onSubmit` handlers for simple forms.
- **`useActionState`**: Co-locate async action state with the form. It manages pending, data, and error states.
- **Server/client parity**: Actions work well in server frameworks and client-only apps. Align with the routing layer you use.

```tsx
import { useActionState } from 'react'
import { useFormStatus } from 'react-dom'

interface LoginState { error?: string | null }

async function loginAction(prevState: LoginState, formData: FormData): Promise<LoginState> {
  const email = String(formData.get('email') || '')
  const password = String(formData.get('password') || '')
  try {
    // call your API here
    return { error: null }
  } catch (e: any) {
    return { error: e?.message ?? 'Login failed' }
  }
}

export function LoginFormR19() {
  const [state, formAction] = useActionState<LoginState, FormData>(loginAction, { error: null })
  const { pending } = useFormStatus()

  return (
    <form action={formAction} className="space-y-4">
      {state.error ? <p role="alert" className="text-sm text-destructive">{state.error}</p> : null}
      <input name="email" type="email" placeholder="you@example.com" className="input" />
      <input name="password" type="password" className="input" />
      <button type="submit" disabled={pending} aria-busy={pending} className="btn">Sign in</button>
    </form>
  )
}
```

---

## 🎨 **Styling Architecture (Tailwind CSS)**

Guidelines
- **Always**: Tailwind v4 with tokens in `@theme`; keep layers organized.
- **Prefer**: Tailwind-only components; minimal shadcn copy-in; avoid heavy JS.
- **Never**: Legacy Tailwind configs or global Radix providers by default.

### **1. Tailwind Configuration**

#### Tailwind CSS v4 (default, Vite + TanStack Router/Start)

Tailwind v4 is the standard for this project. Do not introduce legacy v3 patterns. Key differences and setup:

- High-performance Oxide engine with much faster full and incremental builds
- CSS-first configuration: no `tailwind.config.js` required; configure via CSS `@theme`
- Modern CSS features: `@layer`, `@property`, `color-mix()` and native custom properties
- Automatic content detection: no manual `content` globs
- Zero-config install path with a dedicated PostCSS plugin

We standardize on TanStack Router (and TanStack Start where necessary) with Vite, so our Tailwind `content` paths should be aligned with the `src` directory structure these tools use.

Installation

```bash
bun add -d tailwindcss @tailwindcss/postcss
```

PostCSS configuration

```javascript
// postcss.config.js
module.exports = {
  plugins: {
    '@tailwindcss/postcss': {},
  },
}
```

Global CSS

```css
/* app/globals.css */
@import 'tailwindcss';

@theme {
  /* Design tokens */
  --radius: 0.5rem;
  --color-background: hsl(0 0% 100%);
  --color-foreground: hsl(222.2 84% 4.9%);
  --color-primary: hsl(222.2 47.4% 11.2%);
  --color-primary-foreground: hsl(210 40% 98%);
}

/* Optional: organize layers explicitly */
@layer base, components, utilities;

/* Register custom properties for smoother animations */
@property --tw-gradient-from {
  syntax: '<color>';
  inherits: false;
  initial-value: #0000;
}

/* Example of modern color manipulation */
.bg-primary-50 {
  background-color: color-mix(in oklab, var(--color-primary) 50%, white);
}
```

Guidance

- Automatic content detection makes `content` globs unnecessary in v4.
- Prefer native utilities and CSS keyframes; ensure any plugins used are v4-compatible. If you previously relied on `tailwindcss-animate`, either upgrade it for v4 or migrate keyframes locally in CSS.
- Centralize design tokens in `@theme` and consume them via CSS variables (e.g., `bg-[--color-background]`).
- Use a `class` or `data-theme` strategy for dark mode. Leverage cascade layers to contain overrides.
We standardize on TanStack Router (and TanStack Start where necessary) with Vite, so our Tailwind `content` paths should be aligned with the `src` directory structure these tools use.

> Default stance: keep Tailwind lean. Avoid extra plugins unless they provide clear, measured value.



### **2. UI Library Strategy (shadcn/ui, minimal dependencies)**

- Strict Tailwind-first: Build components with Tailwind utilities, transitions, keyframes, and native elements before adding any library JS. This maximizes Core Web Vitals and Google PageSpeed Insights scores by minimizing unused JavaScript.
- Tailwind-only components folder: Create `components/tailwind-only/` for dependency-free components safe for above-the-fold usage. These should avoid any external JS to keep initial load minimal and enable predictable tree-shaking.
- Use shadcn/ui as copy-in styles/components when needed, but prefer removing unused pieces and keeping dependencies minimal.
- Avoid Radix by default: Only add Radix primitives for truly complex, accessibility-heavy patterns (e.g., Dialog, Menu, roving tabindex) where native elements plus Tailwind aren't sufficient.
- Load-on-demand: If Radix is absolutely necessary, import it only in the specific component that needs it. Do not add as a global dependency or broad provider; keep its footprint route- or component-scoped to avoid impacting above-the-fold JS.
- Animation policy: Prefer Tailwind v4 keyframes and transitions over external animation libraries. Reserve heavy animation libs for rare, specialized use-cases requiring sequencing or physics.
- Dependency audits: Avoid entire icon or component libraries when a subset or local components suffice; prefer tree-shakeable imports.

### **3. Component Variant Patterns**

```typescript
// lib/utils.ts - Utility functions with class-variance-authority
import { type ClassValue, clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

// components/ui/alert.tsx - Example component with variants
import { cva, type VariantProps } from 'class-variance-authority'
import { cn } from '@/lib/utils'

const alertVariants = cva(
  'relative w-full rounded-lg border p-4 [&>svg~*]:pl-7 [&>svg+div]:translate-y-[-3px] [&>svg]:absolute [&>svg]:left-4 [&>svg]:top-4 [&>svg]:text-foreground',
  {
    variants: {
      variant: {
        default: 'bg-background text-foreground',
        destructive:
          'border-destructive/50 text-destructive dark:border-destructive [&>svg]:text-destructive',
        success:
          'border-green-500/50 text-green-600 dark:border-green-500 [&>svg]:text-green-600',
        warning:
          'border-yellow-500/50 text-yellow-600 dark:border-yellow-500 [&>svg]:text-yellow-600',
      },
    },
    defaultVariants: {
      variant: 'default',
    },
  }
)

export interface AlertProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof alertVariants> {}

export function Alert({ className, variant, ...props }: AlertProps) {
  return (
    <div
      role="alert"
      className={cn(alertVariants({ variant }), className)}
      {...props}
    />
  )
}
```

---

## ⚡ **Performance Optimization**

Guidelines
- **Always**: Measure with Lighthouse/PageSpeed and React Profiler; keep budgets.
- **Prefer**: Code splitting and lazy loading; image optimization via `<picture>`.
- **Never**: Premature over-memoization; large unmeasured dependencies.

> Policy (React 19): Enable the React Compiler by default to reduce unnecessary re-renders. Measure first, optimize second. Use Core Web Vitals (LCP, INP, CLS) via Lighthouse/PageSpeed Insights for primary performance signals. For targeted diagnostics, use the React DevTools Profiler. The Compiler does not replace profiling tools; it reduces the need for manual memoization. Optionally use React Scan during development to visualize frequent re-renders. Add manual `React.memo`/`useMemo`/`useCallback` only when measurements show remaining gaps after enabling the Compiler.

### **1. Code Splitting & Lazy Loading**

```typescript
// Example: dynamic import in a route component
import { lazy, Suspense } from 'react'
import { DashboardSkeleton } from '@/components/skeletons/DashboardSkeleton'

// Lazy load heavy components
const DashboardCharts = lazy(() => import('@/components/features/dashboard/DashboardCharts'))
const DataTable = lazy(() => import('@/components/features/dashboard/DataTable'))

export default function DashboardPage() {
  return (
    <div className="container">
      <h1>Dashboard</h1>

      <Suspense fallback={<DashboardSkeleton />}>
        <DashboardCharts />
      </Suspense>

      <Suspense fallback={<div>Loading table...</div>}>
        <DataTable />
      </Suspense>
    </div>
  )
}

// Route-level code splitting happens per-route in TanStack Router via lazy() + file-splitting with Vite
```

### **2. Memoization Patterns**

> Prefer enabling the React Compiler (Vite plugin) to optimize re-rendering before adding manual memoization. Measure first (Lighthouse/PageSpeed Insights for CWV; React DevTools Profiler for local traces). Add `React.memo`/`useMemo`/`useCallback` only when profiling shows meaningful wins or when compiler escapes are required.

```ts
// vite.config.ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [
    react({
      // Enable the React Compiler where supported
      // Keep this pinned and audited in CI; use escapes sparingly and document them
      babel: {
        plugins: ['babel-plugin-react-compiler'],
      },
    }),
  ],
})
```

```typescript
// components/features/products/ProductList.tsx
import { memo, useMemo, useCallback } from 'react'
import { Product } from '@/types'

interface ProductListProps {
  products: Product[]
  onProductClick: (id: string) => void
}

// Memoize expensive computations
export function ProductList({ products, onProductClick }: ProductListProps) {
  const sortedProducts = useMemo(
    () => products.sort((a, b) => b.createdAt - a.createdAt),
    [products]
  )

  const handleClick = useCallback(
    (id: string) => {
      onProductClick(id)
    },
    [onProductClick]
  )

  return (
    <div className="grid grid-cols-3 gap-4">
      {sortedProducts.map((product) => (
        <MemoizedProductCard
          key={product.id}
          product={product}
          onClick={handleClick}
        />
      ))}
    </div>
  )
}

// Memoize components that receive objects/arrays as props (only if profiling warrants it or compiler isn't handling it)
const MemoizedProductCard = memo(
  ({ product, onClick }: { product: Product; onClick: (id: string) => void }) => {
    return (
      <div
        className="p-4 border rounded cursor-pointer"
        onClick={() => onClick(product.id)}
      >
        <h3>{product.name}</h3>
        <p>{product.price}</p>
      </div>
    )
  },
  (prevProps, nextProps) => {
    // Custom comparison function
    return (
      prevProps.product.id === nextProps.product.id &&
      prevProps.product.updatedAt === nextProps.product.updatedAt
    )
  }
)

MemoizedProductCard.displayName = 'MemoizedProductCard'
```

### **3. Image Optimization**

Policy

- Prefer modern formats: serve AVIF when supported, else WebP, with JPEG/PNG as a final fallback for compatibility.
- Ship responsive images: export multiple widths (for example 320/640/960/1280/1920px) and use `srcset` + `sizes` so the browser downloads the smallest appropriate asset per viewport/DPR.
- Prevent layout shift: specify `width`/`height` (or reserve aspect-ratio space via CSS) on all images to avoid CLS.
- Load smartly: use `loading="lazy"` and `decoding="async"` for non-critical images; for a single above‑the‑fold hero, consider `fetchpriority="high"` and an HTML `<link rel="preload">` with `imagesrcset`/`imagesizes`.
- Delivery strategy: prefer a CDN that performs format negotiation and on-the-fly resizing (e.g., Cloudflare Images, ImageKit, imgix). If self-hosting, pre-generate formats/sizes at upload time and serve with long cache headers and hashed filenames.
- Use `<picture>` to offer format fallbacks (AVIF/WebP → JPEG/PNG). Use SVG for icons/illustrations.
- Note: Next.js `<Image>` is not applicable here; in Vite/TanStack projects we rely on native `<img>`/`<picture>` and a CDN or pre-generated variants.

Example with `<picture>` and responsive `srcset`/`sizes`

```tsx
// components/common/ResponsiveImage.tsx
interface ResponsiveImageProps {
  baseName: string // e.g., 'hero-bg' (without extension)
  alt: string
  widths?: number[] // e.g., [480, 768, 1024, 1440, 1920]
  className?: string
  sizes?: string // e.g., '(max-width: 768px) 100vw, 80vw'
  fetchPriority?: 'high' | 'low' | 'auto'
}

export function ResponsiveImage({
  baseName,
  alt,
  widths = [480, 768, 1024, 1440, 1920],
  className,
  sizes = '(max-width: 768px) 100vw, 80vw',
  fetchPriority = 'auto',
}: ResponsiveImageProps) {
  const avifSrcSet = widths.map((w) => `/images/${baseName}-${w}.avif ${w}w`).join(', ')
  const webpSrcSet = widths.map((w) => `/images/${baseName}-${w}.webp ${w}w`).join(', ')
  const jpgSrcSet = widths.map((w) => `/images/${baseName}-${w}.jpg ${w}w`).join(', ')

  return (
    <picture>
      <source type="image/avif" srcSet={avifSrcSet} sizes={sizes} />
      <source type="image/webp" srcSet={webpSrcSet} sizes={sizes} />
      <img
        className={className}
        src={`/images/${baseName}-1024.jpg`}
        srcSet={jpgSrcSet}
        sizes={sizes}
        alt={alt}
        loading="lazy"
        decoding="async"
        fetchPriority={fetchPriority}
        width={1024}
        height={576}
      />
    </picture>
  )
}
```

Optional preload for a single above‑the‑fold hero image (HTML in your root template)

```html
<link
  rel="preload"
  as="image"
  href="/images/hero-bg-1440.avif"
  imagesrcset="/images/hero-bg-768.avif 768w, /images/hero-bg-1440.avif 1440w, /images/hero-bg-1920.avif 1920w"
  imagesizes="(max-width: 768px) 100vw, 80vw"
  fetchpriority="high"
/>
```

```typescript
// components/common/OptimizedImage.tsx
// Use a standard <img> with light enhancements; Next.js Image is not applicable
import { useState } from 'react'
import { cn } from '@/lib/utils'

interface OptimizedImageProps {
  src: string
  alt: string
  width?: number | string
  height?: number | string
  className?: string
  objectFit?: 'contain' | 'cover' | 'fill' | 'none' | 'scale-down'
  loading?: 'eager' | 'lazy'
  decoding?: 'auto' | 'sync' | 'async'
  sizes?: string
  srcSet?: string
}

export function OptimizedImage({
  src,
  alt,
  width,
  height,
  className,
  objectFit = 'cover',
  loading = 'lazy',
  decoding = 'async',
  sizes,
  srcSet,
}: OptimizedImageProps) {
  const [isLoading, setIsLoading] = useState(true)

  return (
    <div className={cn('overflow-hidden', className)}>
      <img
        src={src}
        alt={alt}
        width={width}
        height={height}
        loading={loading}
        decoding={decoding}
        sizes={sizes}
        srcSet={srcSet}
        onLoad={() => setIsLoading(false)}
        className={cn(
          'duration-700 ease-in-out w-full h-full',
          isLoading ? 'scale-110 blur-2xl grayscale' : 'scale-100 blur-0 grayscale-0'
        )}
        style={{ objectFit }}
      />
    </div>
  )
}

// Usage with responsive images
export function HeroSection() {
  return (
    <section className="relative h-[600px]">
      <OptimizedImage
        src="/images/hero-bg.jpg"
        alt="Hero background"
        sizes="100vw"
        className="absolute inset-0"
        objectFit="cover"
      />
    </section>
  )
}
```


### **4. Caching & Edge Functions**

- Prefer caching at multiple layers where appropriate:
  - Browser and CDN: set `Cache-Control`, `ETag`, and consider `stale-while-revalidate` for static assets and API responses that tolerate brief staleness. Use long `max-age` + `immutable` for hashed asset filenames.
  - API responses: coordinate with the backend to emit caching headers for public data. See backend guidance in `backend/docs/FASTAPI_PRINCIPLES.md` (API Layer Architecture → server-first fetching and HTTP caching).
  - Edge: when deploying behind a CDN/edge network, consider lightweight edge functions (e.g., cache key normalization, header-based variations) for hot paths. Keep logic minimal and observable.
- Align client prefetch with caching: use route/component-level prefetch hints and avoid double-fetching when TanStack Query cache already has fresh data.

### **5. Measuring & Auditing Performance**

- **Lighthouse/PageSpeed (primary):** Prioritize Core Web Vitals (FCP, LCP, CLS, INP) using Lighthouse and PageSpeed Insights. Treat regressions as bugs; track scores per PR for key routes.
- **React DevTools Profiler (targeted):** Still relevant in React 19. Use it to identify expensive renders or frequent re-renders; pair insights with dependency pruning or targeted memoization when the Compiler is insufficient.
- **React Scan (optional):** During development, consider React Scan to visualize re-renders. It complements, not replaces, Core Web Vitals and the Profiler.
- **Budgeting:** Keep a simple performance budget (JS total, largest route bundle, LCP/INP targets). Fail CI or at least warn when budgets are exceeded.

### **6. Font Loading Strategy (System-first)**

- **Default to system fonts** for baseline speed and zero font-download blocking:

```css
/* styles/globals.css */
:root {
  --font-sans: system-ui, -apple-system, Segoe UI, Roboto, Ubuntu, Cantarell,
               Noto Sans, Helvetica Neue, Arial, "Apple Color Emoji",
               "Segoe UI Emoji", "Segoe UI Symbol", sans-serif;
}

body { font-family: var(--font-sans); }
```

- If custom fonts are required, add them deliberately:
  - Self-host WOFF2 only; subset and limit weights/styles.
  - Use `font-display: swap` and preconnect/preload thoughtfully.
  - Measure the impact in Lighthouse before/after adding fonts.

### **7. Guardrails & When to Optimize**

- **Lazy loading:** Keep route- and component-level lazy loading as the default pattern so the app scales gracefully as it grows. Revisit chunk boundaries when bundles evolve.
- **TanStack + Vite context:** There's no Next.js image/font pipeline here. Be explicit: use CDNs for images when helpful, rely on system fonts by default, and audit with Lighthouse.
- **Memoization revisit:** Only keep memoization where profiler shows a benefit; remove stale `memo`/`useMemo` if it no longer improves render cost.

---

## 🛡️ **Error Handling & Observability**

Guidelines
- **Always**: Use error boundaries with user-friendly fallbacks and structured logs.
- **Prefer**: Beacon/keepalive logging to backend; track CWV via RUM.
- **Never**: Swallow errors silently or ship noisy logs to users.

A resilient application requires a robust strategy for handling errors and observing system behavior. This section outlines our approach to error boundaries, API error management, and our custom, privacy-first observability stack.

### **1. Error Boundaries**

```typescript
// components/common/ErrorBoundary.tsx
// Note: React 19 supports function-based error boundaries experimentally, but class boundaries remain the stable API.
// We use a class component here for reliability across environments until function boundaries are broadly stable.
import React, { Component, ErrorInfo, ReactNode } from 'react'
import { Button } from '@/components/ui/button'
import { AlertTriangle } from 'lucide-react'

interface Props {
  children: ReactNode
  fallback?: ReactNode
}

interface State {
  hasError: boolean
  error: Error | null
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
    error: null,
  }

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error }
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('Uncaught error:', error, errorInfo)

    // Send to a custom error logging backend. This replaces third-party services.
    if (typeof window !== 'undefined' && window.logger) {
      window.logger.error(error, {
        contexts: {
          react: {
            componentStack: errorInfo.componentStack,
          },
        },
      })
    }
  }

  public render() {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback
      }

      return (
        <div className="flex flex-col items-center justify-center min-h-[400px] p-4">
          <AlertTriangle className="h-12 w-12 text-destructive mb-4" />
          <h2 className="text-xl font-semibold mb-2">Something went wrong</h2>
          <p className="text-muted-foreground text-center mb-4">
            We're sorry for the inconvenience. Please try refreshing the page.
          </p>
          <Button
            onClick={() => {
              this.setState({ hasError: false, error: null })
              window.location.reload()
            }}
          >
            Refresh Page
          </Button>
        </div>
      )
    }

    return this.props.children
  }
}

// Usage in layout
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <ErrorBoundary>
          {children}
        </ErrorBoundary>
      </body>
    </html>
  )
}
```

### **2. API Error Handling**

Our API client and error handling hooks are designed to work with a structured error format, including a trace ID for end-to-end request tracking.

```typescript
// lib/api/client.ts - Unified fetch-based API Client (Updated)
import { env } from '@/lib/env'
import { ApiError, handleApiError } from '@/lib/errors'

// Extend the RequestInit type to include a custom 'auth' property
interface CustomRequestInit extends RequestInit {
  auth?: boolean
}

async function api<T>(
  endpoint: string,
  options: CustomRequestInit = {}
): Promise<T> {
  const { auth = true, ...fetchOptions } = options

  const headers = new Headers(fetchOptions.headers || {})
  headers.set('Content-Type', 'application/json')

  // Note: Auth logic depends on your implementation.
  // For cookieless JWT, rely on Authorization header (no cookies needed).
  if (auth) {
    // Example: headers.set('Authorization', `Bearer ${getToken()}`)
  }

  try {
    const response = await fetch(`${env.VITE_API_URL}${endpoint}`, {
      ...fetchOptions,
      headers,
    })

    // Extract trace ID for observability
    const traceId = response.headers.get('X-Request-ID') || 'N/A'

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      throw new ApiError(
        errorData.message || `HTTP error! Status: ${response.status}`,
        response.status,
        traceId,
        errorData.code,
        errorData.details
      )
    }

    // Handle cases where the response is empty (e.g., 204 No Content)
    if (response.status === 204) {
      return null as T
    }

    return (await response.json()) as T
  } catch (error) {
    throw handleApiError(error)
  }
}

export const apiClient = {
  get: <T>(endpoint: string, options?: CustomRequestInit) =>
    api<T>(endpoint, { ...options, method: 'GET' }),
  post: <T>(endpoint:string, body: any, options?: CustomRequestInit) =>
    api<T>(endpoint, { ...options, method: 'POST', body: JSON.stringify(body) }),
  put: <T>(endpoint: string, body: any, options?: CustomRequestInit) =>
    api<T>(endpoint, { ...options, method: 'PUT', body: JSON.stringify(body) }),
  patch: <T>(endpoint: string, body: any, options?: CustomRequestInit) =>
    api<T>(endpoint, { ...options, method: 'PATCH', body: JSON.stringify(body) }),
  delete: <T>(endpoint: string, options?: CustomRequestInit) =>
    api<T>(endpoint, { ...options, method: 'DELETE' }),
}

// lib/api/endpoints.ts - Type-safe API endpoints
export const apiEndpoints = {
  auth: {
    login: '/auth/login',
    logout: '/auth/logout',
    refresh: '/auth/refresh',
    profile: '/auth/profile',
  },
  users: {
    list: '/users',
    get: (id: string) => `/users/${id}`,
    update: (id: string) => `/users/${id}`,
    delete: (id: string) => `/users/${id}`,
  },
  products: {
    list: '/products',
    get: (id: string) => `/products/${id}`,
    create: '/products',
    update: (id: string) => `/products/${id}`,
  },
} as const
```

### **3. Structured Logging & Custom Telemetry**

We implement a lightweight, custom solution for structured logging and telemetry, sending data to our own FastAPI backend. This avoids reliance on third-party services and gives us full control over data.

#### **Core Logger Utility**
A centralized logger utility ensures all logs are consistent, structured, and can be easily sent to our backend.

```typescript
// lib/logger.ts
type LogLevel = 'info' | 'warn' | 'error' | 'debug'

interface LogPayload {
  message: string
  level: LogLevel
  timestamp: string
  context?: Record<string, unknown>
  tags?: string[]
}

const sendLog = (payload: LogPayload) => {
  // Use a low-priority Beacon request if available, otherwise fetch
  const body = JSON.stringify(payload)
  if (navigator.sendBeacon) {
    navigator.sendBeacon('/api/v1/log', body)
  } else {
    fetch('/api/v1/log', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body,
      keepalive: true, // Important for requests during page unload
    })
  }
}

const createLogger = (defaultContext: Record<string, unknown> = {}) => ({
  log: (level: LogLevel, message: string, context: Record<string, unknown> = {}) => {
    const payload: LogPayload = {
      level,
      message,
      timestamp: new Date().toISOString(),
      context: { ...defaultContext, ...context },
    }
    console[level](message, payload.context)
    sendLog(payload)
  },
  info: (message: string, context?: Record<string, unknown>) =>
    createLogger().log('info', message, context),
  warn: (message: string, context?: Record<string, unknown>) =>
    createLogger().log('warn', message, context),
  error: (error: Error, context: Record<string, unknown> = {}) => {
    const payload: LogPayload = {
      level: 'error',
      message: error.message,
      timestamp: new Date().toISOString(),
      context: {
        ...defaultContext,
        ...context,
        stack: error.stack,
        name: error.name,
      },
    }
    console.error(error, payload.context)
    sendLog(payload)
  },
})

// Global logger instance for use in error boundaries, etc.
if (typeof window !== 'undefined') {
  window.logger = createLogger()
}
```

#### **Backend Integration**
- **Endpoint**: The FastAPI backend exposes an endpoint (e.g., `/api/v1/log`).
- **Processing**: Logs are received and pushed to a message bus (e.g., ARQ) for asynchronous processing. This prevents the logging endpoint from becoming a bottleneck.
- **Storage & Viewing**: Processed logs are stored in a searchable format and can be viewed through a custom admin panel (e.g., Starlette-Admin).

### **4. Real User Monitoring (RUM)**

We go beyond synthetic tests like Lighthouse by implementing our own RUM to track the actual performance experienced by users.

- **Core Web Vitals**: We use the `web-vitals` library to track LCP, INP, and CLS and send these metrics to our backend.
- **Custom Metrics**: We also track navigation timings, resource load times, and other performance indicators using the Performance API.

### **5. Platform vs. User Analytics**

A clear distinction is maintained between these two concepts:
- **Platform Observability (this section)**: Focuses on the health of the system: errors, logs, and performance metrics (RUM). This data is for developers to ensure the application is reliable and fast.
- **User Analytics**: Focuses on user behavior: page views, feature usage, conversion funnels. This will be handled by a separate, privacy-first, cookie-less analytics system built in-house, and is outside the scope of this observability guidance.

### **6. Error Taxonomy & Traceability**

To ensure effective debugging, we use a consistent error structure and a mechanism for tracing requests across services.

- **Error Schema**: All API errors should conform to a predictable schema:
  - `message`: A human-readable error message.
  - `statusCode`: The HTTP status code.
  - `code` (optional): An application-specific error code (e.g., `invalid_credentials`, `item_out_of_stock`).
  - `details` (optional): A structured object with more context about the error.
  - `traceId`: A unique identifier for the request, crucial for end-to-end tracing.

- **Request Tracing**:
  - The backend (or an upstream proxy/gateway) is responsible for generating a unique request identifier (e.g., via `X-Request-ID` header) for every incoming request.
  - The frontend API client must read this header from every response and include the `traceId` in any logs or errors related to that request.
  - This allows developers to correlate a specific frontend error with its corresponding backend logs, providing a complete picture of the entire request lifecycle.

---

## 🧪 **Testing Architecture**

### **1. Testing Strategy**

```
Testing Pyramid:
    🏔️ E2E Tests (Playwright)
      - Critical user journeys
      - Cross-browser compatibility
      - 10-20% of tests

  🧱 Integration Tests (React Testing Library + MSW)
    - Component interactions
    - API mocking
    - 30-40% of tests

🏗️ Unit Tests (Vitest + React Testing Library)
  - Pure functions
  - Individual components
  - Custom hooks
  - 40-50% of tests
```

### **2. Component Testing Patterns**

```typescript
// __tests__/setup.ts
import '@testing-library/jest-dom'
import { cleanup } from '@testing-library/react'
import { afterEach } from 'vitest'

// Cleanup after each test
afterEach(() => {
  cleanup()
})

// Example: Mock navigation utilities as needed for TanStack Router tests

// __tests__/utils/render.tsx - Custom render with providers
import { ReactElement } from 'react'
import { render, RenderOptions } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'

const createTestQueryClient = () =>
  new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
        gcTime: 0,
      },
    },
  })

const AllTheProviders = ({ children }: { children: React.ReactNode }) => {
  const testQueryClient = createTestQueryClient()

  return (
    <QueryClientProvider client={testQueryClient}>
      {children}
    </QueryClientProvider>
  )
}

const customRender = (
  ui: ReactElement,
  options?: Omit<RenderOptions, 'wrapper'>,
) => render(ui, { wrapper: AllTheProviders, ...options })

export * from '@testing-library/react'
export { customRender as render }
```

```typescript
// components/features/products/__tests__/ProductCard.test.tsx
import { render, screen, fireEvent } from '@/__tests__/utils/render'
import { vi } from 'vitest'
import { ProductCard } from '../ProductCard'
import { mockProduct } from '@/__tests__/fixtures/products'

describe('ProductCard', () => {
  it('renders product information correctly', () => {
    render(<ProductCard product={mockProduct} />)

    expect(screen.getByText(mockProduct.name)).toBeInTheDocument()
    expect(screen.getByText(`$${mockProduct.price}`)).toBeInTheDocument()
    expect(screen.getByAltText(mockProduct.name)).toHaveAttribute('src', mockProduct.image)
  })

  it('calls onClick when clicked', () => {
    const handleClick = vi.fn()
    render(<ProductCard product={mockProduct} onClick={handleClick} />)

    fireEvent.click(screen.getByRole('article'))
    expect(handleClick).toHaveBeenCalledWith(mockProduct.id)
  })

  it('shows loading skeleton when loading', () => {
    render(<ProductCard product={mockProduct} isLoading />)

    expect(screen.getByTestId('product-skeleton')).toBeInTheDocument()
    expect(screen.queryByText(mockProduct.name)).not.toBeInTheDocument()
  })

  it('applies sale styles when product is on sale', () => {
    const saleProduct = { ...mockProduct, onSale: true, salePrice: 19.99 }
    render(<ProductCard product={saleProduct} />)

    expect(screen.getByText('SALE')).toBeInTheDocument()
    expect(screen.getByText(`$${mockProduct.price}`)).toHaveClass('line-through')
    expect(screen.getByText(`$${saleProduct.salePrice}`)).toBeInTheDocument()
  })
})
```

### **3. E2E Testing with Playwright**

```typescript
// e2e/auth.spec.ts
import { test, expect } from '@playwright/test'

test.describe('Authentication Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/auth/login')
  })

  test('should login successfully with valid credentials', async ({ page }) => {
    // Fill in login form
    await page.fill('input[name="email"]', 'test@example.com')
    await page.fill('input[name="password"]', 'password123')

    // Submit form
    await page.click('button[type="submit"]')

    // Wait for navigation
    await page.waitForURL('/dashboard')

    // Verify user is logged in
    await expect(page.locator('text=Welcome back')).toBeVisible()
  })

  test('should show error with invalid credentials', async ({ page }) => {
    await page.fill('input[name="email"]', 'wrong@example.com')
    await page.fill('input[name="password"]', 'wrongpassword')
    await page.click('button[type="submit"]')

    // Verify error message
    await expect(page.locator('role=alert')).toContainText('Invalid email or password')
  })

  test('should redirect to requested page after login', async ({ page }) => {
    // Try to access protected page
    await page.goto('/dashboard/settings')

    // Should redirect to login
    await expect(page).toHaveURL('/auth/login?redirectTo=%2Fdashboard%2Fsettings')

    // Login
    await page.fill('input[name="email"]', 'test@example.com')
    await page.fill('input[name="password"]', 'password123')
    await page.click('button[type="submit"]')

    // Should redirect back to originally requested page
    await expect(page).toHaveURL('/dashboard/settings')
  })
})
```

### **4. Vitest Configuration (Vite projects)**

```ts
// vitest.config.ts
import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    setupFiles: ['./__tests__/setup.ts'],
    css: true,
  },
})
```

### **5. Mocking API with MSW (Integration tests)**

```ts
// __tests__/msw/handlers.ts
import { http, HttpResponse } from 'msw'

export const handlers = [
  http.get('/api/v1/products', () =>
    HttpResponse.json([{ id: '1', name: 'Product A' }])
  ),
]

// __tests__/msw/server.ts
import { setupServer } from 'msw/node'
import { handlers } from './handlers'
export const server = setupServer(...handlers)

// __tests__/setup.ts (extend)
import { beforeAll, afterAll, afterEach } from 'vitest'
import { server } from './msw/server'

beforeAll(() => server.listen({ onUnhandledRequest: 'error' }))
afterEach(() => server.resetHandlers())
afterAll(() => server.close())
```

Guidelines:
- Use MSW in unit/integration tests to mock at the network boundary. Do not mock fetch/axios directly unless necessary.
- Prefer E2E tests against a real or stub backend; avoid MSW in E2E.

### **6. Testing Policy and Guardrails**

Rationale: We generate significant code using LLMs/AI IDEs. To catch regressions early, we aim for higher-than-average test depth and run comprehensive checks in pre-commit. Slower local runs are acceptable to ensure quality.

Policy:
- Priorities: user-critical flows first, then feature-level integration, then unit logic.
- Targets: integration-heavy focus; aim for 75–85% coverage overall; do not chase 100% when diminishing returns.
- Pre-commit: run ESLint, TypeScript (noEmit), Vitest (unit/integration), and Playwright smoke (optional/local toggle) before code reaches any branch.
- LLM rule: when adding/changing features, update or add tests in the same edit. Broken tests must be fixed with the feature change.

Scope per level:
- Unit (Vitest): pure functions, hooks with minimal IO. Fast and isolated.
- Integration (RTL + MSW): components/pages rendering with data fetching and providers. Primary safety net.
- E2E (Playwright): 3–8 high-value flows (auth, purchase, settings save, search) and one smoke suite per feature area.

### **7. Storybook (optional)**

- Consider using Storybook to develop and interactively test isolated UI components. This is optional but helpful for visual regression and accessibility checks, and for collaborating on component APIs. If added, keep it lean and aligned with Tailwind v4 and our variant patterns; prefer stories colocated with components.

---

## 🔒 **Security Best Practices**

Guidelines
- **Always**: Enforce strict CSP in production; sanitize any HTML; validate inputs.
- **Prefer**: Cookieless JWT in Authorization header; short-lived access; rotate/refresh via backend.
- **Never**: Store access tokens in `localStorage`; send credentials unnecessarily.

### **1. XSS Prevention**

React automatically escapes content rendered in JSX, providing strong baseline protection against XSS. In a cookieless JWT model, XSS risk increases because injected code could exfiltrate the in‑memory access token. Keep tokens out of persistent storage, scope tokens narrowly, and when using `dangerouslySetInnerHTML`, always sanitize the HTML first.

```typescript
// lib/security/sanitize.ts
import DOMPurify from 'isomorphic-dompurify'

export function sanitizeHtml(dirty: string): string {
  return DOMPurify.sanitize(dirty, {
    ALLOWED_TAGS: ['b', 'i', 'em', 'strong', 'a', 'p', 'br'],
    ALLOWED_ATTR: ['href', 'target', 'rel'],
    FORBID_TAGS: ['script', 'style'],
    FORBID_ATTR: ['onerror', 'onload', 'onclick'],
    ALLOW_DATA_ATTR: false,
    // Ensure URLs are safe; DOMPurify blocks javascript: by default, keep it explicit
    SAFE_FOR_TEMPLATES: true,
  })
}
```

#### **Content Security Policy (CSP)**
A strong CSP is a critical defense-in-depth measure. Production environments must use a strict policy, while development can be more lenient. **These headers should be set by your web server or edge proxy (e.g., Nginx, Traefik, Netlify), not in Vite's config.**

**Development CSP (Example)**
```
Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-eval' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self' ws:;
```
- **Why `'unsafe-*'`?**: Vite's HMR and some libraries require `'unsafe-eval'` and `'unsafe-inline'` for styles/scripts in development. This is acceptable for local development only.

**Production CSP (Nonce-based - Recommended)**
A nonce-based policy is a robust way to prevent XSS by allowing only scripts with a specific, randomly generated nonce.

1.  Your server generates a unique `nonce` for each request.
2.  Your server adds this nonce to the CSP header: `script-src 'self' 'nonce-YOUR_RANDOM_NONCE' 'strict-dynamic';`
3.  Your server injects the nonce into the `<script>` tags in your `index.html`.

Example Header:
```
Content-Security-Policy: default-src 'self'; script-src 'self' 'nonce-aBcDeF12345' 'strict-dynamic'; style-src 'self' 'nonce-aBcDeF12345'; img-src 'self' data: blob:; connect-src 'self' https://api.your-backend.tld; font-src 'self'; base-uri 'self'; frame-ancestors 'none'; object-src 'none'; require-trusted-types-for 'script'; trusted-types dompurify default;
```

Optional: **Trusted Types** header enforces that dangerous sinks (like `innerHTML`) only accept sanitized content.

#### **Other Security Headers**
Always include these headers in production responses.

- **Strict-Transport-Security**: Enforces HTTPS.
  `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload`
- **X-Content-Type-Options**: Prevents MIME-sniffing.
  `X-Content-Type-Options: nosniff`
- **X-Frame-Options**: Prevents clickjacking.
  `X-Frame-Options: DENY`
- **Permissions-Policy**: Restricts powerful browser features.
  `Permissions-Policy: microphone=(), geolocation=(), camera=()`

### **2. Secure Storage**

> Never store access tokens in `localStorage` (even encrypted). Prefer in‑memory; if persistence is required, use short‑lived `sessionStorage`.

```typescript
// lib/security/storage.ts
// For non-sensitive preferences only (e.g., theme). Not for auth/session data.

export const preferenceStorage = {
  setItem(key: string, value: unknown): void {
    if (typeof window === 'undefined') return
    try {
      localStorage.setItem(key, JSON.stringify(value))
    } catch (error) {
      console.error('Failed to write preference:', error)
    }
  },

  getItem<T>(key: string): T | null {
    if (typeof window === 'undefined') return null
    try {
      const raw = localStorage.getItem(key)
      return raw ? (JSON.parse(raw) as T) : null
    } catch (error) {
      console.error('Failed to read preference:', error)
      return null
    }
  },

  removeItem(key: string): void {
    if (typeof window === 'undefined') return
    localStorage.removeItem(key)
  },

  clear(): void {
    if (typeof window === 'undefined') return
    localStorage.clear()
  },
}

// Example: theme preference
preferenceStorage.setItem('theme', 'dark')
const theme = preferenceStorage.getItem<'light' | 'dark'>('theme')
```

### **3. Authentication Patterns**

```typescript
// lib/auth/session.ts (outline)
// SPA (Router only):
// - Use OAuth2 JWT access tokens in Authorization header (cookieless)
// - Guard protected routes via loader redirects
// - Never store access tokens in localStorage; prefer in-memory (or short-lived sessionStorage)

// TanStack Start (SSR):
// - Check session server-side in middleware/server functions
// - Pass session/user to the client via SSR props/context
// - Redirect unauthenticated users before rendering

// Updated: Use OAuth2 JWT from backend. Frontend sends JWT in Authorization header for protected calls.
// No CSRF needed with header-based auth. Enforce strict CORS and XSS prevention.
```

### **4. CSRF Protection** (When it applies)

- With cookieless JWT in the Authorization header, CSRF protections are not required because browsers do not attach Authorization headers cross‑origin. Rely on strict CORS and XSS prevention.
- If you later choose cookie‑based session auth for some endpoints, re‑enable CSRF protections (synchronizer token pattern or double-submit cookie) for those cookie‑authenticated endpoints only.

---

## 9. Accessibility (a11y)

Guidelines
- **Always**: Semantic HTML; proper labels; focus management; keyboard navigability.
- **Prefer**: Native elements and Tailwind where possible; selective Radix only if needed.
- **Never**: Keyboard traps or inaccessible custom controls.

### **1. ARIA Patterns**

```typescript
// components/ui/dialog.tsx - Accessible modal
import * as React from 'react'
// If avoiding Radix for above-the-fold, prefer Tailwind + native dialog for simple cases
// For complex a11y, you may selectively use Radix in that component only
import { cn } from '@/lib/utils'
import { X } from 'lucide-react'

const Dialog = DialogPrimitive.Root
const DialogTrigger = DialogPrimitive.Trigger
const DialogPortal = DialogPrimitive.Portal
const DialogClose = DialogPrimitive.Close

const DialogOverlay = React.forwardRef<
  React.ElementRef<typeof DialogPrimitive.Overlay>,
  React.ComponentPropsWithoutRef<typeof DialogPrimitive.Overlay>
>(({ className, ...props }, ref) => (
  <DialogPrimitive.Overlay
    ref={ref}
    className={cn(
      'fixed inset-0 z-50 bg-background/80 backdrop-blur-sm data-[state=open]:animate-in data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=open]:fade-in-0',
      className
    )}
    {...props}
  />
))
DialogOverlay.displayName = DialogPrimitive.Overlay.displayName

const DialogContent = React.forwardRef<
  React.ElementRef<typeof DialogPrimitive.Content>,
  React.ComponentPropsWithoutRef<typeof DialogPrimitive.Content>
>(({ className, children, ...props }, ref) => (
  <DialogPortal>
    <DialogOverlay />
    <DialogPrimitive.Content
      ref={ref}
      className={cn(
        'fixed left-[50%] top-[50%] z-50 grid w-full max-w-lg translate-x-[-50%] translate-y-[-50%] gap-4 border bg-background p-6 shadow-lg duration-200 data-[state=open]:animate-in data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=open]:fade-in-0 data-[state=closed]:zoom-out-95 data-[state=open]:zoom-in-95 data-[state=closed]:slide-out-to-left-1/2 data-[state=closed]:slide-out-to-top-[48%] data-[state=open]:slide-in-from-left-1/2 data-[state=open]:slide-in-from-top-[48%] sm:rounded-lg',
        className
      )}
      {...props}
    >
      {children}
      <DialogPrimitive.Close className="absolute right-4 top-4 rounded-sm opacity-70 ring-offset-background transition-opacity hover:opacity-100 focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 disabled:pointer-events-none data-[state=open]:bg-accent data-[state=open]:text-muted-foreground">
        <X className="h-4 w-4" />
        <span className="sr-only">Close</span>
      </DialogPrimitive.Close>
    </DialogPrimitive.Content>
  </DialogPortal>
))
DialogContent.displayName = DialogPrimitive.Content.displayName

// components/common/SkipToContent.tsx - Skip navigation
export function SkipToContent() {
  return (
    <a
      href="#main-content"
      className="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 bg-background px-4 py-2 rounded-md z-50"
    >
      Skip to main content
    </a>
  )
}
```

### **2. Keyboard Navigation**

```typescript
// hooks/useKeyboardNavigation.ts
import { useEffect, useCallback } from 'react'

type KeyboardShortcuts = {
  [key: string]: () => void
}

export function useKeyboardShortcuts(shortcuts: KeyboardShortcuts) {
  const handleKeyDown = useCallback(
    (event: KeyboardEvent) => {
      // Build key combination string
      const keys = []
      if (event.metaKey || event.ctrlKey) keys.push('cmd')
      if (event.altKey) keys.push('alt')
      if (event.shiftKey) keys.push('shift')
      keys.push(event.key.toLowerCase())

      const combination = keys.join('+')

      if (shortcuts[combination]) {
        event.preventDefault()
        shortcuts[combination]()
      }
    },
    [shortcuts]
  )

  useEffect(() => {
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [handleKeyDown])
}

// Usage example
export function SearchDialog() {
  const [open, setOpen] = useState(false)

  useKeyboardShortcuts({
    'cmd+k': () => setOpen(true),
    'escape': () => setOpen(false),
  })

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogContent>
        <input
          type="search"
          placeholder="Search..."
          autoFocus
          aria-label="Search"
        />
      </DialogContent>
    </Dialog>
  )
}
```

### **3. Testing Accessibility**

```typescript
// __tests__/a11y/components.test.tsx
import { render } from '@testing-library/react'
import { axe, toHaveNoViolations } from 'jest-axe'
import { Button } from '@/components/ui/button'
import { LoginForm } from '@/components/features/auth/LoginForm'

expect.extend(toHaveNoViolations)

describe('Accessibility Tests', () => {
  it('Button should not have accessibility violations', async () => {
    const { container } = render(
      <Button variant="default">Click me</Button>
    )
    const results = await axe(container)
    expect(results).toHaveNoViolations()
  })

  it('LoginForm should not have accessibility violations', async () => {
    const { container } = render(<LoginForm />)
    const results = await axe(container)
    expect(results).toHaveNoViolations()
  })

  it('should have proper ARIA labels', () => {
    const { getByLabelText } = render(<LoginForm />)

    expect(getByLabelText('Email')).toBeInTheDocument()
    expect(getByLabelText('Password')).toBeInTheDocument()
  })
})

// e2e/a11y.spec.ts - Playwright accessibility tests
import { test, expect } from '@playwright/test'
import { injectAxe, checkA11y } from 'axe-playwright'

test.describe('Accessibility', () => {
  test('homepage should not have accessibility violations', async ({ page }) => {
    await page.goto('/')
    await injectAxe(page)
    await checkA11y(page)
  })

  test('forms should be keyboard navigable', async ({ page }) => {
    await page.goto('/auth/login')

    // Tab through form elements
    await page.keyboard.press('Tab')
    await expect(page.locator('input[name="email"]')).toBeFocused()

    await page.keyboard.press('Tab')
    await expect(page.locator('input[name="password"]')).toBeFocused()

    await page.keyboard.press('Tab')
    await expect(page.locator('button[type="submit"]')).toBeFocused()
  })
})
```

---

## 🌍 **Internationalization (i18n)**

Guidelines
- **Always**: Use `react-i18next` with detection; persist language in URL params.
- **Prefer**: Stable, descriptive keys; keep translations colocated and organized.
- **Never**: Hard-coded user-facing strings in components.

A robust internationalization (i18n) strategy is crucial for reaching a global audience. We standardize on `react-i18next` built on top of `i18next` for its maturity, feature set, and strong ecosystem. It integrates seamlessly with our stack.

### **1. i18n Library and Configuration**

- **Library**: `react-i18next` and `i18next`.
- **Language Detection**: Use `i18next-browser-languagedetector` to automatically detect the user's language from the URL, browser settings, or storage.
- **State Persistence**: The language state should be managed and persisted via URL parameters (`?lng=de`) as the primary method, ensuring links work universally.

#### **Setup (`lib/i18n.ts`)**

```typescript
// lib/i18n.ts
import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import LanguageDetector from 'i18next-browser-languagedetector'

// Import your translation files (or configure a backend to load them)
// For now, we'll use local JSON files.
import en from '@/locales/en/translation.json'
import de from '@/locales/de/translation.json'

export const resources = {
  en: { translation: en },
  de: { translation: de },
} as const

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources,
    fallbackLng: 'en',
    debug: import.meta.env.DEV,
    interpolation: {
      escapeValue: false, // React already protects from XSS
    },
    detection: {
      // Order of language detection
      order: ['querystring', 'navigator', 'htmlTag'],
      // Key to look for in query string
      lookupQuerystring: 'lng',
    },
  })

export default i18n
```

#### **Initialization (`main.tsx`)**
Ensure the i18n instance is imported in your application's entry point.

```tsx
// src/main.tsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import { RouterProvider, createRouter } from '@tanstack/react-router'
import { routeTree } from './routeTree.gen'
import './lib/i18n' // Import to initialize

const router = createRouter({ routeTree })
// ... declare module ...

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>,
)
```

### **2. Usage in Components**

Use the `useTranslation` hook to access translations. Keep JSON files organized by language in `src/locales/`.

```json
// src/locales/en/translation.json
{
  "welcome": "Welcome to our application!",
  "greeting": "Hello, {{name}}."
}
```

```tsx
// components/features/WelcomeMessage.tsx
import { useTranslation } from 'react-i18next'

export function WelcomeMessage({ name }: { name: string }) {
  const { t } = useTranslation()

  return (
    <div>
      <h1>{t('welcome')}</h1>
      <p>{t('greeting', { name })}</p>
    </div>
  )
}
```

### **3. Routing and Language Persistence**

The `i18next-browser-languagedetector` will handle picking up the language from the URL. To change the language, update the URL search parameters.

```tsx
// components/common/LanguageSwitcher.tsx
import { useTranslation } from 'react-i18next'
import { useNavigate } from '@tanstack/react-router'

export function LanguageSwitcher() {
  const { i18n } = useTranslation()
  const navigate = useNavigate({ from: '/' }) // Ensure a 'from' path

  const handleLanguageChange = (lng: 'en' | 'de') => {
    i18n.changeLanguage(lng)
    // This will update the 'lng' search param and trigger a re-render
    navigate({ search: (prev) => ({ ...prev, lng }) })
  }

  return (
    <nav>
      <button onClick={() => handleLanguageChange('en')} disabled={i18n.resolvedLanguage === 'en'}>
        English
      </button>
      <button onClick={() => handleLanguageChange('de')} disabled={i18n.resolvedLanguage === 'de'}>
        Deutsch
      </button>
    </nav>
  )
}
```

### **4. Backend Considerations (FastAPI)**

- **Content Negotiation**: The backend should respect the `Accept-Language` header, which browsers set automatically. This is useful for returning default localized API error messages.
- **Storing Localized Content**: For user-generated content or CMS-driven text, the database schema must support translations. A common pattern is to use a JSONB column to store translations for a given field, keyed by locale (e.g., `{"en": "Title", "de": "Titel"}`).
- **Serving Localized Content**: The API can accept an optional language parameter (e.g., `GET /api/v1/products?lang=de`) to return translated content directly. The frontend would pass the current language from `i18n.language` when making API calls.

---

## 🛠️ **Development Workflow**

Guidelines
- **Always**: TypeScript `strict` and `noEmit`; use Bun; centralize DX in `Justfile`.
- **Prefer**: Zod-validated envs; structured logs for debugging; keep diffs small.
- **Never**: Mix npm/pnpm/yarn with Bun.

### **1. TypeScript Configuration**

```json
// tsconfig.json (Vite + TanStack Router/Start)
{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["dom", "dom.iterable", "ES2022"],
    "strict": true,
    "noEmit": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "react-jsx",
    "incremental": true,
    "noUncheckedIndexedAccess": true,
    "paths": {
      "@/*": ["./*"],
      "@/components/*": ["./components/*"],
      "@/hooks/*": ["./hooks/*"],
      "@/lib/*": ["./lib/*"],
      "@/types/*": ["./types/*"],
      "@/stores/*": ["./stores/*"],
      "@/styles/*": ["./styles/*"]
    }
  },
  "include": ["**/*.ts", "**/*.tsx", "vite-env.d.ts"],
  "exclude": ["node_modules", "dist"]
}
```

Note:
- Include `vite-env.d.ts` or `vite/client` types to get Vite's ambient types. If you prefer, you can add a `src/vite-env.d.ts` with `/// <reference types="vite/client" />` and keep `include` broad.

### **2. Justfile Commands**

```make
# Justfile - Development commands
set dotenv-load := true

# Default command - show available commands
default:
    @just --list

# Install dependencies
install:
    bun install
    bunx playwright install

# Development server
dev:
    bun run dev

# Build for production
build:
    bun run build

# Start production server
start:
    bun run start

# Run all tests
test:
    bun run test
    bun run test:e2e

# Run unit/integration tests
test-unit:
    bun run test

# Run E2E tests
test-e2e:
    bunx playwright test

# Run E2E tests with UI
test-e2e-ui:
    bunx playwright test --ui

# Type checking
type-check:
    bunx tsc --noEmit

# Linting
lint:
    bun run lint

# Format code
format:
    bun run format

# Run all checks (CI simulation)
ci:
    just type-check
    just lint
    just test
    just build

# Clean generated files
clean:
    rm -rf dist
    rm -rf node_modules
    rm -rf coverage
    rm -rf playwright-report
    rm -rf test-results

# Update dependencies
update-deps:
    bunx ncu -u
    bun install

# Generate component
generate-component name:
    mkdir -p components/{{name}}
    echo "export function {{name}}() { return <div>{{name}}</div> }" > components/{{name}}/{{name}}.tsx
    echo "export { {{name}} } from './{{name}}'" > components/{{name}}/index.ts

# Analyze bundle size
analyze:
    ANALYZE=true bun run build

# Database migrations (if using Prisma)
db-migrate:
    bunx prisma migrate dev

# Database studio
db-studio:
    bunx prisma studio
```

### **3. Environment Configuration**

```bash
# frontend/.env.example (Vite)

# Application
VITE_APP_NAME='My App'
VITE_APP_URL='http://localhost:3000'

# API Configuration
VITE_API_URL='http://localhost:8000'
VITE_API_TIMEOUT='10000'

# External Services
VITE_SENTRY_DSN=''
VITE_GA_ID=''
```

```typescript
// lib/env.ts - Type-safe environment variables (Vite)
import { z } from 'zod'

const envSchema = z.object({
  VITE_APP_NAME: z.string(),
  VITE_APP_URL: z.string().url(),
  VITE_API_URL: z.string().url(),
  VITE_API_TIMEOUT: z.coerce.number().default(10000),
  VITE_SENTRY_DSN: z.string().url().optional(),
  VITE_GA_ID: z.string().optional(),
})

export const env = envSchema.parse(import.meta.env)

export const API_URL = env.VITE_API_URL
```

Recommendation:
- Keep separate env files for backend and frontend since they will likely deploy to different environments. Use `backend/.env.example` for Python (FastAPI) and `frontend/.env.example` for Vite. Avoid mixing frontend `VITE_*` with backend-only secrets in a single root file.

### **4. Developer Tooling & Debugging**

While we prioritize automated checks, a robust set of developer tools is essential for targeted diagnostics and efficient development.

#### **React DevTools: The Manual Scalpel**
- **Role**: The React DevTools (browser extension) is our primary tool for **manual, interactive debugging**. It excels at inspecting the component tree, viewing props and state, and understanding component relationships.
- **Automation Philosophy**: The DevTools do **not** offer a programmatic API suitable for our automated, LLM-driven workflow. Therefore, we do not build processes that rely on it. Instead, it serves as a powerful diagnostic tool for developers.
- **Performance Profiling Workflow**:
  1.  **Automated Systems Identify Problems**: A performance regression is first flagged by our automated systems—either a failed Lighthouse audit in a PR or a negative trend in our RUM data from production.
  2.  **Manual Diagnosis with Profiler**: A developer uses the **Profiler** tab within React DevTools to record interactions on the problematic page or component. This helps pinpoint the root cause, such as unnecessary re-renders or performance bottlenecks.
  3.  **Fix and Verify**: After applying a fix (e.g., memoization, virtualization), the developer re-profiles to confirm the issue is resolved before committing. The automated Lighthouse check in the PR provides the final validation.

#### **Browser Extensions**
While not formally required, developers may find the following browser extensions useful for development:
- **Tailwind DevTools**: For inspecting Tailwind CSS classes and design tokens.
- **JSON Viewer**: For pretty-printing JSON responses from API calls.

---

## 🚀 **CI/CD, Deployment & Testing Strategy**

Guidelines
- **Always**: Shift-left with pre-commit and PR validations; keep `main` green.
- **Prefer**: Automated Lighthouse budgets; Playwright E2E for critical flows.
- **Never**: Merge with failing tests or significant performance regressions.

This project employs a robust, "shift-left" CI/CD philosophy, emphasizing comprehensive checks early in the development lifecycle. Given the heavy use of LLM-generated code, we prioritize automated validation in pre-commit hooks and pull requests to catch issues before they are merged. A rigorous testing strategy is deeply integrated into this pipeline.

### **1. CI/CD Philosophy: Heavy Pre-Commit and PR Validation**

- **Local-First Testing**: We use `.pre-commit-config.yaml` to run a suite of checks (linting, formatting, backend tests) before any code is committed. This provides immediate feedback to the developer (and the LLM). The frontend will be added to this configuration to enforce linting and testing locally.
- **Comprehensive PR Checks**: The `.github/workflows/pr-validation.yml` and `.github/workflows/playwright.yml` workflows ensure that all backend and frontend tests, builds, and quality checks pass in a clean CI environment before a PR can be merged into `main`.
- **E2E on Main**: More extensive E2E tests (`playwright.yml`) are run on merges to `main` to validate critical user flows in a production-like context.

### **2. Branching Strategy: GitHub Flow**

We follow a simple GitHub Flow model:
1.  **`main` is the source of truth**: It should always be stable and deployable.
2.  **Feature Branches**: All new work (features, bugfixes) is done on descriptive branches created from `main` (e.g., `feat/user-login`, `fix/dashboard-rendering`).
3.  **Pull Requests (PRs)**: When a feature is complete, a PR is opened to merge the feature branch into `main`. This triggers all CI validation workflows.
4.  **Review and Merge**: After the PR passes all automated checks and a code review, it can be merged into `main`, which triggers deployment.

### **3. Environment Promotion**

- **Development to Production**: Currently, our process is streamlined for `main` to be deployed directly to production after all checks pass.
- **Future Consideration (Staging)**: As the application grows, we may introduce a `staging` environment. This would involve a `staging` branch and a separate deployment target, allowing for near-production E2E testing and stakeholder reviews before promoting to production.

### **4. Deployment Patterns (Deployment-Agnostic)**

This template is designed to be deployment-agnostic. Here are recommended patterns for deploying our Vite/TanStack stack to various modern platforms.

#### **SPA-Only (Vite Build)**
If not using TanStack Start for SSR, the frontend is a pure Single-Page Application.
- **Artifact**: The `bun run build` command generates static assets (`.js`, `.css`, `.html`) in the `dist/` directory.
- **Deployment Targets**:
    - **Netlify/Vercel**: Connect your Git repository for automatic builds and deployments of static sites.
    - **Azure Static Web Apps**: A great choice for deploying static sites with integrated (often serverless) API functions.

#### **SSR (TanStack Start) or Containerized Backend**
If using TanStack Start, you are deploying a Node.js server.
- **Artifact**: A Node.js server that handles server-side rendering.
- **Deployment Targets**:
    - **Railway/Fly.io**: Use the provided `Dockerfile` to containerize the frontend server and deploy it as a service. These platforms excel at running containers.
    - **Azure App Service/Container Apps**: Deploy the container image to these managed services.

#### **Database and Backend**
- The frontend does not connect directly to the database. It communicates with the FastAPI backend.
- The backend service (running on Railway, Fly.io, Azure, etc.) will hold the connection strings for database providers like **Supabase** or **Neon**.
- For authentication against these DB providers, the backend handles the direct interaction. The frontend only needs to call the relevant login/refresh endpoints on our API.

### **5. Automated Performance Audits**

To prevent performance regressions, we automate Lighthouse audits on every pull request. This serves as a mandatory quality gate.

#### Running Audits Locally
To run the same audit manually from the project root, use the following command. This is useful for testing before committing or for generating a report outside of the CI process.
```bash
TIMESTAMP=$(date +"%Y-%m-%d_%H-%M-%S") && lhci collect --config=./frontend/lighthouse/lighthouserc.json && lhci assert --config=./frontend/lighthouse/lighthouserc.json --output=json --output-path=./frontend/lighthouse/reports/lighthouse-summary-$TIMESTAMP.json
```
**Note**: This requires the Lighthouse CI CLI to be installed (`npm install -g @lhci/cli`).

- **Tooling**: We use Google's [`lighthouse-ci`](https://github.com/GoogleChrome/lighthouse-ci) tool running in a GitHub Action.
- **Workflow File**: The complete workflow is defined in `.github/workflows/lighthouse-audit.yml`.
- **Workflow**:
   1.  **Preview Deployment**: When a pull request is opened, the CI pipeline builds the frontend and deploys it to a temporary, publicly accessible **preview URL**. Most modern hosting providers (Vercel, Netlify, Railway) offer this feature automatically.
   2.  **Lighthouse Audit**: The GitHub Action runs a two-step `lhci collect` and `lhci assert` process. The `assert` command uses the `--output-path` flag to reliably save its report.
     3.  **Performance Budgets**: The action is configured with `frontend/lighthouse/lighthouserc.json`, which defines strict performance budgets.
     4.  **Save & Upload Reports**: The command saves a **clean JSON summary** (ideal for LLM analysis, excluding bloated image data) as a timestamped file in `frontend/lighthouse/reports/`. These reports are then uploaded as build artifacts.
     5.  **Block or Warn**: A failed Lighthouse check will block the PR from being merged, forcing the developer to address regressions.

-**Configuration (`frontend/lighthouserc.json`)**
 ```json
 {
   "ci": {
     "collect": {
       "url": [
         "https://sentry.io/pricing/"
       ],
       "numberOfRuns": 3
     },
     "assert": {
       "preset": "lighthouse:no-pwa",
       "assertions": {
         "categories:performance": ["warn", { "minScore": 0.9 }],
         "categories:accessibility": ["warn", { "minScore": 0.95 }],
         "categories:best-practices": ["warn", { "minScore": 0.95 }],
         "categories:seo": ["warn", { "minScore": 0.95 }],
         "interactive": ["warn", { "maxNumericValue": 3500 }],
         "largest-contentful-paint": ["warn", { "maxNumericValue": 3000 }]
       }
     },
     "upload": {
       "target": "filesystem",
       "outputDir": "./reports",
       "reportFilename": "lighthouse-report-[YYYY-MM-DD_HH-mm-ss].md",
       "reportFileExtension": "md"
     }
   }
 }
 ```

### **6. Testing Strategy**

```
Testing Pyramid:
    🏔️ E2E Tests (Playwright)
      - Critical user journeys
      - Cross-browser compatibility
      - 10-20% of tests

  🧱 Integration Tests (React Testing Library + MSW)
    - Component interactions
    - API mocking
    - 30-40% of tests

🏗️ Unit Tests (Vitest + React Testing Library)
  - Pure functions
  - Individual components
  - Custom hooks
  - 40-50% of tests
```

### **7. Component Testing Patterns**

```typescript
// __tests__/setup.ts
import '@testing-library/jest-dom'
import { cleanup } from '@testing-library/react'
import { afterEach } from 'vitest'

// Cleanup after each test
afterEach(() => {
  cleanup()
})

// Example: Mock navigation utilities as needed for TanStack Router tests

// __tests__/utils/render.tsx - Custom render with providers
import { ReactElement } from 'react'
import { render, RenderOptions } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'

const createTestQueryClient = () =>
  new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
        gcTime: 0,
      },
    },
  })

const AllTheProviders = ({ children }: { children: React.ReactNode }) => {
  const testQueryClient = createTestQueryClient()

  return (
    <QueryClientProvider client={testQueryClient}>
      {children}
    </QueryClientProvider>
  )
}

const customRender = (
  ui: ReactElement,
  options?: Omit<RenderOptions, 'wrapper'>,
) => render(ui, { wrapper: AllTheProviders, ...options })

export * from '@testing-library/react'
export { customRender as render }
```

```typescript
// components/features/products/__tests__/ProductCard.test.tsx
import { render, screen, fireEvent } from '@/__tests__/utils/render'
import { vi } from 'vitest'
import { ProductCard } from '../ProductCard'
import { mockProduct } from '@/__tests__/fixtures/products'

describe('ProductCard', () => {
  it('renders product information correctly', () => {
    render(<ProductCard product={mockProduct} />)

    expect(screen.getByText(mockProduct.name)).toBeInTheDocument()
    expect(screen.getByText(`$${mockProduct.price}`)).toBeInTheDocument()
    expect(screen.getByAltText(mockProduct.name)).toHaveAttribute('src', mockProduct.image)
  })

  it('calls onClick when clicked', () => {
    const handleClick = vi.fn()
    render(<ProductCard product={mockProduct} onClick={handleClick} />)

    fireEvent.click(screen.getByRole('article'))
    expect(handleClick).toHaveBeenCalledWith(mockProduct.id)
  })

  it('shows loading skeleton when loading', () => {
    render(<ProductCard product={mockProduct} isLoading />)

    expect(screen.getByTestId('product-skeleton')).toBeInTheDocument()
    expect(screen.queryByText(mockProduct.name)).not.toBeInTheDocument()
  })

  it('applies sale styles when product is on sale', () => {
    const saleProduct = { ...mockProduct, onSale: true, salePrice: 19.99 }
    render(<ProductCard product={saleProduct} />)

    expect(screen.getByText('SALE')).toBeInTheDocument()
    expect(screen.getByText(`$${mockProduct.price}`)).toHaveClass('line-through')
    expect(screen.getByText(`$${saleProduct.salePrice}`)).toBeInTheDocument()
  })
})
```

### **8. E2E Testing with Playwright**

```typescript
// e2e/auth.spec.ts
import { test, expect } from '@playwright/test'

test.describe('Authentication Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/auth/login')
  })

  test('should login successfully with valid credentials', async ({ page }) => {
    // Fill in login form
    await page.fill('input[name="email"]', 'test@example.com')
    await page.fill('input[name="password"]', 'password123')

    // Submit form
    await page.click('button[type="submit"]')

    // Wait for navigation
    await page.waitForURL('/dashboard')

    // Verify user is logged in
    await expect(page.locator('text=Welcome back')).toBeVisible()
  })

  test('should show error with invalid credentials', async ({ page }) => {
    await page.fill('input[name="email"]', 'wrong@example.com')
    await page.fill('input[name="password"]', 'wrongpassword')
    await page.click('button[type="submit"]')

    // Verify error message
    await expect(page.locator('role=alert')).toContainText('Invalid email or password')
  })

  test('should redirect to requested page after login', async ({ page }) => {
    // Try to access protected page
    await page.goto('/dashboard/settings')

    // Should redirect to login
    await expect(page).toHaveURL('/auth/login?redirectTo=%2Fdashboard%2Fsettings')

    // Login
    await page.fill('input[name="email"]', 'test@example.com')
    await page.fill('input[name="password"]', 'password123')
    await page.click('button[type="submit"]')

    // Should redirect back to originally requested page
    await expect(page).toHaveURL('/dashboard/settings')
  })
})
```

### **9. Vitest Configuration (Vite projects)**

```ts
// vitest.config.ts
import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    setupFiles: ['./__tests__/setup.ts'],
    css: true,
  },
})
```

### **10. Mocking API with MSW (Integration tests)**

```ts
// __tests__/msw/handlers.ts
import { http, HttpResponse } from 'msw'

export const handlers = [
  http.get('/api/v1/products', () =>
    HttpResponse.json([{ id: '1', name: 'Product A' }])
  ),
]

// __tests__/msw/server.ts
import { setupServer } from 'msw/node'
import { handlers } from './handlers'
export const server = setupServer(...handlers)

// __tests__/setup.ts (extend)
import { beforeAll, afterAll, afterEach } from 'vitest'
import { server } from './msw/server'

beforeAll(() => server.listen({ onUnhandledRequest: 'error' }))
afterEach(() => server.resetHandlers())
afterAll(() => server.close())
```

Guidelines:
- Use MSW in unit/integration tests to mock at the network boundary. Do not mock fetch/axios directly unless necessary.
- Prefer E2E tests against a real or stub backend; avoid MSW in E2E.

### **11. Testing Policy and Guardrails**

Rationale: We generate significant code using LLMs/AI IDEs. To catch regressions early, we aim for higher-than-average test depth and run comprehensive checks in pre-commit. Slower local runs are acceptable to ensure quality.

Policy:
- Priorities: user-critical flows first, then feature-level integration, then unit logic.
- Targets: integration-heavy focus; aim for 75–85% coverage overall; do not chase 100% when diminishing returns.
- Pre-commit: run ESLint, TypeScript (noEmit), Vitest (unit/integration), and Playwright smoke (optional/local toggle) before code reaches any branch.
- LLM rule: when adding/changing features, update or add tests in the same edit. Broken tests must be fixed with the feature change.

Scope per level:
- Unit (Vitest): pure functions, hooks with minimal IO. Fast and isolated.
- Integration (RTL + MSW): components/pages rendering with data fetching and providers. Primary safety net.
- E2E (Playwright): 3–8 high-value flows (auth, purchase, settings save, search) and one smoke suite per feature area.

### **12. Storybook (optional)**

- Consider using Storybook to develop and interactively test isolated UI components. This is optional but helpful for visual regression and accessibility checks, and for collaborating on component APIs. If added, keep it lean and aligned with Tailwind v4 and our variant patterns; prefer stories colocated with components.

---

## 🔗 **Integrating React with FastAPI Backend**

Guidelines
- **Always**: Use explicit CORS for SPA mode; prefer SSR/BFF to minimize CORS.
- **Prefer**: Dev proxy via Vite; cookieless JWT with header-based auth.
- **Never**: Expose internal backend hosts to the client bundle.

See the backend guidelines in [backend/docs/FASTAPI_PRINCIPLES.md](../../backend/docs/FASTAPI_PRINCIPLES.md) for architecture, security, and HTTP caching details.

### **Default Networking Policy (SSR/BFF-first)**

Our default is a secure SSR/BFF topology where the browser only talks to the frontend server, and the frontend server (SSR) calls the backend over a private/internal network.

- **Frontend → Backend:** Server-to-server only. Use a server-only env var (e.g., `INTERNAL_API_URL`) in the SSR service to reach the backend’s private address (e.g., `http://<backend-service>.railway.internal:8000`).
- **Do not expose internal hosts to the browser.** Do not add `VITE_API_URL` by default; any `VITE_*` variable is shipped to the client bundle.
- **Backend public networking disabled** in production SSR deployments (provider private networking is used instead). CORS requirements are minimized or eliminated because calls originate from the SSR server.
- **SPA mode** is an exception for temporary/dev scenarios only. If used, expose the backend publicly with strict CORS and explicitly set `VITE_API_URL` to the public API origin. Revert to SSR/BFF as soon as feasible.

### **1. CORS for SPA**

- Enable CORS in FastAPI to allow the frontend origin(s) (e.g., `http://localhost:3000` in development, your production domains in prod). Keep allowed origins explicit and environment-driven.
- For cookieless JWT access tokens, omit credentials. See [backend/docs/SECURITY.md](../../backend/docs/SECURITY.md#oauth2-with-jwt-authentication) and [FastAPI OAuth2 with JWT](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/).

### **2. Vite Dev Proxy**

- During development, proxy API calls from the Vite dev server to FastAPI on port 8000 to avoid CORS preflights and keep relative paths (`/api/*`).

```ts
// vite.config.ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      },
    },
  },
})
```

### **3. Authentication Alignment**

- Follow the security policy: use OAuth2 JWT access tokens sent via `Authorization: Bearer <token>` (cookieless). Do not store access tokens in `localStorage`.
- Backend provides refresh/rotate flows as part of your auth service. Frontend should handle 401 → refresh → retry, then redirect to login on failure.
- Cross-reference: see [backend/docs/SECURITY.md](../../backend/docs/SECURITY.md#oauth2-with-jwt-authentication) and [FASTAPI_PRINCIPLES.md](../../backend/docs/FASTAPI_PRINCIPLES.md#authentication--security).

### **4. Caching and Revalidation**

- **Browser and CDN**: Set `Cache-Control`, `ETag`, and consider `stale-while-revalidate` for static assets and API responses that tolerate brief staleness. Use long `max-age` + `immutable` for hashed asset filenames.
- **API responses**: Coordinate with the backend to emit caching headers for public data. See backend guidance in `backend/docs/FASTAPI_PRINCIPLES.md` (API Layer Architecture → server-first fetching and HTTP caching).
- **Edge**: When deploying behind a CDN/edge network, consider lightweight edge functions (e.g., cache key normalization, header-based variations) for hot paths. Keep logic minimal and observable.
- **Client prefetch**: Use route/component-level prefetch hints and avoid double-fetching when TanStack Query cache already has fresh data.

## 📋 **Best Practices Checklist**

Guidelines
- **Always**: Keep TypeScript strict, a11y checks, error boundaries, and tests.
- **Prefer**: Code-splitting, image optimization, and cache strategies.

### **✅ React (Vite + TanStack Router) Development Checklist**
- [ ] Use TypeScript for all components and utilities
- [ ] Implement proper component prop interfaces with strict typing
- [ ] Follow the feature-based folder organization
- [ ] Use TanStack Router and Vite conventions across routes
- [ ] Implement proper client/server component boundaries
- [ ] Use Tailwind CSS with consistent design system
- [ ] Implement custom hooks for shared logic
- [ ] Use modern data fetching (TanStack Query/SWR)
- [ ] Implement proper error boundaries
- [ ] Add comprehensive loading states
- [ ] Follow accessibility (a11y) best practices
- [ ] Use semantic HTML elements
- [ ] Implement proper SEO with metadata
- [ ] Optimize images (responsive, lazy-load, modern formats)
- [ ] Use environment variables for configuration
- [ ] Implement proper authentication patterns
- [ ] Add security headers (CSP, etc.)
- [ ] Write tests for components and hooks
- [ ] Use barrel exports for clean imports

### **✅ Code Quality Standards**
- [ ] ESLint configuration with strict rules
- [ ] Prettier for consistent code formatting
- [ ] pre-commit for git hooks
- [ ] TypeScript strict mode enabled
- [ ] No any types without explicit justification
- [ ] Jest and React Testing Library for unit tests
- [ ] Playwright for end-to-end testing
- [ ] Accessibility testing with jest-axe
- [ ] Component documentation with JSDoc
- [ ] Consistent naming conventions
- [ ] Proper error handling and user feedback
- [ ] Performance optimization (memoization, code splitting)
- [ ] Bundle size monitoring
- [ ] Regular dependency updates
- [ ] Security vulnerability scanning

### **✅ Performance Checklist**
- [ ] Implement code splitting at route level
- [ ] Use dynamic imports for heavy components
- [ ] Optimize images with proper formats and sizes
- [ ] Implement proper caching strategies
- [ ] Use React.memo for expensive components
- [ ] Implement virtual scrolling for long lists
- [ ] Minimize bundle size with tree shaking
- [ ] Use production builds for deployment
- [ ] Enable gzip/brotli compression
- [ ] Implement proper prefetching strategies

---

## ⚛️ **React 19 Updates**

Guidelines
- **Always**: Prefer React 19 actions and `useFormStatus`; modern JSX; `forwardRef`.
- **Prefer**: `useOptimistic` for low-risk optimistic UI with rollback.
- **Never**: Legacy APIs from 17/18 era.

This document targets React 19 only. All patterns and examples below assume React 19 APIs. Remove or refactor any legacy React 17/18 patterns when encountered.

### **1. Actions and Form Actions**

- **Function actions for forms**: In React 19, forms can submit directly to functions (`action`/`formAction`). Prefer this over ad-hoc loading state and manual `onSubmit` handlers for simple forms.
- **`useActionState`**: Co-locate async action state with the form. It manages pending, data, and error states.
- **Server/client parity**: Actions work well in server frameworks and client-only apps. Align with the routing layer you use.

```tsx
import { useActionState } from 'react'
import { useFormStatus } from 'react-dom'

interface LoginState { error?: string | null }

async function loginAction(prevState: LoginState, formData: FormData): Promise<LoginState> {
  const email = String(formData.get('email') || '')
  const password = String(formData.get('password') || '')
  try {
    // call your API here
    return { error: null }
  } catch (e: any) {
    return { error: e?.message ?? 'Login failed' }
  }
}

export function LoginFormR19() {
  const [state, formAction] = useActionState<LoginState, FormData>(loginAction, { error: null })
  const { pending } = useFormStatus()

  return (
    <form action={formAction} className="space-y-4">
      {state.error ? <p role="alert" className="text-sm text-destructive">{state.error}</p> : null}
      <input name="email" type="email" placeholder="you@example.com" className="input" />
      <input name="password" type="password" className="input" />
      <button type="submit" disabled={pending} aria-busy={pending} className="btn">Sign in</button>
    </form>
  )
}
```

### **2. Optimistic UI and Form Status**

- **`useOptimistic`**: Use for immediate UI updates while an async operation is pending.
- **`useFormStatus`**: Use inside form subtrees to react to submission state without prop drilling.
- Prefer optimistic updates for low-risk operations (e.g., toggles, counters) and ensure robust rollback on failure.

```tsx
import { useOptimistic } from 'react'

export function LikeButton({ initialCount, submit }: { initialCount: number; submit: () => Promise<void> }) {
  const [optimisticCount, addOptimistic] = useOptimistic(initialCount, (state, delta: number) => state + delta)

  return (
    <button
      onClick={async () => {
        addOptimistic(1)
        try { await submit() } catch { addOptimistic(-1) }
      }}
      className="btn"
    >
      ❤️ {optimisticCount}
    </button>
  )
}
```

### **3. DOM and Ref Notes**

- Prefer the modern JSX transform (required in React 19 projects).
- Access refs via component props (e.g., `props.ref` when forwarding) and continue to use `forwardRef` for custom components.
- Testing: prefer React Testing Library over `react-test-renderer` for future compatibility.

---

## 🧭 Notes on Opinionated Areas (and alternatives)

- **HTTP client**: Prefer native `fetch` with a thin wrapper. Keep `axios` only if you rely on request/response interceptors. For SSR, TanStack Start server fetch is preferred when applicable.
- **Global state**: Minimize global stores; prefer server cache, React Query, and co-located component state. Use Zustand only for UI/app state that truly spans routes.
- **Security**: Avoid storing access tokens in `localStorage`. Prefer in‑memory access tokens with Authorization header. Tighten CSP to avoid `unsafe-inline/unsafe-eval` when possible.
- **Tailwind config**: Prefer Tailwind v4 config-in-CSS. Keep JS config only for legacy setups.

## 🎯 **Key Benefits of This Architecture**

1. **Type Safety**: Full TypeScript integration prevents runtime errors
2. **Scalability**: Feature-based organization scales with team size
3. **Performance**: Modern patterns for optimal user experience
4. **Accessibility**: Built-in a11y support for inclusive applications
5. **Security**: Comprehensive security patterns and best practices
6. **Developer Experience**: Excellent tooling and clear patterns
7. **Maintainability**: Clear separation of concerns and consistent patterns
8. **Testing**: Comprehensive testing strategy from unit to E2E
9. **Reusability**: Generic patterns that work across projects
10. **Modern Stack**: Latest React + Vite + TanStack ecosystem

This architecture provides a robust, maintainable foundation for React applications with TypeScript, ensuring consistent development practices and high code quality across projects.
