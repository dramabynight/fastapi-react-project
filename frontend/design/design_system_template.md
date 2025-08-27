# Design System Template

This template provides a structured format for defining a design system. It uses key-value pairs where:
- **Key**: Specifies the design element (e.g., "Primary Font Family").
- **Value**: Provides the specification, including rationale or description (e.g., "Open Sans - Chosen for its readability and modern feel").

The template covers key aspects of web UI design and basic UX interactions. It can be filled out based on screenshots, designer specifications, or other instructions. Sections are organized by category for clarity.

## 0. System Metadata

- System Name: [e.g., Acme Design System]
- Version: [e.g., 0.1.0]
- Maintainers: [names/roles]
- Links: [Figma library], [Storybook], [Token repo], [Changelog]
- Browser/Platform Support: [e.g., last 2 Chrome/Firefox/Safari, iOS 16+, Android 12+]

## 0. Design Tokens

- Token Taxonomy:
  - Core: color.*, spacing.*, radii.*, elevation.*, opacity.*, typography.*
  - Semantic: surface.*, content.*, interactive.*, border.*, focus.*, success.*, warning.*, danger.*, info.*
  - Component: button.*, input.*, card.*, table.* (aliases semantic tokens)
- Naming and Format:
  - CSS Vars: --ds-color-surface, --ds-spacing-16, --ds-elevation-2
  - Platform Mappings: CSS, JS/TS, Tailwind theme (if used)
- Modes:
  - Light/Dark/High-Contrast remapping table for semantic tokens
- State Tokens:
  - default, hover, active, focus, selected, disabled, visited
- Governance:
  - Versioning, deprecations, sync with design tool (e.g., Figma Tokens/Style Dictionary)

## 1. Color Palette
Define colors used throughout the application, including rationale for choices.

