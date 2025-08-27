
> **IMPORTANT**: This document is not yet converted for react use. it is from another project.



# v0.dev UI Component Guide

> **IMPORTANT TYPESCRIPT NOTE**: Create components WITHOUT `lang="ts"` attribute but use JSDoc for types. We'll convert to proper TypeScript afterward. Request components with JSDoc annotations for TypeScript compatibility.

## Tech Stack

- Nuxt 3.14.0 with Vue 3 Composition API
- Tailwind CSS only (no custom CSS)
- Mobile-first design
- shadcn-vue components when available

## Component Structure


```vue
<script setup>
// Use TypeScript via JSDoc comments for v0.dev
import { ref } from 'vue'
import { IconName } from 'lucide-vue-next'
import { Button } from '@/components/ui/button'

/**
 * @typedef {Object} Item
 * @property {number} id
 * @property {string} name
 */

/**
 * @type {import('vue').PropType<{
 *   title: string,
 *   items: Item[]
 * }>}
 */
const props = defineProps({
  title: String,
  items: Array
})

/**
 * @param {number} id
 */
function select(id) {
  emit('select', id)
}

const emit = defineEmits(['select'])

onMounted(() => logger.info('[ComponentName] Mounted'))
</script>

<template>
  <div class="font-sans">
    <!-- Component content -->
  </div>
</template>
```

## Colors

- **Primary**: `bg-[#2470AE]` | `text-[#2470AE]` | `hover:bg-[#2470AE]/90`
- **Golden Heading**: `bg-gradient-to-r from-[#ED9B35] to-[#F0B124]` | `dark:from-[#FFB347] dark:to-[#FFD700]`
- **Background**: White or `bg-gradient-to-br from-blue-50 via-white to-blue-50`
- **Neutral**: `bg-gray-100` | `text-gray-700` | `border-gray-200`

> **Important**: Always use blue (`#2470AE`) for buttons/CTAs, never red/rose colors. Use the golden gradient for main headings.

## UI Elements

### Heading Example

```html
<h1 class="text-4xl font-extrabold sm:text-6xl bg-clip-text text-transparent bg-gradient-to-r from-[#ED9B35] to-[#F0B124] dark:from-[#FFB347] dark:to-[#FFD700]">
  Main Heading Text
</h1>
```

### Buttons

```vue
<!-- Preferred -->
<Button>Submit</Button>

<!-- Custom primary -->
<button class="bg-[#2470AE] text-white hover:bg-[#2470AE]/90 h-10 px-4 py-2 rounded-md text-sm font-medium transition-colors">
  Button Text
</button>

<!-- Outline -->
<button class="border border-gray-300 bg-white text-gray-700 rounded-md px-4 py-2 text-sm font-medium hover:bg-gray-50 transition-colors">
  Button Text
</button>
```

### Icons

```vue
<!-- Use only ONE Lucide icon per component to avoid "missing end tag" errors -->
<script setup>
import { User } from 'lucide-vue-next'
</script>
<template>
  <User class="h-5 w-5 text-[#2470AE]" />
</template>

<!-- For multiple icons, use inline SVG instead -->
<template>
  <!-- User icon -->
  <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="h-5 w-5 text-[#2470AE]">
    <path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"></path>
    <circle cx="12" cy="7" r="4"></circle>
  </svg>

  <!-- Mail icon -->
  <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="h-5 w-5 text-[#2470AE]">
    <rect width="20" height="16" x="2" y="4" rx="2"></rect>
    <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"></path>
  </svg>
</template>
```

### Cards

```html
<div class="bg-white rounded-xl shadow-md p-6 border border-gray-100">
  <h3 class="font-medium text-lg mb-2">Card Title</h3>
  <p class="text-gray-600 text-sm">Card content</p>
</div>
```

### Form Controls

```vue
<FormField v-slot="{ field }" name="email">
  <FormItem>
    <FormLabel>Email</FormLabel>
    <FormControl>
      <Input type="email" placeholder="Email" v-bind="field" />
    </FormControl>
    <FormMessage />
  </FormItem>
</FormField>
```

## Design Principles

