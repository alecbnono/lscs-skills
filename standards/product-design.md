<!-- Copied from https://animo.li/product-design-manual (Google Doc 1795H7PWyfUDVmjqELoJQZVM25_5DcY-Js74LDHzGVrg). Edit the Doc, not this file. -->

| La Salle Computer Society Code Contribution Guidelines *V2.0.0 \-  October 2026 \- 41st LSCS* | ** |
| :---- | ----: |

---

**Understand the user. Design the simplest experience that solves the problem. Make it clear enough to build and validate with real users.**

This manual defines the minimum Product Design and UI/UX standards for Technology Division projects. It does not require one tool, design process, or methodology. Product Designers may choose the approach that best fits the project as long as the result is usable, accessible, understandable, and implementable.

**Product Design**

Product Designers translate product requirements and user needs into clear interfaces and experiences.

* They are responsible for understanding users and requirements, defining flows and interactions, producing appropriate design artifacts, collaborating with Product Management and Engineering, validating implemented designs on staging, and facilitating user testing when useful.

**Design Rule**

**Design for the user and the problem, not simply for the appearance of the screen.**

**1\. Tools & Design Process**

Product Designers may use any tools that help them work effectively, including Figma, FigJam, wireframing/prototyping tools, AI-assisted tools, and other appropriate software.

The designer remains responsible for evaluating the final output regardless of the tool used.

**Design Fidelity**

Use the level of fidelity appropriate to the work:

* **Low-Fidelity** → wireframes, rough layouts, workflows, early concepts
* **High-Fidelity** → polished interfaces, components, responsive layouts, and implementation-ready states

Projects may move directly to high-fidelity designs when requirements are already clear.

Do not create low-fidelity work simply because a process says it must exist.

**Typical Workflow**

**\[DESIGN\] Issue → Understand Requirement → Flow/Wireframe if useful → Design → Align with PM \+ Engineering → Ready for Implementation**

The amount of design work should match the complexity of the feature:

* **New product / major flow** → should include some research or validation where practical
* **Normal feature** → research, wireframes, or prototypes when useful
* **Trivial change** → no formal research or wireframes required

**2\. Design Standards**

Designs should prioritize usability, consistency, accessibility, responsive behavior, and clear system feedback.

Where relevant, consider:

* **Usability:** Users understand where they are, what they can do, and what happened after an action.
* **Consistency:** Reuse existing components and interaction patterns when appropriate.
* **Responsive Design:** Consider relevant mobile and desktop experiences.
* **Interface States:** Account for relevant Loading, Empty, Error, Success, Disabled, or other states.
* **Accessibility:** Follow practical WCAG AA principles such as readable contrast, understandable labels, clear controls, visible interaction states, and not relying solely on color.

Not every screen requires every possible state or breakpoint. Design what is relevant to the product.

**3\. Collaboration & Handoff**

Product Designers own normal UX/UI design decisions, but design should be developed with the project team rather than in isolation.

| Role | Consult For |
| :---- | :---- |
| Project Manager | Requirements, users, priorities, acceptance criteria |
| Project Tech Lead | Technical feasibility, constraints, dependencies |
| Frontend Engineer | Implementation details, responsive behavior, existing components |

The PM owns product requirements and scope. The Product Designer owns design decisions. The Tech Lead owns technical direction.

Product Designers should not silently change product requirements, and Frontend Engineers should not silently change important design decisions.

**Design Issues**

Use:

**\[DESIGN\] \<Short Description\>**

Examples:

* **\[DESIGN\]** Design event availability flow
* **\[DESIGN\]** Improve mobile navigation

Issues should explain what needs to be designed, the intended user/problem, and what counts as complete.

**Ready for Implementation**

Before handing work to Frontend Engineering, provide enough context to remove important ambiguity.

* Where relevant, include: approved screens · user flow · responsive behavior · interactions · important states · assets · implementation notes.
* Not every issue requires all of these.

**Handoff Rule**

**The goal is not perfect documentation. The goal is to make the intended experience clear enough to implement correctly.**

**4\. Implementation Validation**

Product Design responsibility does not end after handoff.

****

Product Designers review the deployed feature on staging before production when applicable.

Check whether:

* the implementation preserves the intended experience;
* responsive layouts and interactions work correctly;
* important interface states are present;
* there are major usability, accessibility, or visual issues.

If changes are needed, raise the appropriate \[DESIGN\] or \[FRONTEND\] issue and return it through the normal development workflow.

**Validation Rule**

**Validate design intent and user experience, not arbitrary pixel perfection.**

**5\. User Testing & Iteration**

Product Designers facilitate user testing when it provides meaningful value.

* **New product / major flow** → user testing or research is recommended
* **Normal feature** → test when useful
* **Minor change** → generally unnecessary

User testing should remain practical. Observe whether users understand the product, can complete important tasks, and encounter confusion or friction.

**Lightweight Documentation**

Keep a simple record:

* **Feature:** Event Availability
* **Users Tested:** 4 students
* **Task:** Submit availability
* **Findings:** Save button was difficult to notice; mobile controls felt small.
* **Action:** Create issues for the necessary improvements.

No formal research paper or statistical analysis is required unless the project specifically needs it.

After testing:

**Feedback → Product Designer \+ PM Review → Immediate Issue / Backlog / Defer / Out of Scope**

The PM determines priority and scope. Product Design helps evaluate the UX impact.

**Design Organization & Escalation**

Keep approved designs easy to locate and clearly distinguish current work from experiments or outdated versions. Use understandable names so engineers can identify what should be implemented.

No organization-wide Figma structure is required.

Normal design decisions belong to the Product Designer. Unresolved or significant Product Design/UX concerns may be escalated to the VP Design & Interface. The VP does not need to approve every design.

**Golden Rule**

**Understand the problem. Design the simplest experience that solves it. Make the intended behavior clear enough to build. Validate the real implementation with users.**