- Primary Color: [e.g., #007BFF - Main brand color for buttons and accents, evoking trust and energy]
- Secondary Color: [e.g., #6C757D - Used for secondary actions and text, provides contrast without overwhelming]
- Accent Color: [e.g., #28A745 - Highlights success states and calls-to-action, promotes positivity]
- Background Color: [e.g., #FFFFFF - Clean white background for readability and focus on content]
- Text Color: [e.g., #212529 - Dark text for high contrast on light backgrounds]
- Error Color: [e.g., #DC3545 - Indicates errors or warnings, standard red for urgency]
- Success Color: [e.g., #198754 - Signals successful operations, green for positive feedback]
- Warning Color: [e.g., #FFC107 - For cautions, yellow to draw attention without alarm]
- Info Color: [e.g., #0DCAF0 - For informational messages, blue for calmness]
- Neutral Colors: [e.g., Grayscale from #F8F9FA to #212529 - For backgrounds, borders, and subtle elements]
- Color Rationale: [Overall explanation, e.g., Palette inspired by brand guidelines to ensure consistency and accessibility]

## 2. Typography
Specify fonts, sizes, and styles for text elements.

- Primary Font Family: [e.g., 'Roboto', sans-serif - Modern and versatile for body text]
- Secondary Font Family: [e.g., 'Playfair Display', serif - Used for headings to add elegance and playfulness]
- Font Weights: [e.g., 300 (light), 400 (regular), 700 (bold) - For hierarchy and emphasis]
- Base Font Size: [e.g., 16px - Standard for readability on desktop and mobile]
- Heading Sizes:
  - H1: [e.g., 2.5rem - Large for main titles, bold to command attention]
  - H2: [e.g., 2rem - For section headers, slightly smaller]
  - H3: [e.g., 1.75rem - Subsection headers]
  - H4: [e.g., 1.5rem - Minor headers]
  - H5: [e.g., 1.25rem]
  - H6: [e.g., 1rem]
- Body Text Size: [e.g., 1rem - Standard paragraph text]
- Small Text Size: [e.g., 0.875rem - For captions and footnotes]
- Line Height: [e.g., 1.5 - For optimal readability in paragraphs]
- Letter Spacing: [e.g., 0.5px for headings - To improve legibility]
- Typography Rationale: [e.g., Combination of sans-serif and serif for a balanced, engaging look]

- Responsive Type Ramp: [e.g., clamp() based sizes across breakpoints]
- Fallback Font Stacks: [e.g., 'Inter', ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif]
- Numeric Typography: [e.g., tabular-nums, lining-nums for metrics/alignment]
- Locale Considerations: [e.g., CJK fonts, Arabic shaping]
- Link and Inline Code Styles: [e.g., link color/underline rules; code font, background]

## 3. Spacing and Layout
Define margins, paddings, and grid systems.

- Base Spacing Unit: [e.g., 8px - Modular scale for consistency]
- Padding Scales: [e.g., Small: 8px, Medium: 16px, Large: 32px - For component internals]
- Margin Scales: [e.g., Small: 8px, Medium: 16px, Large: 32px - For spacing between elements]
- Grid System: [e.g., 12-column grid with 16px gutters - Flexible for responsive layouts]
- Breakpoints:
  - Mobile: [e.g., 0-576px - Stack elements vertically]
  - Tablet: [e.g., 577-992px - Two-column layouts]
  - Desktop: [e.g., 993px+ - Full multi-column layouts]
- Container Widths: [e.g., Max 1200px for desktop - Centered for focus]
- Spacing Rationale: [e.g., Based on 8px grid to ensure alignment and rhythm]

- Density Modes: [e.g., Comfortable, Compact - affects spacing and control heights]
- Container Queries: [e.g., adapt layouts based on container size]
- Safe-Area Insets: [e.g., respect env(safe-area-inset-*) on mobile devices]
- Readability Measure: [e.g., 45-75 characters per line for body text]

## 4. Components
Styles for reusable UI elements.

- Buttons:
  - Primary Button: [e.g., Background: Primary Color, Text: White, Padding: 12px 24px, Border Radius: 4px - For main actions]
  - Secondary Button: [e.g., Background: Transparent, Border: Secondary Color, Text: Secondary Color]
  - Button Hover State: [e.g., Darken background by 10% - Indicates interactivity]
- Inputs:
  - Text Input: [e.g., Border: 1px solid #CED4DA, Padding: 10px, Border Radius: 4px]
  - Focus State: [e.g., Border: 2px solid Primary Color - Highlights active field]
- Cards: [e.g., Background: White, Border: 1px solid #DEE2E6, Padding: 16px, Border Radius: 8px - For content grouping]
- Modals: [e.g., Overlay: Semi-transparent black, Content: White with shadow - For dialogs]
- Navigation Bar: [e.g., Fixed top, Background: Primary Color, Links: White - For easy access]
- Components Rationale: [e.g., Consistent styling to reduce cognitive load]

### Component Specification Template
- Purpose & Usage
- Anatomy
- Variants (sizes, styles)
- States (default/hover/active/focus/selected/disabled)
- Behavior (keyboard, mouse, touch)
- Accessibility (roles, ARIA, labeling, focus order)
- Content (microcopy, truncation)
- Tokens (semantic/component tokens)
- API/Props (with type hints)
- Responsiveness
- Theming (mode-specific differences)
- Do/Don’t examples
- Status (proposed/alpha/beta/stable/deprecated)

### Suggested Component Coverage
- Inputs (text, textarea), Selects, Toggles, Checkboxes, Radios, Sliders
- Tooltips, Popovers, Menus, Dropdowns, Breadcrumbs, Tabs, Accordions
- Banners, Toasts/Snackbars, Dialogs/Modals, Drawers
- Tables (sorting/filtering/pagination/empty/loading), Data Grid
- Pagination, Steppers, Progress, Skeletons, Badges/Chips, Avatars
- Cards, Lists, File Upload, Date/Time Pickers, Navigation Bars (top/side), Footer

## 5. Icons and Imagery
Guidelines for visual elements.

- Icon Set: [e.g., Font Awesome - Simple line icons for universality]
- Icon Sizes: [e.g., Small: 16px, Medium: 24px, Large: 32px]
- Image Styles: [e.g., Border Radius: 4px, Max Width: 100% - Responsive and rounded for softness]
- Imagery Rationale: [e.g., Minimalist icons to enhance usability without clutter]

- Icon Grid & Stroke: [e.g., 24dp grid, 1.5px stroke, rounded caps]
- Corner & Optical Alignment: [e.g., align optically to baseline/center]
- Naming/Export: [e.g., kebab-case names, SVG with unique viewBox, use currentColor]
- Image Performance: [e.g., AVIF/WEBP, responsive srcset/sizes, lazy-loading]

## 6. Animations and Transitions
For smooth interactions.

- Transition Duration: [e.g., 0.3s - Standard for hover effects]
- Easing: [e.g., ease-in-out - Natural feel]
- Specific Animations: [e.g., Fade-in on load: opacity 0 to 1 over 0.5s - For page elements]
- Animations Rationale: [e.g., Subtle to improve UX without distraction]

- Motion Tokens: [e.g., durations: fast/medium/slow; curves: standard/entrance/exit]
- Motion Scale: [e.g., feedback < navigation < entrance]
- Reduced Motion: [e.g., respect prefers-reduced-motion; provide non-animated alternatives]

## 7. Accessibility
Ensure inclusive design.

- Contrast Ratios: [e.g., Minimum 4.5:1 for text - WCAG compliant]
- Keyboard Navigation: [e.g., Focus indicators on all interactive elements]
- ARIA Attributes: [e.g., Use for dynamic content]
- Accessibility Rationale: [e.g., Prioritize usability for all users]

### Accessibility Checklist
- Keyboard operable for all interactive elements
- Visible focus with at least 3:1 contrast against adjacent colors
- Skip links for main content; focus order matches visual order
- Focus trapping for modals/drawers; restore focus on close
- Announce dynamic updates (e.g., toasts) to screen readers politely
- Use ARIA only when native semantics are insufficient (combobox, tabs, dialog)
- High-contrast/forced-colors support; do not rely on background images for essential info
- Manage focus on route changes and after async operations

## 8. User Interaction Design (UX)
Basic guidelines for flows and behaviors.

- Navigation Flow: [e.g., Hierarchical menu with breadcrumbs - Easy backtracking]
- Error Handling: [e.g., Inline messages with corrective actions - User-friendly]
- Loading States: [e.g., Skeleton screens - Maintain perceived performance]
- Form Interactions: [e.g., Real-time validation - Prevent submission errors]
- Mobile Gestures: [e.g., Swipe for menus - Intuitive touch interactions]
- UX Rationale: [e.g., Focus on intuitive, efficient user journeys]

## 9. Overall Design Principles
High-level guidelines.

- Design Style: [e.g., Minimalist - Clean and focused]
- Tone and Voice: [e.g., Friendly and approachable - In text and visuals]
- Responsiveness: [e.g., Mobile-first approach]
- Performance Considerations: [e.g., Optimize for fast load times]
- General Rationale: [e.g., Align with brand identity for cohesive experience]

## 10. Theming & Elevation

- Mode Mapping: [Map semantic tokens across Light/Dark/High-Contrast]
- Elevation Scale: [e.g., elevation.0..5 with shadow and z-index tokens]
- Overlays and Scrims: [e.g., overlay opacity/blur tokens; usage for dialogs/drawers]

## 11. Content & Localization

- Voice and Tone: [friendly, concise; examples of do/don't]
- Error Message Patterns: [blame system, offer recovery, next steps]
- Localization: [date/number/currency formats, plurals, time zones]
- RTL Guidance: [layout mirroring, icon directionality, number/date handling]

## 12. Patterns

- Forms: [labels/help/required/validation/async; inline vs summary]
- Multi-step Wizards: [progress indicators, save-and-resume, validation per step]
- Search/Filter/Sort: [empty states, no-results guidance]
- Bulk Selection: [selection controls, keyboard, actions]
- Inline Edit: [commit/cancel patterns, autosave feedback]
- Errors/Empty/Offline States: [illustrations, recovery actions]
- System Pages: [401/403/404/500 consistent design]
- Data Density: [infinite scroll vs pagination decision matrix]

## 13. Engineering & Performance

- Browser Support Matrix: [explicit list and input modalities, touch/mouse/keyboard]
- Performance Budgets: [TTI/LCP targets, image size caps]
- Asset Strategy: [SVG sprites vs React components; icon tree-shaking]
- Font Loading: [preload, font-display: swap; fallback metrics]
- SSR/Hydration: [avoid layout shift; deterministic IDs]

## 14. Tooling & Quality Gates

- Design Tools: [Figma libraries, token sync]
- Documentation: [Storybook/Docs site with usage and a11y notes]
- Testing: [visual regression, axe a11y checks, interaction tests]
- Component Status Matrix: [proposed/alpha/beta/stable/deprecated]
- Release Notes/Changelog: [per release changes and migration notes]

## 15. Governance

- Contribution Guidelines: [how to propose tokens/components]
- Review Process: [design+engineering approvals]
- Ownership: [roles/responsibilities, escalation]
- Versioning: [semantic versioning for tokens and components]
- Deprecation Policy: [sunset timelines and communication]

This template can be duplicated and filled for specific projects. When using with an LLM, provide this structure along with instructions or source material (e.g., screenshots) to generate a complete design specification.