1. **Clean & Minimal**: Effective whitespace, avoid clutter
2. **Soft Edges**: Rounded corners (`rounded-lg`, `rounded-xl`)
3. **Subtle Shadows**: Light shadows for depth (`shadow-sm`)
4. **Accessible**: Proper contrast, focus states, keyboard navigation
5. **Loading States**: Include skeletons or indicators
6. **Error States**: Design for empty and error conditions
7. **Typography**: Section headers use h2 (text-2xl/3xl), tight spacing to subheaders
8. **Spacing**: Wrap section headers in div with mb-8, use max-w-md for text


## Do's and Don'ts

### Do
- Use JavaScript with JSDoc for type annotations
- Add logger.info() calls for key events
- Use shadcn components when available
- Keep complex logic in composables
- Design mobile-first
- Use blue (#2470AE) for all primary buttons
- Use `v-if` for conditional component rendering instead of `:is` directive
- Use inline SVG for multiple icons in the same component
- Use h2 with mb-1 for section headers, text-gray-600 for subheaders
- Wrap headings in container div with text-center mb-8 class

### Don't
- Use `lang="ts"` attribute in script tag (causes parsing errors)
- Use Options API (only Composition API)
- Add inline styles (use Tailwind only)
- Use red/rose colors for primary actions
- Add custom CSS or global styles
- Add complex state management in components
- Use the `:is` directive for dynamic components (causes "Element is missing end tag" errors)
- Import Lucide icons in components (causes "Element is missing end tag" errors)
- Use inconsistent heading styles across section components
- Create excessive vertical spacing between headings and subheadings




# Below only Internal


## Key Limitations and Required Post-Processing

When receiving code from v0.dev, expect the following limitations that will need post-processing:

1. **Icon Handling**:
   - v0.dev components may come with multiple Lucide icon imports which will cause "Element is missing end tag" errors
   - Convert multiple icon imports to inline SVGs using the patterns shown in the Icons section

2. **TypeScript Conversion**:
   - v0.dev generates JSDoc-annotated JavaScript, not proper TypeScript
   - You'll need to add `lang="ts"` and convert JSDoc to TypeScript interfaces
   - Follow the TypeScript Integration Workflow section for step-by-step conversion

3. **Dynamic Component Handling**:
   - v0.dev components with the `:is` directive will have "Element is missing end tag" errors
   - Continue using the `v-if` pattern for component conditionals as shown in the workarounds

Remember these limitations during initial code review and plan for the conversion steps. This approach allows us to leverage v0.dev's strengths while working around its current limitations.

## v0.dev Component Support (Internal Reference)

### What Works in v0.dev - e.g. what we can ask for what to built us
- HTML-only components
- Basic JavaScript components (Options API)
- Script setup components without TypeScript
- Components with refs and reactivity
- Composition API with setup function
- Components with Lucide Vue icons (but only ONE per component)
- Complex templates with conditional rendering and loops
- Components with computed, watch, and lifecycle hooks
- Advanced components with animations, multiple icons, and complex state management
- Conditional rendering with `v-if`/`v-else` directives
- Using inline SVG instead of imported icon components

### Not Working in v0.dev - e.g. what we can't ask v0.dev to build for us
- Any component with `lang="ts"` in the script tag
- Even minimal TypeScript components fail
- TypeScript with separate interfaces
- TypeScript with Options API
- The `:is` directive for dynamic components (causes "Element is missing end tag" errors)
- Multiple Lucide icon imports in a single component (causes "Element is missing end tag" errors)

### Dynamic Component Workaround
Instead of using the `:is` directive which fails in v0.dev:

```vue
<!-- This will cause errors in v0.dev -->
<component :is="currentIcon" />
```

Use explicit conditional rendering with `v-if`:

```vue
<!-- Use this approach instead -->
<Baby v-if="currentIcon === 'Baby'" />
<Child v-if="currentIcon === 'Child'" />
<Teen v-if="currentIcon === 'Teen'" />
```

### Multiple Icons Workaround
Instead of importing multiple Lucide icons which causes errors in v0.dev:

```vue
<!-- This will cause errors in v0.dev -->
<script setup>
import { User, Mail, Heart, CircleCheck } from 'lucide-vue-next'
</script>
```

Use inline SVG elements with the same paths:

```vue
<!-- User icon -->
<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="h-5 w-5 text-[#2470AE]">
  <path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"></path>
  <circle cx="12" cy="7" r="4"></circle>
</svg>

<!-- Mail icon -->
<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="h-5 w-5 text-[#2470AE]">
  <rect width="20" height="16" x="2" y="4" rx="2"></rect>
  <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"></path>
</svg>
```

This workaround ensures components with multiple icons will work in v0.dev while maintaining the Lucide icon style.

## Recommended TypeScript Integration Workflow

Since v0.dev cannot generate components with proper TypeScript syntax, here's our recommended workflow for integrating v0.dev components into our TypeScript project:

1. **Request JSDoc-Annotated Components**: Ask v0.dev to create components using JSDoc comments instead of TypeScript syntax
   ```
   "Create a user profile component with JSDoc annotations for TypeScript compatibility"
   ```

2. **Convert to TypeScript After Generation**:
   - Save the v0.dev output to a temporary file
   - Add `lang="ts"` to the script tag
   - Convert JSDoc props to TypeScript interfaces:

   **Before (v0.dev output):**
   ```vue
   <script setup>
   /**
    * @typedef {Object} User
    * @property {string} name
    * @property {string} email
    */

   /**
    * @type {import('vue').PropType<{
    *   user: User
    * }>}
    */
   const props = defineProps({
     user: Object
   })
   </script>
   ```

   **After (TypeScript conversion):**
   ```vue
   <script setup lang="ts">
   interface User {
     name: string
     email: string
   }

   const props = defineProps<{
     user: User
   }>()
   </script>
   ```

3. **Add Missing Type Imports**: Import any necessary types or interfaces from your project

4. **Convert Emits Declaration**:

   **Before:**
   ```vue
   const emit = defineEmits(['select', 'close'])
   ```

   **After:**
   ```vue
   const emit = defineEmits<{
     'select': [id: number]
     'close': []
   }>()
   ```

5. **Type Check the Component**: Run type checking to ensure all types are correctly defined

6. **Extract Shared Types**: For reusable types, move them to separate type files

This workflow allows us to leverage v0.dev's UI component generation while maintaining our TypeScript-only codebase with minimal conversion effort.




## Example Component

```vue
<script setup>
// Note: No lang="ts" attribute for v0.dev compatibility
import { User, Mail, ChevronRight } from 'lucide-vue-next'

/**
 * @typedef {Object} Stats
 * @property {number} stories
 * @property {number} favorites
 */

/**
 * @type {import('vue').PropType<{
 *   userName: string,
 *   email: string,
 *   avatarUrl?: string,
 *   stats: Stats
 * }>}
 */
const props = defineProps({
  userName: String,
  email: String,
  avatarUrl: String,
  stats: Object
})

const emit = defineEmits(['viewProfile'])

function handleViewProfile() {
  emit('viewProfile', props.userName)
  logger.info('[UserProfile] View clicked:', props.userName)
}
</script>

<template>
  <div class="bg-white rounded-xl shadow-md overflow-hidden border border-gray-100">
    <div class="p-6">
      <!-- User info -->
      <div class="flex items-center mb-4">
        <div v-if="avatarUrl" class="h-12 w-12 rounded-full overflow-hidden mr-4">
          <img :src="avatarUrl" alt="User avatar" class="h-full w-full object-cover" />
        </div>
        <div v-else class="h-12 w-12 bg-blue-100 rounded-full flex items-center justify-center mr-4">
          <User class="h-6 w-6 text-[#2470AE]" />
        </div>
        <div>
          <h3 class="font-medium text-gray-900">{{ userName }}</h3>
          <div class="flex items-center text-gray-500 text-sm">
            <Mail class="h-3 w-3 mr-1" /><span>{{ email }}</span>
          </div>
        </div>
      </div>

      <!-- Stats -->
      <div class="grid grid-cols-2 gap-4 mb-4">
        <div class="bg-gray-50 p-3 rounded-lg text-center">
          <span class="block text-lg font-semibold text-gray-800">{{ stats.stories }}</span>
          <span class="text-xs text-gray-500">Stories</span>
        </div>
        <div class="bg-gray-50 p-3 rounded-lg text-center">
          <span class="block text-lg font-semibold text-gray-800">{{ stats.favorites }}</span>
          <span class="text-xs text-gray-500">Favorites</span>
        </div>
      </div>

      <!-- Action -->
      <button
        @click="handleViewProfile"
        class="w-full flex items-center justify-center py-2 bg-[#2470AE] text-white rounded-md text-sm font-medium hover:bg-[#2470AE]/90 transition-colors"
      >
        View Profile
        <ChevronRight class="h-4 w-4 ml-1" />
      </button>
    </div>
  </div>
</template>
```
