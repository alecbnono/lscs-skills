<!-- Copied from https://animo.li/frontend-manual (Google Doc 1Sx6FhwG1OsjqP658ifBfvRInWXwaSClDWYABTWRIJQc). Edit the Doc, not this file. -->

| La Salle Computer Society Frontend Engineering Manual *V1.0.0 \-  October 2026 \- 41st LSCS* |  |
| :---- | ----: |

**Build interfaces that are usable, maintainable, accessible, performant, and understandable by the next engineer.**

This manual defines the minimum engineering standards for frontend development across Technology Division projects.

It does not prescribe one architecture, folder structure, state-management library, or development pattern for every project. Frontend Engineers and Project Tech Leads may choose approaches appropriate to the project as long as the resulting implementation remains maintainable, understandable, and consistent within the project.

**Frontend Engineering**

Frontend Engineers translate product requirements and approved designs into functional user experiences.

They are responsible for:

* implementing interfaces and interactions;
* integrating frontend features with backend services;
* handling loading, error, empty, success, and relevant edge states;
* maintaining responsive and accessible interfaces;
* considering frontend performance;
* testing and verifying their own work;
* keeping code understandable and maintainable;
* raising unclear requirements, design conflicts, or technical concerns instead of silently guessing.

Frontend Engineers are encouraged to explore different architectures, libraries, and engineering approaches when they provide a real benefit to the project.

***Engineering Rule***

***Use the simplest approach that solves the current problem well. Add complexity only when the project actually benefits from it.***

**Technology**

**Technology Guidance:** LSCS projects may use different frontend technologies depending on project requirements.

The following are **common defaults**, not mandatory depen

| Area | Common Default / Guidance |
| ----- | ----- |
| Framework | React / Next.js |
| Language | TypeScript |
| Styling | Tailwind CSS |
| UI Components | shadcn/ui or project design system |
| Server Data | Framework-native fetching or TanStack Query when useful |
| Local State | React state |
| Shared Client State | Context, Zustand, or another appropriate solution |

Projects are **not required to install or use every library above**.

*For example:*

* *Simple local state → React useState*
* *Shared application state → Context / Zustand if justified*
* *API/server data requiring caching and refetching → TanStack Query may be appropriate*
* *Simple form → normal React form handling may be enough*
* *Large validated form → React Hook Form \+ Zod may be useful*

**Architecture**

Projects may use **feature-based, route-based, domain-based, component-driven**, or other reasonable structures.

**Consistency and maintainability** within the project matter more than following a specific architecture.

Patterns such as Atomic Design, Container/Presentational, or other architectural approaches may be used when useful but are not mandatory LSCS standards.

Feature-specific code should generally remain close to the feature that owns it. Shared components, utilities, and types should become global only when they are genuinely reused.

**Frontend Engineering Standards**

1. ## **Components**

Frontend components should have a clear purpose and remain easy for other engineers to understand.

Frontend Engineers should:

* reuse existing components when appropriate;
* avoid duplicating equivalent UI;
* extract reusable components when meaningful reuse exists;
* keep component APIs simple and understandable;
* use typed props and data structures;
* avoid unnecessary abstractions for hypothetical future use.

Do not split components merely to satisfy a pattern. Split them when doing so improves readability, reuse, testing, or maintainability.

2. ## **State & Data**

| Use the smallest state solution appropriate for the problem Local component state → React state Shared application state → Context, Zustand, or another appropriate solution Server/API data → Framework data fetching or TanStack Query when useful Shareable filters/search values → Consider URL state | Avoid: storing the same information in multiple places; unnecessary global state; excessive data fetching; fetching the same data repeatedly when it can reasonably be reused. |
| ----- | ----- |

Relevant API-driven interfaces should handle: **Loading → Error → Empty → Success**

**UI & Product Design**

Frontend implementation should follow approved Product Design work when applicable.

Frontend Engineers should not silently change important:

* user flows;
* interaction behavior;
* visual hierarchy;
* responsive behavior.

When technical constraints affect a design:

Frontend Engineer → Project Tech Lead \+ Product Designer → Agree on solution

Frontend Engineers are encouraged to suggest improvements, but Product Design owns design decisions and the Project Manager owns product requirements.

**Responsive Design & Accessibility**

Interfaces should function properly across the devices relevant to the project.

Frontend Engineers should:

* verify layouts at relevant mobile and desktop sizes;
* avoid unnecessary horizontal overflow;
* ensure controls remain usable on smaller screens;
* allow layouts to reflow instead of relying heavily on fixed dimensions.

Accessibility should be considered during implementation, not only after development.

Where applicable:

* use semantic HTML;
* associate form inputs with labels;
* support keyboard interaction;
* preserve visible focus states;
* provide appropriate alternative text for meaningful images;
* provide understandable validation and error messages;
* do not rely only on color to communicate important information;
* use buttons for actions and links for navigation.

Projects are not expected to support every device or accessibility scenario perfectly, but obvious accessibility problems should not be knowingly introduced.

**Performance**

Frontend performance should be considered without introducing unnecessary optimization complexity.

***Performance Rule***

***Measure actual problems before optimizing. Avoid premature optimization.***

Frontend Engineers should consider the following where relevant:

| Client-Side Work Avoid shipping unnecessary JavaScript. For frameworks such as Next.js, use server-side functionality where appropriate and client-side components when interaction, browser APIs, or client state require them. Do not make an entire page client-side when only a small part requires interaction. Loading & Bundles Where useful: lazy-load large or rarely used features; code-split heavy functionality; avoid unnecessarily large dependencies; remove unused dependencies; avoid loading functionality before users need it. Heavy editors, maps, charts, videos, or similar functionality may be loaded only when required. Images & Media use appropriate image sizes; use optimized image formats where supported; lazy-load non-critical images; avoid serving extremely large images for small display areas; reserve image dimensions where possible to reduce layout shifting.  | Network & Data Avoid unnecessary requests and request waterfalls. Where appropriate: fetch independent requests concurrently; cache reusable server data; paginate large datasets; debounce frequent search requests; avoid repeatedly requesting identical data. Rendering Avoid unnecessary expensive rendering. Watch for: very large lists; unnecessary repeated renders; expensive calculations during every render; duplicated state; updating large parts of the interface for unrelated changes. Do not add memoization such as `useMemo`, `useCallback`, or similar techniques everywhere by default. Use them when they solve an actual performance or architectural problem. Performance Verification For important pages or user flows, engineers may use: Browser DevTools; Lighthouse; Network and Performance tools; framework performance tools; Core Web Vitals such as LCP, INP, and CLS.  |
| :---- | :---- |

Projects do not need perfect scores. The goal is to prevent obvious performance regressions and poor user experiences.

**Reliability & Security**

Frontend interfaces should fail gracefully instead of leaving users with broken or unexplained states.

Frontend Engineers must:

* provide understandable feedback when important operations fail;
* avoid exposing private credentials or secrets in client-side code;
* avoid leaving unnecessary sensitive information in logs or error messages;
* treat client-side validation as user-experience assistance, not as a security boundary.

Authentication, authorization, and security-sensitive validation must be enforced by the appropriate backend systems.

**Naming Conventions**

Components → `PascalCase`
Functions / Variables → `camelCase`
Hooks → `useSomething`
Folders → `kebab-case`
Tests → `*.test.ts(x)` or `*.spec.ts(x)`

Projects may establish additional naming conventions as long as they remain internally consistent.

ation when deeper domain expertise is required. LSCS\_Project\_Manager\_Tech\_Lead\_…

***Golden Rule***

## ***Build the simplest frontend that solves the problem well, remains understandable to the team, and provides a good experience for the user***
