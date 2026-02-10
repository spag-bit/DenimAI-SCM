---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
lastStep: 14
completedAt: 2026-02-09
inputDocuments:
  - prd.md
  - architecture.md
  - epics.md
---

# UX Design Specification - Denim AI Supply Chain Manager

**Author:** spagbit
**Date:** 2026-02-09

---

## Executive Summary

### Project Vision

Denim AI Supply Chain Manager is an intelligent, AI-powered SaaS platform purpose-built for denim garment manufacturing. It replaces three fragmented manual processes -- color matching, defect inspection, and production planning -- with a single unified platform powered by computer vision (YOLOv8), LAB color space analysis (CIEDE2000), and XGBoost prediction.

What sets this platform apart is that it goes beyond reactive analysis. With **Formula Simulation**, color lab technicians can digitally predict what a recipe will produce *before* committing chemicals and machine time. With **Expected vs Actual Closed-Loop Validation**, every simulation becomes a learning opportunity -- the system compares predicted outcomes against real production results, building accuracy over time. This transforms the Color Lab from a comparison tool into a **predictive, self-improving system**.

The platform serves five distinct user personas across the factory hierarchy -- from QC inspectors on the floor to operations managers overseeing multi-factory trends -- through a consistent, AI-native experience built on glassmorphism aesthetics and human-in-the-loop interaction principles.

### Target Users

| User | Role | Core Need | Tech Comfort | Primary Context |
|---|---|---|---|---|
| **Fatima** | QC Inspector | Fast, accurate defect detection replacing eye strain and manual inspection | Moderate -- daily tool user | Factory floor workstation, variable lighting |
| **Carlos** | Color Lab Technician | Objective shade matching, recipe generation, simulation before production, and validation after | Moderate-High -- precision-oriented | Color lab, controlled environment, desktop |
| **Amara** | Production Planner | Data-driven delivery predictions with what-if scenario modeling | High -- analytical, spreadsheet power user | Office desk, planning context |
| **David** | Factory Supervisor | Real-time floor visibility, alert response, line management | Moderate -- action-oriented | Walking the floor + office desk |
| **Nadia** | Admin/Ops Manager | Cross-factory trends, reporting, oversight, ROI tracking | High -- strategic thinker | Office, reporting/review context |

### Key Design Challenges

1. **Trust Calibration for AI Predictions** -- Users must trust simulation output enough to act on it (commit a physical batch), but not so much they skip validation. The UI must communicate confidence levels honestly, making the system feel like a knowledgeable partner, not an infallible oracle.

2. **Factory Floor Conditions** -- Variable lighting affects photography quality for uploads. Users may have limited screen space, dirty hands, or be wearing gloves. The interface must be forgiving with large touch targets, high contrast, and generous error tolerance.

3. **Multi-Module Cognitive Load** -- Five distinct modules (Color Lab, QC, Delay Predictor, Dashboard, Alerts) serving five different personas at different skill levels. The UX must feel like ONE platform, not five separate tools bolted together.

4. **Simulation-to-Validation Temporal Gap** -- A formula is simulated today, the physical batch runs tomorrow or next week. The UX must maintain context continuity across this time gap so Carlos can easily find, resume, and validate pending simulations.

5. **Screen Color vs Physical Fabric** -- Simulated color predictions displayed on screen will never be pixel-perfect representations of physical denim. The UX must manage this expectation transparently, using Delta E values and confidence scores rather than relying solely on visual swatch fidelity.

### Design Opportunities

1. **AI Confidence as First-Class UI** -- Making confidence scores, prediction ranges, and accuracy feedback into a consistent design language across ALL modules (not just simulation). Every AI result carries a visible trust signal.

2. **Progressive Learning Visibility** -- Showing the system getting smarter over time: "Simulation accuracy: 91% this month, up from 78% at launch." This builds long-term trust and demonstrates ROI to stakeholders like Nadia.

3. **Predict-Before-Produce Paradigm** -- The simulation capability enables a signature UX moment: the technician sees the predicted output, adjusts parameters digitally, and only commits to production when confident. This could reduce lab-dip rounds from 6 to 1-2.

4. **Consistent Module Grammar** -- The toolbar-tab + two-panel layout from the mockups (Analyze/Compare/Formula/Simulate) is a reusable structural pattern. Every module speaks the same visual language, reducing learning curve across roles.

5. **Human-in-the-Loop as Competitive Moat** -- ROI selection, parametric tuning, and pre-processing controls make users feel empowered rather than replaced. The AI assists; the human decides.

## Core User Experience

### Defining Experience

**"Upload, Analyze, Predict, Validate"** -- the system sees what you cannot and learns from what you do.

The core interaction loop shared across all modules is **image upload → AI analysis → actionable result**. This loop powers QC defect detection, shade comparison, and recipe generation. It must feel instant, transparent, and trustworthy every time.

For the Color Lab specifically, the experience extends into a predictive cycle: **Simulate → Produce → Validate → Learn**. Carlos doesn't just compare what was produced -- he predicts what will be produced, commits when confident, and validates after production. Each validation makes the system smarter. This predict-before-produce paradigm is the platform's signature differentiator.

The secondary core action is **monitoring and responding** -- David checking the dashboard, Nadia reviewing trends, anyone acknowledging alerts. This is consumption-oriented, not upload-oriented, and must feel like a calm, informative cockpit rather than a noisy control room.

### Platform Strategy

| Dimension | Decision | Rationale |
|---|---|---|
| **Primary Platform** | Desktop-first web application | Factory office workstations are the primary context for Color Lab and Planning |
| **Mobile Support** | Full mobile phone support in MVP | QC inspectors, supervisors, and floor users need phone access for photography and quick checks |
| **Input Method** | Mouse/keyboard (desktop), touch (mobile/tablet) | All interactive elements must meet 44px minimum touch targets |
| **Offline** | Not required for MVP | Factory environments have WiFi; graceful degradation when ML services are temporarily unavailable |
| **Camera Integration** | Native device camera via browser for mobile uploads | Mobile users photograph fabric directly; desktop users upload from files or connected cameras |
| **Responsive Approach** | Desktop-first, mobile-adaptive | Full functionality on desktop; prioritized feature set on mobile with optimized layouts |

**Mobile MVP Scope**: All modules accessible on mobile. Upload and view results for Color Lab and QC. Dashboard and alerts fully functional. Parametric tuning (simulation sliders) adapted for touch with larger controls. Complex multi-panel views collapse to single-column with tab switching.

### Effortless Interactions

1. **Image Upload** -- Drag-and-drop on desktop, single-tap camera capture on mobile. The scanning overlay animation begins immediately on drop/capture, providing instant feedback that the system is working. No intermediate confirmation screens.

2. **Module Mode Switching** -- Toolbar tabs (Analyze/Compare/Formula/Simulate) swap the right-side panel content instantly with no page reload. The left panel (input/upload) persists, maintaining context. On mobile, tabs become a horizontal scrollable strip.

3. **Simulation Parameter Tuning** -- Debounced live preview: client-side color approximation updates instantly as sliders move, full backend simulation fires after ~300ms of inactivity. The user feels real-time responsiveness without performance cost.

4. **Pending Validation Discovery** -- A badge on the Color Lab sidebar icon passively shows the count of simulations awaiting validation. Carlos sees it on login without searching. One tap opens the pending queue.

5. **Result Comparison** -- Side-by-side panels for expected vs actual, master vs production, or before vs after. Swipe to toggle on mobile. Delta E annotations appear per-zone automatically.

6. **Alert Response** -- Alerts surface in the sidebar and dashboard. Acknowledge with one click, resolve with one click. No navigation required to respond to urgent items.

### Critical Success Moments

1. **"The AI sees what I missed"** -- Fatima uploads a fabric image, and within 3 seconds, the system highlights a slub defect she hadn't noticed. This is the moment QC inspectors become believers. *If this takes longer than 3 seconds or misses obvious defects, trust is broken.*

2. **"I can see the future"** -- Carlos adjusts simulation parameters, and the predicted color swatch materializes on screen with a 92% confidence score. He knows what the batch will look like before committing chemicals. *If the prediction feels unreliable or the confidence score is unclear, the feature loses its value.*

3. **"It matched"** -- Carlos uploads the actual production result, the system compares it to his simulation, and Delta E comes back at 1.1 across all zones -- VALIDATED. The closed loop completes. *If connecting back to the original simulation is difficult (temporal gap problem), this moment never happens.*

4. **"I caught it in time"** -- Amara sees a HIGH risk prediction with 4 days past deadline. She adjusts two parameters, re-runs, and the estimate drops to safe range. A disaster averted with data, not gut feeling. *If the risk factors aren't actionable or the what-if re-run is cumbersome, planners revert to spreadsheets.*

5. **"Everything in one place"** -- David opens the dashboard at 7 AM and sees all 14 lines, active alerts, and quality trends without clicking into five different tools. *If the dashboard feels like a collection of disconnected widgets rather than a unified operations view, the platform fails its integration promise.*

### Experience Principles

1. **Prediction Before Production** -- The system should always offer a preview, prediction, or simulation before the user commits to a physical or irreversible action. This applies to formula simulation, delay what-if scenarios, and even QC recommendations.

2. **Trust Through Transparency** -- Every AI result carries a visible confidence signal. Show what the system knows, what it doesn't, and how accurate it has been historically. Never present a prediction as certainty.

3. **Consistent Module Grammar** -- Every module follows the same structural pattern: sidebar navigation → toolbar tabs → two-panel layout (input left, results right). A user who learns one module can navigate any module. On mobile, this collapses to tab-switching single panels.

4. **Factory-Floor Forgiving** -- Large touch targets (44px+), high contrast on dark backgrounds, generous error tolerance, and undo where possible. The interface assumes imperfect conditions: glare, dirty screens, distracted users, phone in one hand.

5. **The AI Assists, You Decide** -- Every automated action has a human decision point. The system suggests recipes, highlights defects, and predicts delays -- but Carlos commits the batch, Fatima marks the quarantine, and Amara reassigns the order. The user is always in command.

## Desired Emotional Response

### Primary Emotional Goals

| Emotional Goal | Description | Why It Matters |
|---|---|---|
| **Calm Confidence** | "I know exactly where things stand." The platform provides clarity without noise, certainty without arrogance. | Factory environments are already stressful. The tool should reduce anxiety, not add to it. |
| **Quiet Empowerment** | "I'm better at my job because of this." The system amplifies human capability without demanding attention. | Adoption depends on users feeling enhanced, not replaced or overwhelmed by technology. |
| **Professional Trust** | "I can act on what this tells me." Users trust AI results enough to commit resources -- chemicals, machine time, production decisions. | Simulation and prediction features are worthless if users don't trust the output enough to act. |

**The emotional signature of Denim AI SCM is calm intelligence** -- the tool doesn't shout, flash, or demand. It quietly surfaces what matters, shows its confidence level, and lets the user decide. It feels like having an expert colleague looking over your shoulder, not a machine giving orders.

### Emotional Journey Mapping

| Stage | Emotion | Design Implication |
|---|---|---|
| **First Discovery** | Curiosity + Approachability | The midnight blue aesthetic should feel inviting, not intimidating. Onboarding should reveal capability progressively, not overwhelm with features. |
| **First Upload** | Anticipation → Satisfaction | The scanning overlay builds anticipation. Results appearing quickly (< 3s) converts anticipation into satisfaction. A slow or empty response kills the moment. |
| **Core Analysis** | Focused Clarity | During active work (comparing shades, reviewing defects), the UI should fade into the background. The data and results are the star, not the interface. |
| **Simulation Commit** | Measured Confidence | When Carlos clicks "Run Batch" based on a simulation, he should feel informed confidence -- not blind faith. The confidence score and historical accuracy data support this. |
| **Validation (Match)** | Quiet Pride | Delta E < 2.0 across all zones. The system confirms the prediction was right. This should feel like a professional accomplishment, not a celebration -- a firm green indicator and a clean "VALIDATED" label. |
| **Validation (Mismatch)** | Constructive Curiosity | Delta E deviation detected. Instead of failure anxiety, the tone is diagnostic: "Here's where it diverged, here's what likely caused it, here's what to adjust." The system learns from this too. |
| **Error / Failure** | Severity-Dependent Response | See Severity-Driven Emotional Tone below. |
| **Returning User** | Familiar Efficiency | Returning to the platform should feel like picking up a well-worn tool. Pending validations surface automatically. Recent work is visible. No re-orientation needed. |

### Severity-Driven Emotional Tone

| Severity | Emotional Tone | Visual Treatment | Example |
|---|---|---|---|
| **Info / Low** | Constructive & Educational | Subtle cyan indicator, conversational language | "Zone 3 showed a 0.8 Delta E deviation. Consider extending enzyme wash by 5%." |
| **Warning / Medium** | Attentive & Guiding | Amber indicator, clear but calm language | "Machine efficiency on Line 4 dropped below 80%. Review maintenance schedule." |
| **Critical / High** | Urgent & Action-Oriented | Red indicator, direct imperative language, elevated visibility | "Critical: 3 structural tears detected on Roll #12. High severity -- batch quarantine recommended." |

The key principle: **never panic the user, but never hide a problem.** Low-severity issues educate. Medium issues guide. Critical issues demand action with clear next steps.

### Micro-Emotions

| Micro-Emotion Pair | Target State | Design Approach |
|---|---|---|
| **Confidence vs. Skepticism** | Confidence, earned gradually | Show confidence scores on every AI result. Show historical accuracy trends. Never claim 100% certainty. Let trust build through validated predictions. |
| **Accomplishment vs. Frustration** | Accomplishment through the system | When a simulation validates, frame it as the user's success. When it doesn't match, frame it as data the system will learn from -- not a user error. |
| **Focus vs. Distraction** | Deep focus during analysis | Minimize notifications and animations during active work. Alerts badge quietly in the sidebar, not as popups. The scanning overlay is the only animation, and it signals "processing," not "look at me." |
| **Mastery vs. Confusion** | Progressive mastery | Consistent module grammar means learning one module teaches all modules. Tooltips on first use, hidden after. Complexity reveals itself through progressive disclosure, not upfront overload. |
| **Calm vs. Anxiety** | Calm clarity | The dashboard should feel like a mission control center at cruising altitude -- everything is visible, nothing is alarming unless it needs to be. The midnight blue palette reinforces calm. |

### Design Implications

| Emotion | UX Design Approach |
|---|---|
| **Calm Intelligence** | Midnight blue palette with muted glassmorphism. No gratuitous animations. Typography is clean and professional. Data speaks; the UI listens. |
| **Quiet Empowerment** | Results appear prominently. Controls are accessible but not pushy. The system suggests; the user confirms. Parametric tuning sliders feel like precision instruments, not toys. |
| **Professional Trust** | Confidence gauges on every AI result. Historical accuracy visible (e.g., "Based on 47 validated simulations, accuracy: 89%"). Transparent about limitations. |
| **Severity-Appropriate Urgency** | Info/low: subtle inline indicators. Warning/medium: amber badges that persist until acknowledged. Critical/high: red alerts with sound option and action buttons. Escalation is visual, never emotional manipulation. |
| **Constructive Failure** | Mismatches show deviation data with corrective suggestions, not error messages. The language is diagnostic ("deviation detected in Zone 3") not judgmental ("simulation failed"). |

### Emotional Design Principles

1. **Calm Over Flashy** -- The futuristic aesthetic serves clarity, not spectacle. Glassmorphism creates depth and hierarchy, not distraction. Neon accents are reserved for status indicators (PASS/FAIL/WARNING), not decoration.

2. **Earn Trust, Don't Demand It** -- Trust is built through accumulated accuracy, not bold claims. Every validated simulation that matches production adds to the user's confidence. The system tracks and surfaces this trust history.

3. **Severity Drives Tone** -- The emotional register of every notification, result, and feedback element is calibrated to severity. Info educates. Warnings guide. Criticals demand action. Never escalate tone beyond what the situation warrants.

4. **Frame Failure as Learning** -- When predictions don't match reality, the system frames it as calibration data: "This deviation helps improve future predictions." The closed-loop validation feature makes failure productive rather than demoralizing.

5. **Respect the User's Flow** -- During active analysis work, the UI is invisible. Notifications queue silently. Animations are functional (scanning overlay = processing), never decorative. The user's focus on their task is sacred.

## UX Pattern Analysis & Inspiration

### Inspiring Products Analysis

#### 1. Grafana -- Operations Dashboard Benchmark

**Why it matters for Denim AI SCM:** Grafana is the gold standard for how operations teams monitor complex systems. David's dashboard experience and Nadia's trend analysis directly mirror Grafana use cases.

**Key UX Strengths:**
- **Progressive disclosure**: Clean default view, infinite drill-down for power users. Frontline workers get simplicity; engineers get depth.
- **Customizable density**: Users choose compact vs spacious layouts. Factory floor tablets need bigger targets; planner desks show more data.
- **Alert philosophy**: Green/yellow/red states are instant -- you don't need to read to understand status. Critical for shop floor scenarios.
- **Time-based navigation**: Intuitive time-scrubbing for comparing states across periods. Directly applicable to defect trend analysis and production efficiency charts.

#### 2. Google Lens -- AI Visual Analysis Benchmark

**Why it matters for Denim AI SCM:** Google Lens is the interaction model non-technical users already understand for "point at something, get AI analysis." Fatima's QC workflow and Carlos's shade analysis mirror this pattern exactly.

**Key UX Strengths:**
- **Zero learning curve**: Point camera, get results. No modes, no configuration. Lab techs start immediately.
- **Feedback speed**: Results appear while still pointing. Real-time feedback is crucial for physical inspection tasks.
- **Confidence through visual confirmation**: Bounding boxes and highlights show the AI's reasoning. Users trust it because they can see *why*. Critical for defect detection buy-in.
- **Graceful failure**: Shows multiple options when uncertain rather than forcing a single answer. Reduces false confidence.

#### 3. Linear -- Modern SaaS Benchmark

**Why it matters for Denim AI SCM:** Linear sets the bar for what "fast and clean" feels like in modern SaaS. It proves you can be powerful AND simple -- the antidote to bloated MES systems.

**Key UX Strengths:**
- **Keyboard-first, but touch-friendly**: CMD+K for power users, generous click targets for everyone. Planners fly; floor workers tap confidently with gloves.
- **Instant feedback**: Every action feels immediate. Aggressive caching and optimistic UI updates. Sets user expectations for "modern."
- **Purposeful minimalism**: Strips away everything non-essential to the current task. Proves complexity and simplicity can coexist.
- **Triple-reinforced status**: Color + position + text for status indicators. Works in bad lighting, for colorblind users, and on small screens.

### Transferable UX Patterns

**Navigation & Information Architecture:**

| Pattern | Source | Application in Denim AI SCM |
|---|---|---|
| **Progressive disclosure** | Grafana | Dashboard shows summary cards by default. Click to drill into module detail. Supervisor sees overview; admin sees granular trends. Parametric tuning reveals advanced parameters behind an expander. |
| **Time-scrubbing** | Grafana | Production efficiency charts, defect trend analysis, and simulation accuracy history all use a consistent time-range selector (7D/30D/3M). Drag-to-zoom on charts. |
| **CMD+K command palette** | Linear | Power users (Amara, Nadia) can jump to any module, search inspections, or find simulations via keyboard shortcut. Not required for basic use. |

**Interaction & Feedback:**

| Pattern | Source | Application in Denim AI SCM |
|---|---|---|
| **Point-and-analyze** | Google Lens | Mobile QC: open camera, frame fabric, tap capture. Results overlay immediately. No file picker, no upload screen. The camera IS the interface on mobile. |
| **Visual reasoning confirmation** | Google Lens | Defect bounding boxes with type labels. Color zone highlights with Delta E annotations. Users see exactly what the AI is seeing and why it reached its conclusion. |
| **Optimistic UI updates** | Linear | When Carlos adjusts a simulation slider, the predicted swatch updates immediately (client-side approximation) before the backend confirms. When Fatima uploads, the scanning overlay begins instantly -- no waiting for server acknowledgment. |
| **Debounced live preview** | Grafana | Simulation parameter tuning: instant visual feedback on slider drag, full backend calculation after 300ms pause. Same pattern Grafana uses for its query editor preview. |

**Status & Alert Design:**

| Pattern | Source | Application in Denim AI SCM |
|---|---|---|
| **Instant color-coded status** | Grafana | PASS (green), WARNING (amber), FAIL (red) visible without reading text. Applied to shade comparison zones, quality scores, risk levels, alert severity. |
| **Triple reinforcement** | Linear | Every status uses color + icon + text label. Delta E results show green circle + checkmark + "PASS". Works in bad lighting, for colorblind users, on small screens. |
| **Graceful uncertainty** | Google Lens | When simulation confidence is below threshold, show the result with a clear "low confidence" indicator and suggest manual review rather than forcing a binary PASS/FAIL. |

**Layout & Density:**

| Pattern | Source | Application in Denim AI SCM |
|---|---|---|
| **Purposeful minimalism** | Linear | Each module shows only what's needed for the current task. The two-panel layout keeps input (left) and results (right) separated. No sidebar clutter during active analysis. |
| **Density adaptation** | Grafana | Desktop shows full two-panel layout with dense result tables. Mobile collapses to single panel with tab switching. Tablet gets an intermediate density. |

### Anti-Patterns to Avoid

| Anti-Pattern | Why It's Dangerous | Our Mitigation |
|---|---|---|
| **Black-box AI** | Showing "FAIL" without explaining why destroys trust. Users won't act on results they can't verify. | Always show the AI's reasoning: bounding boxes for defects, per-zone Delta E for shade comparison, risk factor breakdown for delay predictions. (Google Lens pattern) |
| **Modal overload** | Confirmation dialogs for every action slow down factory workflows where speed matters. "Are you sure?" fatigue leads to users clicking through without reading. | Reserve modals for truly destructive actions (delete, quarantine). All other actions use optimistic inline feedback with undo capability. (Linear pattern) |
| **Dashboard widget soup** | Cramming every metric onto one screen creates noise, not insight. Users can't find what matters. Typical of legacy MES systems. | Curated default dashboard with progressive drill-down. Summary cards surface the 4-5 most important metrics. Details available one click deeper. (Grafana pattern) |
| **Configuration-before-action** | Forcing users to set up profiles, preferences, or calibration before they can do anything. Kills first-use momentum. | Carlos can upload and compare on first login. Configuration is optional and discovers itself progressively. Defaults work out of the box. (Google Lens pattern) |
| **Alert fatigue** | Every event generating a notification desensitizes users to critical alerts. When everything is urgent, nothing is. | Only high-severity events generate active alerts. Info-level events log silently. Warning-level events badge in sidebar. Critical events elevate visually. Severity-driven tone from Step 4. |
| **Premature precision** | Showing 6 decimal places on a Delta E reading when the practical threshold is 2.0. Over-precision creates false confidence and cognitive noise. | Display Delta E to 1 decimal place in results. Full precision available in expandable detail view. Match the display precision to the decision precision. |

### Design Inspiration Strategy

**What to Adopt Directly:**

| Pattern | Source | Rationale |
|---|---|---|
| Green/amber/red instant status | Grafana | Universal, works under factory conditions, supports colorblind users with triple reinforcement |
| Visual AI reasoning (bounding boxes, zone highlights) | Google Lens | Builds trust by showing the AI's work, not just its conclusion |
| Optimistic UI with undo | Linear | Factory workflows need speed; confirmations create friction |
| Time-range selector (7D/30D/3M) | Grafana | Consistent pattern for all historical/trend views across modules |

**What to Adapt for Our Context:**

| Pattern | Source | Adaptation |
|---|---|---|
| Point-and-analyze camera | Google Lens | Adapt for mobile QC and Color Lab uploads. On desktop, this becomes drag-and-drop. The scanning overlay replaces Google Lens's real-time preview with a processing animation suited to batch analysis. |
| CMD+K command palette | Linear | Implement for power users (Amara, Nadia) but make it discoverable, not required. Factory floor users may never use it -- the sidebar and toolbar are their primary navigation. |
| Progressive disclosure drill-down | Grafana | Adapt depth levels: Level 1 = dashboard cards, Level 2 = module summary, Level 3 = individual result detail. Keep drill-down to max 3 levels to avoid losing factory users. |
| Density adaptation | Grafana | Map to our breakpoints: Desktop = full density, Tablet = medium density, Mobile = minimal density with tab-switching. Device determines density automatically. |

**What to Avoid:**

| Anti-Pattern | Conflicts With |
|---|---|
| Configuration-before-action gates | Experience Principle: Factory-Floor Forgiving |
| Modal confirmations for routine actions | Emotional Goal: Calm Confidence |
| Dashboard widget overload | Experience Principle: Consistent Module Grammar |
| Alert spam for low-severity events | Emotional Principle: Respect the User's Flow |

## Design System Foundation

### Design System Choice

**Tailwind CSS 4.x + shadcn/ui** (Themeable System) -- as specified in the architecture document.

**Why this is the right choice for Denim AI SCM:**

| Factor | Assessment |
|---|---|
| **Speed** | shadcn/ui provides 40+ production-ready components out of the box. No reinventing buttons, dialogs, or tables. |
| **Customizability** | Components are copied into the project, not installed as a dependency. Every pixel is yours to modify. |
| **Aesthetic flexibility** | Tailwind CSS 4.x CSS variables + shadcn/ui's theming system allow deep visual customization without fighting the library. The midnight blue glassmorphism aesthetic is fully achievable. |
| **Accessibility** | shadcn/ui is built on Radix UI primitives, which provide WCAG-compliant keyboard navigation, focus management, and ARIA attributes by default. |
| **Mobile support** | Tailwind's responsive utilities (`sm:`, `md:`, `lg:`) handle the desktop-first mobile-adaptive strategy natively. |
| **Community** | Tailwind CSS and shadcn/ui have massive ecosystems. Problems are solved. Patterns are documented. |

### Implementation Approach

**Custom Variants Strategy** -- Extend shadcn/ui components with variant props rather than creating wrapper components.

```
// Example: Card with glassmorphism variant
<Card variant="glass">...</Card>        // Frosted glass panel
<Card variant="solid">...</Card>        // Opaque midnight blue panel
<Card variant="elevated">...</Card>     // Raised card with glow border

// Example: Button with neon variants
<Button variant="neon-primary">...</Button>   // Neon cyan accent
<Button variant="neon-danger">...</Button>    // Neon red accent
<Button variant="ghost">...</Button>          // Text-only, standard shadcn/ui
```

**Why variants over wrappers:**
- One component API to learn -- consistent with shadcn/ui patterns
- Variants compose naturally with existing shadcn/ui props (size, disabled, etc.)
- Easier to enforce consistency: a `<Card>` is always a `<Card>`, just styled differently
- Simpler component tree in React DevTools for debugging

### Customization Strategy

#### Theme Layer: Tailwind CSS 4.x Custom Properties

The glassmorphism aesthetic is achieved through Tailwind's CSS variable theming system. All colors, effects, and spacing are defined as design tokens:

**Color Tokens (Midnight Blue Palette):**

| Token | Purpose | Approximate Value |
|---|---|---|
| `--background` | App background | Deep midnight blue (#0a1628) |
| `--surface` | Card/panel backgrounds | Dark navy (#0f1d35) |
| `--surface-glass` | Glassmorphism panels | rgba(15, 29, 53, 0.7) + backdrop-blur |
| `--foreground` | Primary text | White/light gray (#f0f4f8) |
| `--muted` | Secondary text | Muted blue-gray (#64748b) |
| `--border` | Default borders | Semi-transparent white (rgba(255,255,255,0.08)) |
| `--border-glass` | Glass panel borders | Semi-transparent white (rgba(255,255,255,0.12)) |

**Semantic Status Tokens (Neon Accents):**

| Token | Purpose | Approximate Value |
|---|---|---|
| `--status-pass` | PASS / Success / Validated | Neon green (#00ff88) |
| `--status-fail` | FAIL / Error / Critical | Neon red (#ff3366) |
| `--status-warning` | WARNING / Medium severity | Neon amber (#ffaa00) |
| `--status-info` | Info / Processing / AI active | Neon cyan (#00d4ff) |
| `--status-predicted` | Simulated/predicted data | Softer cyan (#00d4ff at 60% opacity) |

**Effect Tokens (Glassmorphism):**

| Token | Purpose | Value |
|---|---|---|
| `--glass-blur` | Backdrop blur intensity | backdrop-blur(12px) |
| `--glass-bg` | Glass panel background | rgba(15, 29, 53, 0.7) |
| `--glass-border` | Glass panel border | 1px solid rgba(255,255,255,0.12) |
| `--glow-primary` | Neon glow on interactive elements | 0 0 20px rgba(0, 212, 255, 0.3) |
| `--glow-pass` | Success glow | 0 0 20px rgba(0, 255, 136, 0.3) |
| `--glow-fail` | Error glow | 0 0 20px rgba(255, 51, 102, 0.3) |

#### Component Layer: Custom Variants

**shadcn/ui components that need custom variants:**

| Component | Custom Variants | Purpose |
|---|---|---|
| `Card` | `glass`, `solid`, `elevated` | Glassmorphism panels, opaque sections, raised interactive cards |
| `Button` | `neon-primary`, `neon-danger`, `neon-success` | AI action buttons with subtle glow on hover |
| `Badge` | `pass`, `fail`, `warning`, `info`, `predicted` | Status indicators with triple reinforcement (color + icon + text) |
| `Tabs` | `toolbar` | Module toolbar tabs (Analyze/Compare/Formula/Simulate) with active glow indicator |
| `Progress` | `scanning` | Scanning overlay progress animation |
| `Slider` | `parametric` | Precision tuning sliders with value display and neon track fill |

**shadcn/ui components used as-is (with theme tokens):**

Dialog, Input, Select, Table, Tooltip, Avatar, DropdownMenu, Skeleton, Toast, Separator -- these inherit the midnight blue theme via CSS variables and need no custom variants.

#### Distinction Layer: Predicted vs Actual Data

A critical design system concern is visually distinguishing AI predictions from measured actuals:

| Data Type | Visual Treatment |
|---|---|
| **Measured / Actual** | Solid borders, full opacity, firm color fills |
| **Predicted / Simulated** | Dashed borders, 60% opacity accents, subtle "SIM" badge, `--status-predicted` token |
| **Validated** | Solid borders + checkmark icon, green glow border |

This distinction applies everywhere predicted data appears: simulation color swatches, confidence scores, delay prediction estimates.

### Design System Governance

| Principle | Rule |
|---|---|
| **Single source of truth** | All design tokens defined in `tailwind.config.ts`. No hardcoded colors or spacing values in components. |
| **Variant consistency** | Every custom variant is documented with usage guidelines. A `glass` card looks the same everywhere. |
| **Accessibility floor** | Minimum 4.5:1 contrast ratio on all text. Glassmorphism blur must not reduce readability below WCAG AA. Every status uses triple reinforcement (color + icon + text). |
| **Dark-only MVP** | The midnight blue aesthetic is inherently dark-mode. No light theme in MVP. This simplifies the design token set significantly. |

## Defining Interaction Design

### The Defining Experience

**"Drop an image, get AI intelligence back -- then predict what's next and prove you were right."**

This is the sentence users will use to describe Denim AI SCM to colleagues. It captures the full loop: **Upload → Analyze → Simulate → Validate**. Every module participates in this loop at different depths:

| Module | Experience Depth | Core Action |
|---|---|---|
| **QC Inspection** | Upload → Analyze | Drop image → see defects highlighted with confidence scores |
| **Color Lab (Compare)** | Upload → Analyze → Compare | Drop image → see Delta E per zone against master |
| **Color Lab (Simulate)** | Analyze → Predict → Commit | Tune parameters → see predicted output → commit to batch |
| **Color Lab (Validate)** | Upload → Compare → Learn | Upload actual → compare to prediction → system learns |
| **Delay Predictor** | Input → Predict → Adjust | Enter parameters → see risk prediction → what-if adjustments |
| **Dashboard** | Monitor → Respond | View real-time status → acknowledge/escalate alerts |

### User Mental Model

**How each persona currently thinks vs. how the platform shifts their model:**

| Persona | Current Mental Model | New Mental Model |
|---|---|---|
| **Fatima (QC)** | "I look at fabric with my eyes and judgment to find defects. I might miss things when tired." | "I photograph the fabric and the AI shows me what it sees. I make the final call, but I never miss what the AI caught." |
| **Carlos (Color Lab)** | "I dye samples, compare physically under a light box, adjust the recipe, and repeat until it's close enough. 4-6 lab-dip rounds." | "I simulate the recipe digitally, see the predicted color with a confidence score, adjust parameters on screen, and only commit to a physical batch when I'm confident. Then I validate and the system gets smarter." |
| **Amara (Planner)** | "I use spreadsheets and experience to estimate delivery dates. When delays happen, I react." | "The system predicts delays before they happen, shows me the risk factors, and lets me run what-if scenarios to find the best path forward." |
| **David (Supervisor)** | "I walk the floor to know what's happening. I find out about problems when someone tells me." | "I open one dashboard and see every line, every alert, every quality trend. Problems find me before I find them." |
| **Nadia (Admin)** | "I collect reports from multiple sources manually to understand cross-factory performance." | "I see all factory trends in one view, with AI-powered insights showing me where to focus attention." |

### Success Criteria

| Criteria | Metric | Target |
|---|---|---|
| **"This just works"** | Time from image drop to first result visible | < 3 seconds for QC/shade analysis |
| **"I can see the future"** | Time from parameter adjustment to predicted swatch update | < 300ms (client-side approximation) |
| **"It matched"** | Ease of connecting a production result back to its simulation | One tap from pending queue; no manual searching |
| **"I trust this"** | Confidence score visibility | Present on 100% of AI-generated results |
| **"I'm getting better at this"** | System accuracy trend visibility | Accuracy trend visible on Color Lab dashboard |
| **"Everything in one place"** | Modules accessible without leaving the platform | All 5 modules in sidebar, zero external tool switching |

### Novel vs Established Patterns

**Pattern Analysis Summary:**

| Interaction | Pattern Type | Approach |
|---|---|---|
| **Image upload → AI analysis** | Established | Google Lens model: point, capture, get results. Users already understand this pattern from consumer apps. |
| **Parametric simulation tuning** | Novel combination | Combines familiar slider controls (established) with real-time color prediction (novel). The novelty is what the sliders DO, not how they work. |
| **Expected vs Actual validation** | Novel workflow | The closed-loop validation concept is new for most color lab technicians. Must be introduced through familiar comparison UI (side-by-side panels) with the novel element being the system learning from the result. |
| **Pending validation queue** | Established | Notification badge + queue list is a well-understood pattern (email unread count, task management). Applied to the novel context of simulation follow-up. |
| **What-if scenario modeling** | Established with novel data | Form-based parameter input (established) driving ML-powered prediction (novel). The interaction is familiar; the intelligence behind it is new. |
| **Triple-reinforced status** | Established best practice | Color + icon + text for all status indicators. Proven accessibility pattern applied consistently. |

**Teaching Strategy for Novel Patterns:**
- **Formula Simulation**: First-use tooltip explains "Adjust parameters to see predicted output before committing to production." The sliders themselves are familiar -- the concept of digital prediction is the learning curve.
- **Closed-Loop Validation**: When a simulation is committed, the system shows a brief message: "After production, upload the actual result to validate and improve future predictions." The pending queue badge teaches itself through visibility.

### Experience Mechanics

#### Mechanic 1: Image Upload → AI Analysis

**1. Initiation:**
- Desktop: Drag-and-drop onto the left panel, or click the upload zone to open file picker
- Mobile: Tap the camera icon for live capture, or tap the upload zone for gallery selection
- Trigger: The upload zone is always visible in the left panel. No mode selection needed for the initial upload.

**2. Interaction:**
- Image appears in the left panel immediately (optimistic display)
- Scanning overlay animation begins: a subtle cyan line sweeps across the image
- WebSocket connection streams progressive results as the backend processes

**3. Feedback:**
- Scanning overlay shows progress (not a spinner -- directional sweep implies the AI is "looking" at the image)
- First results appear within 3 seconds: bounding boxes for defects, zone annotations for color analysis
- Confidence scores appear per-result (e.g., "Slub defect: 94% confidence")
- A subtle pulse animation on new results draws attention without being disruptive

**4. Completion:**
- Results populate the right panel based on the active tab (Analyze/Compare/Formula)
- Summary card at the top: "3 defects detected" or "Delta E: 1.2 (PASS)"
- User can switch tabs to see different analyses of the same uploaded image
- The image persists in the left panel as context until a new image is uploaded

#### Mechanic 2: Formula Simulation (Parametric Tuning)

**1. Initiation:**
- User navigates to the "Simulate" tab in Color Lab
- A parametric control panel appears with sliders for recipe variables (indigo concentration, wash duration, enzyme level, temperature, etc.)
- Default values pre-populated from the most recent or selected recipe

**2. Interaction:**
- Sliders use touch-friendly controls (44px+ handles, clear value labels)
- Client-side color approximation updates the predicted swatch INSTANTLY as sliders move
- Full backend ML simulation fires after 300ms of slider inactivity (debounced)
- A subtle "recalculating..." indicator appears during backend processing
- Confidence gauge updates with each backend result (e.g., "Prediction confidence: 89%")

**3. Feedback:**
- Predicted color swatch displayed with dashed border + 60% opacity accent + "SIM" badge (predicted data distinction)
- Confidence gauge prominently visible (arc gauge with percentage)
- Historical accuracy note: "Based on 47 validated simulations, model accuracy: 89%"
- If confidence drops below threshold (configurable), amber warning: "Low confidence -- consider manual lab-dip"

**4. Completion:**
- "Commit to Batch" button becomes active when the user is satisfied with parameters
- On commit: system saves the simulation parameters and predicted output as a pending validation record
- User is offered: "Set a reminder to validate this simulation after production?" with time options (Tomorrow, In 3 days, Custom)
- Pending validation count increments on the Color Lab sidebar badge

#### Mechanic 3: Expected vs Actual Validation (Closed Loop)

**1. Initiation (Two entry points -- Queue + Reminder):**
- **Passive (Queue):** Badge on Color Lab sidebar shows pending validation count. One tap opens the pending queue. User selects a simulation to validate.
- **Active (Reminder):** At the user-configured time, a notification appears: "Simulation #47 (Indigo Dark, Feb 7) is ready for validation." Tap navigates directly to that simulation's validation view.
- Both paths arrive at the same validation screen with the original simulation pre-loaded.

**2. Interaction:**
- Side-by-side comparison layout: LEFT = predicted output (dashed border, "SIM" badge), RIGHT = actual upload zone
- User uploads the actual production sample (drag-drop or camera capture on mobile)
- System analyzes the actual sample and generates per-zone color measurements
- Delta E (CIEDE2000) calculated automatically per zone between predicted and actual

**3. Feedback:**
- Per-zone Delta E values appear as annotations on both panels
- Overall comparison result: **VALIDATED** (all zones within threshold) or **DEVIATION DETECTED** (one or more zones exceed threshold)
- VALIDATED: solid green border + checkmark icon + green glow on the comparison card
- DEVIATION: amber/red annotations on divergent zones with magnitude and suggested cause
- Deviation detail expandable: "Zone 3 deviation likely caused by enzyme wash duration variance (+12% vs predicted)"

**4. Completion:**
- Validation record saved. Simulation status changes from "Pending" to "Validated" or "Deviation Detected"
- System feeds the actual vs predicted data back into the ML model for learning
- Accuracy trend updates: "Model accuracy this month: 91% (up from 88%)"
- Pending validation count decrements on sidebar badge
- User sees a brief confirmation: "Validation complete. This data improves future predictions."

#### Mechanic 4: Delay Prediction What-If

**1. Initiation:**
- User navigates to Delay Predictor module
- Parameter form pre-populated with current order details or blank for new scenario
- Key inputs: fabric type, color complexity, order quantity, machine allocation, current workload

**2. Interaction:**
- User fills/adjusts parameters
- "Predict" button triggers XGBoost model
- Results appear in the right panel: estimated delay (days), risk level (LOW/MEDIUM/HIGH), and contributing risk factors with weighted impact

**3. Feedback:**
- Risk level uses triple reinforcement: green/amber/red + icon + text label
- Risk factor breakdown shows which variables contribute most to the prediction (e.g., "Machine utilization: 92% -- HIGH impact on delay risk")
- Each risk factor is actionable: "Reducing order quantity by 15% drops risk from HIGH to MEDIUM"

**4. Completion:**
- User can adjust parameters and re-run for what-if comparison
- Side-by-side comparison of scenarios: "Original: 4 days late (HIGH) → Adjusted: 1 day late (LOW)"
- Save scenario as reference for planning decisions
- Export capability for inclusion in production planning reports

## Visual Design Foundation

### Color System

Fully defined in the Design System Foundation section. Summary of the established palette:

| Layer | Tokens | Purpose |
|---|---|---|
| **Base Palette** | `--background` (#0a1628), `--surface` (#0f1d35), `--surface-glass` (rgba + blur) | Midnight blue depth hierarchy |
| **Semantic Status** | `--status-pass` (#00ff88), `--status-fail` (#ff3366), `--status-warning` (#ffaa00), `--status-info` (#00d4ff) | Neon accent indicators with triple reinforcement |
| **Text** | `--foreground` (#f0f4f8), `--muted` (#64748b) | High-contrast light text on dark backgrounds |
| **Effects** | `--glass-blur`, `--glass-bg`, `--glass-border`, `--glow-*` | Glassmorphism depth and interactive glow |
| **Data Distinction** | Solid (actual) vs dashed + 60% opacity (predicted) | Visual separation of measured vs simulated data |

**Color Accessibility:** All foreground/background combinations meet WCAG AA (4.5:1 minimum). Neon accents are never used as the sole indicator -- triple reinforcement (color + icon + text) ensures colorblind accessibility.

### Typography System

**Primary Typeface: Inter**
- Clean, modern sans-serif optimized for screen readability
- Excellent rendering at small sizes (important for dense data tables)
- Variable font support for precise weight control
- Matches the "calm intelligence" emotional tone -- professional without being cold

**Monospace Typeface: JetBrains Mono**
- Used exclusively for precision data: Delta E values, confidence percentages, batch IDs, recipe parameters, timestamps
- Tabular figures ensure column alignment in data tables
- Distinct from body text, signaling "this is a measured/calculated value"

**Type Scale (8px base unit, 1.25 ratio):**

| Token | Size | Weight | Line Height | Usage |
|---|---|---|---|---|
| `--text-2xl` | 24px | 600 (Semi) | 32px | Page titles, module headers |
| `--text-xl` | 20px | 600 (Semi) | 28px | Section headings, card titles |
| `--text-lg` | 16px | 500 (Medium) | 24px | Subheadings, emphasis text |
| `--text-base` | 14px | 400 (Regular) | 20px | Body text, descriptions, form labels |
| `--text-sm` | 12px | 400 (Regular) | 16px | Secondary text, timestamps, metadata |
| `--text-xs` | 11px | 500 (Medium) | 16px | Badges, status labels, captions |
| `--text-data` | 14px | 500 (Medium) | 20px | JetBrains Mono -- Delta E, percentages, IDs |
| `--text-data-lg` | 18px | 600 (Semi) | 24px | JetBrains Mono -- prominent metrics, gauges |

**Typography Principles:**
- **14px body minimum** -- ensures readability on factory floor monitors and mobile devices
- **Semi-bold for headings only** -- avoids the "everything is bold" trap that undermines hierarchy
- **Monospace signals data** -- any time a user sees JetBrains Mono, they know it's a measured or calculated value, reinforcing the predicted vs actual distinction

### Spacing & Layout Foundation

**Base Unit: 8px**

All spacing values are multiples of 8px, creating a consistent visual rhythm:

| Token | Value | Usage |
|---|---|---|
| `--space-1` | 4px | Tight: icon-to-text gaps, badge padding |
| `--space-2` | 8px | Compact: inline element spacing, small gaps |
| `--space-3` | 12px | Default: form field gaps, list item padding |
| `--space-4` | 16px | Standard: card internal padding, section gaps |
| `--space-5` | 24px | Comfortable: between card groups, panel margins |
| `--space-6` | 32px | Spacious: major section separation |
| `--space-8` | 48px | Page-level: top/bottom page margins |

**Layout Structure:**

| Element | Dimension | Notes |
|---|---|---|
| **Sidebar** | 64px collapsed / 240px expanded | Icon-only on collapse; full labels on expand. Always visible. |
| **Toolbar tabs** | 48px height | Horizontal tab strip: Analyze / Compare / Formula / Simulate |
| **Left panel** | 40% width (desktop) | Upload zone and input controls. Fixed width, scrolls internally. |
| **Right panel** | 60% width (desktop) | Results, analysis, comparisons. Scrolls independently. |
| **Mobile** | 100% single column | Tab switching replaces side-by-side panels |
| **Touch targets** | 44px minimum | All interactive elements meet mobile touch guidelines |

**Grid System:**
- CSS Grid for page-level layout (sidebar + main content)
- Flexbox for component-level layout (card contents, form rows)
- No rigid 12-column grid -- the two-panel layout is the primary structure, with content flowing naturally within each panel

**Density Adaptation:**

| Breakpoint | Density | Layout |
|---|---|---|
| Desktop (1280px+) | Full | Sidebar + toolbar + two-panel side-by-side |
| Tablet (768-1279px) | Medium | Sidebar collapsed by default + single panel with tab switching |
| Mobile (< 768px) | Minimal | Bottom navigation + single panel + swipe between panels |

### Accessibility Considerations

| Requirement | Implementation |
|---|---|
| **Contrast ratios** | All text meets WCAG AA (4.5:1). Large text (18px+) meets AAA (7:1). Glassmorphism panels tested to ensure blur doesn't reduce contrast below thresholds. |
| **Triple reinforcement** | Every status indicator uses color + icon + text. Never rely on color alone. |
| **Touch targets** | 44px minimum on all interactive elements. 48px for primary actions (upload, commit, validate). |
| **Focus indicators** | Visible cyan glow outline (2px) on keyboard focus. Follows Radix UI focus management from shadcn/ui. |
| **Font sizing** | 14px minimum body text. User can scale via browser zoom without layout breaking (tested to 200%). |
| **Motion** | Scanning overlay and pulse animations respect `prefers-reduced-motion`. Reduced to opacity fade only when enabled. |
| **Screen readers** | ARIA labels on all interactive elements. Status changes announced via `aria-live` regions. Chart data available as accessible tables. |

## Design Direction Decision

### Design Directions Explored

Six design directions were generated and evaluated as interactive HTML mockups (see `ux-design-directions.html`):

| # | Direction | Description | Overall Score |
|---|-----------|-------------|---------------|
| 1 | **Clean Professional** | Dark navy sidebar with labeled nav, white content area, blue primary accent, orange data values. Standard SaaS work-application aesthetic. | **23/25 (REC)** |
| 2 | Soft Neutral | Warmer stone/gray tones. Same professional layout but feels more textile/craft-industry appropriate. | 22/25 |
| 3 | Dark Professional | Professional dark mode with charcoal/slate tones. No neon, no glow. For low-light environments. | 19/25 |
| 4 | Compact Data-Dense | Clean professional base with tighter spacing and smaller elements. For power users needing maximum data density. | 21/25 |
| 5 | Factory-Friendly | Larger typography, bigger touch targets (48px+), bolder status colors. For factory floor use with glare and gloves. | 22/25 |
| 6 | Blue Tint | Subtle blue-tinted backgrounds for stronger denim brand identity. Same clean structure as Direction 1. | 21/25 |

Evaluation criteria: Readability (factory + office), Data Density, Mobile Suitability, Performance (no GPU-heavy effects), and Color Accuracy (neutral backgrounds for color-critical work).

### Chosen Direction

**Direction 1: Clean Professional** -- selected as the primary design direction based on stakeholder feedback and reference UI alignment.

Key characteristics:
- **Sidebar**: Dark navy (#0f172a) with icon + text labels, 200px width, blue active highlight (#2563eb)
- **Content area**: Light gray background (#f5f6f8), white card panels with subtle borders (#e5e7eb)
- **Primary accent**: Blue (#2563eb) for active states, buttons, navigation highlights
- **Data accent**: Orange (#ea580c) for process parameters, temperature/duration values in JetBrains Mono
- **Status colors**: Red (#dc2626) for HIGH/FAIL, Orange (#ea580c) for MEDIUM/WARNING, Green (#059669) for PASS -- standard industry colors, no neon
- **Typography**: Inter for UI, JetBrains Mono for data values -- unchanged from Visual Foundation
- **Action buttons**: Blue solid for primary (Generate Formula), purple gradient for secondary (Simulate This Formula)
- **Layout**: Breadcrumb top bar, module tabs (Analyze/Compare/Formula/Simulate), two-panel content area (50/50)
- **No glassmorphism**, no glow effects, no backdrop-filter. All opaque surfaces with clean borders and subtle box-shadows.

### Design Rationale

The previous dark/neon/glassmorphism direction (explored in earlier steps) was rejected for feeling too "gaming" and not appropriate for a professional work application used all day in factory and office environments. The stakeholder provided a reference UI screenshot showing a clean, light-theme SaaS application and requested alignment with that aesthetic.

**Why Clean Professional wins:**
1. **Readability**: White backgrounds with dark text provide maximum contrast under all lighting conditions -- critical for factory floor monitors with glare
2. **Performance**: Zero GPU-heavy effects (no blur, glow, or transparency compositing). Performs identically on low-end factory tablets and high-end office monitors
3. **Color accuracy**: Neutral white/gray backgrounds don't tint the perception of color swatches -- essential for Color Lab shade comparison work
4. **Data density**: Clean cards and well-spaced tables allow high information density without visual clutter
5. **Mobile suitability**: Standard responsive patterns (collapsible sidebar, stacked panels) work reliably across all devices
6. **Industry alignment**: Matches user expectations for enterprise SaaS tools. Factory workers and lab technicians recognize this as "work software" not "entertainment software"

### Implementation Approach

**Design Token Updates** (overriding the dark-theme tokens from Step 8):

| Token Category | Previous (Dark) | New (Clean Professional) |
|---|---|---|
| `--background` | #0a1628 | #f5f6f8 |
| `--surface` | #0f1d35 | #ffffff |
| `--foreground` | #f0f4f8 | #111827 |
| `--muted` | #64748b | #6b7280 |
| `--border` | rgba(255,255,255,0.08) | #e5e7eb |
| `--sidebar-bg` | (was glass) | #0f172a |
| `--sidebar-text` | (was muted) | #94a3b8 |
| `--sidebar-active` | (was info glow) | #2563eb |
| `--primary` | #00d4ff (cyan) | #2563eb (blue) |
| `--status-pass` | #00ff88 (neon) | #059669 (green) |
| `--status-fail` | #ff3366 (neon) | #dc2626 (red) |
| `--status-warning` | #ffaa00 (neon) | #d97706 (amber) |
| `--data-accent` | #00d4ff | #ea580c (orange) |
| Glass effects | backdrop-filter, glow-* | Removed entirely |

**Density Adaptation** remains the same (desktop/tablet/mobile breakpoints) but with the clean light theme applied at all breakpoints. The Factory-Friendly direction (Direction 5) informs responsive behavior: at mobile breakpoints, touch targets scale up to 48px+ and font sizes increase.

## User Journey Flows

### Journey 1: Fatima -- QC Fabric Inspection

**Goal:** Inspect incoming fabric rolls quickly and accurately, catching defects the human eye might miss, and escalate critical issues immediately.

**Entry Point:** Fatima opens the platform → clicks **Quality Control** in sidebar → lands on the QC Inspection view with upload zone visible.

**Interaction Mechanics:** Uses Mechanic 1 (Image Upload → AI Analysis).

```mermaid
flowchart TD
    A[Open QC Module] --> B[Upload Zone Visible\nDrag-drop or camera capture]
    B --> C{Image Upload}
    C --> D[Image appears in left panel\nScanning overlay begins]
    D --> E[AI processes image\nBounding boxes appear progressively]
    E --> F{Defects Found?}

    F -->|No defects| G[Quality Score: PASS\nGreen status card]
    G --> H[Log inspection to history]
    H --> I[Upload next roll]
    I --> B

    F -->|Minor defects| J[Quality Score: WARNING\nAmber status with defect list]
    J --> K[Review each defect\nBounding box + confidence %]
    K --> L{Accept AI assessment?}
    L -->|Yes| M[Confirm defects\nLog to inspection history]
    L -->|Override| N[Adjust defect classification\nManual override recorded]
    M --> I
    N --> I

    F -->|Critical defects| O[Quality Score: FAIL\nRed status + severity alert]
    O --> P[Review critical defects\nCluster pattern analysis]
    P --> Q[Mark batch for quarantine]
    Q --> R[System generates alert\nAppears on David's dashboard]
    R --> S[Quarantine confirmation\nAudit trail created]
    S --> I
```

**Key Flow Decisions:**
- Fatima always has the final say (human-in-the-loop). AI suggests, she confirms.
- Critical defect clusters trigger automatic escalation to supervisor dashboard.
- Every inspection logged with full audit trail (image, AI results, human decision).

**Error Recovery:**
- Poor image quality → system shows "Image quality low -- retake with better lighting?" prompt
- Upload fails → retry with progress indicator, offline queue if network drops
- AI confidence below threshold → result shown with amber "Low confidence" badge, suggest manual review

---

### Journey 2: Carlos -- Color Lab Full Cycle

**Goal:** Match a target shade, generate optimized recipes, simulate before committing to production, and validate after production to close the learning loop.

**Entry Point:** Carlos opens the platform → clicks **Color Lab** in sidebar → lands on the Analyze tab with upload zone.

**Interaction Mechanics:** Uses all 4 mechanics: Upload → Analyze → Simulate → Validate.

```mermaid
flowchart TD
    A[Open Color Lab] --> B[Analyze Tab\nUpload master swatch]
    B --> C[Master swatch analyzed\nLAB values extracted per zone]
    C --> D[Compare Tab\nUpload production sample]
    D --> E[Delta E calculated per zone\nCIEDE2000]

    E --> F{All zones PASS?\nDelta E ≤ threshold}

    F -->|Yes| G[PASS status\nGreen card + checkmark]
    G --> H[Approval recorded\nAudit trail saved]

    F -->|No| I[FAIL zones highlighted\nRed annotations with Delta E values]
    I --> J[Formula Tab\nAI suggests recipe adjustments]
    J --> K[Review suggested changes\nEnzyme duration, bleach concentration etc.]

    K --> L[Simulate Tab\nParametric tuning sliders]
    L --> M[Adjust parameters\nLive preview updates instantly]
    M --> N[Backend ML prediction\nConfidence gauge visible]

    N --> O{Confidence acceptable?}
    O -->|Below threshold| P[Amber warning\nSuggest manual lab-dip]
    P --> M
    O -->|Acceptable| Q[Commit to Batch button]

    Q --> R[Simulation saved\nPending validation queue +1]
    R --> S[Set validation reminder\nTomorrow / 3 days / Custom]

    S --> T[... Production runs ...]

    T --> U{Validation trigger}
    U -->|Reminder notification| V[Tap notification\nNavigate to validation view]
    U -->|Pending queue badge| W[Open pending queue\nSelect simulation]

    V --> X[Validation View\nSide-by-side: Predicted vs Actual]
    W --> X
    X --> Y[Upload actual production sample]
    Y --> Z[Delta E: Predicted vs Actual\nPer-zone comparison]

    Z --> AA{Within tolerance?}
    AA -->|Yes| BB[VALIDATED status\nGreen border + checkmark]
    BB --> CC[ML model updated\nAccuracy trend improves]
    AA -->|No| DD[DEVIATION DETECTED\nAmber/red annotations]
    DD --> EE[Deviation analysis\nSuggested cause shown]
    EE --> FF[Feed back to model\nImproves future predictions]

    CC --> GG[Pending count decrements\nValidation complete]
    FF --> GG
```

**Key Flow Decisions:**
- Carlos can enter at any tab depending on where he is in the process (Analyze, Compare, Formula, or Simulate).
- The Simulate → Validate loop is the novel workflow -- the pending queue + reminder system bridges the temporal gap between simulation and production.
- Every validation (pass or deviation) feeds the ML model for continuous improvement.

**Error Recovery:**
- Master swatch poor quality → suggest re-upload with controlled lighting guidance
- Simulation confidence too low → clear warning + "Consider manual lab-dip" suggestion rather than blocking
- Forgotten validations → system sends escalating reminders (1 day, 3 days, 1 week overdue)

---

### Journey 3: Amara -- Delay Prediction & What-If Planning

**Goal:** Predict potential production delays before they happen and model scenario adjustments to meet delivery deadlines.

**Entry Point:** Amara opens the platform → clicks **Delay Predictor** in sidebar → parameter form appears pre-populated with active order data.

**Interaction Mechanics:** Uses Mechanic 4 (Delay Prediction What-If).

```mermaid
flowchart TD
    A[Open Delay Predictor] --> B[Parameter form\nPre-populated with order data]
    B --> C[Review/adjust parameters\nQuantity, complexity, workforce, efficiency]
    C --> D[Click Predict]
    D --> E[XGBoost model processes\nResults appear in right panel]

    E --> F{Risk Level?}

    F -->|LOW| G[Green status\nOn-time delivery predicted]
    G --> H[Save as baseline scenario]

    F -->|MEDIUM| I[Amber status\nMinor delay possible]
    I --> J[Review risk factors\nWeighted impact breakdown]
    J --> K{Adjust parameters?}

    F -->|HIGH| L[Red status\nSignificant delay predicted]
    L --> M[Review risk factors\nActionable bottlenecks highlighted]
    M --> K

    K -->|Yes| N[Adjust specific parameters\nMachine allocation, workforce, etc.]
    N --> O[Re-run prediction\nUpdated results appear]
    O --> P[Side-by-side comparison\nOriginal vs Adjusted scenario]
    P --> Q{Acceptable outcome?}
    Q -->|No| N
    Q -->|Yes| R[Save adjusted scenario\nAssign orders to recommended lines]

    K -->|No - escalate| S[Export risk report\nShare with management]

    R --> T[Set efficiency alerts\nMonitor for drops below threshold]
    H --> T
    T --> U[Dashboard reflects assignments\nDavid sees updated line allocation]
```

**Key Flow Decisions:**
- Parameter form pre-populated reduces data entry friction (Amara adjusts, doesn't start from scratch).
- What-if comparison is side-by-side, not sequential -- Amara sees both scenarios simultaneously.
- Risk factors are actionable: each shows what adjustment would reduce risk.

**Error Recovery:**
- Missing order data → highlight required fields, suggest pulling from production system
- Unrealistic parameter combination → system shows "Parameters outside historical range" warning with confidence impact
- Prediction service unavailable → show cached last prediction with "Last updated: X hours ago" indicator

---

### Journey 4: David -- Factory Floor Monitoring & Response

**Goal:** Maintain real-time visibility of all production lines, respond to alerts quickly, and reassign resources to keep output on target.

**Entry Point:** David opens the platform → **Dashboard** is his default landing page → overview of all lines visible immediately.

```mermaid
flowchart TD
    A[Open Dashboard] --> B[Overview visible\n12 lines active, 2 maintenance\nAvg efficiency 82%]
    B --> C{Scan for issues}

    C -->|All green| D[Monitor passively\nRefresh on interval]
    D --> C

    C -->|Alert badge visible| E[Review alert\nSeverity + source visible]
    E --> F{Alert severity?}

    F -->|Info| G[Acknowledge\nLog noted]
    G --> C

    F -->|Warning| H[Drill into affected line\nHourly output + quality trend]
    H --> I{Action needed?}
    I -->|Not yet| J[Set watch\nAlert if worsens]
    J --> C
    I -->|Yes| K[Take action]

    F -->|Critical| L[Immediate drill-down\nLine details + defect history]
    L --> K

    K --> M{Action type}
    M -->|Reassign| N[Change line status\nActive → Maintenance]
    N --> O[Reassign order to available line\nPick highest-efficiency line]
    O --> P[Confirmation\nDashboard updates in real-time]

    M -->|Escalate| Q[Forward to Nadia\nWith context + recommendation]

    M -->|Investigate| R[View detailed line history\n7-day trends, defect patterns]
    R --> S[Identify root cause\nMaintenance issue / operator / material]
    S --> K

    P --> C
    Q --> C
```

**Key Flow Decisions:**
- Dashboard is "glanceable" -- David knows the factory status within 2 seconds of opening.
- Alert severity determines the response path (info → acknowledge, warning → watch, critical → act).
- Line reassignment is a 2-step action (set maintenance + reassign order) with clear confirmation.

**Error Recovery:**
- Dashboard data stale → visible "Last updated" timestamp with manual refresh button
- Alert misfire → "Dismiss as false positive" option with feedback to tuning system
- Line reassignment conflict → system checks line capacity before confirming, warns if overloaded

---

### Journey 5: Nadia -- Operations Oversight & Reporting

**Goal:** Monitor cross-factory performance trends, identify systemic issues, and generate data-backed reports for leadership.

**Entry Point:** Nadia opens the platform → clicks **Dashboard** in sidebar → switches to the management overview with extended time ranges.

```mermaid
flowchart TD
    A[Open Dashboard] --> B[Management Overview\n30-day trend default]
    B --> C[Review unified metrics\nEfficiency, quality, color, delays]

    C --> D{Spot anomaly?}

    D -->|No anomaly| E[Switch to 3-month view\nQuarterly review prep]
    E --> F[Export dashboard data\nPDF or CSV for reporting]
    F --> G[Generate quarterly report\nData-backed insights]

    D -->|Pattern detected| H[Drill into metric\nDefect type breakdown]
    H --> I[Cross-reference with lines\nIdentify affected production lines]
    I --> J[Cross-reference with alerts\nCorrelate alert history]
    J --> K[Root cause hypothesis\ne.g. oiling system on Lines 6-7]

    K --> L{Action needed?}
    L -->|Maintenance| M[Schedule preventive maintenance\nDocument finding]
    L -->|Process change| N[Create recommendation\nWith supporting data]
    L -->|Escalate| O[Flag for ownership review\nWith trend evidence]

    M --> P[Track resolution\nMonitor metric improvement]
    N --> P
    O --> P
    P --> G
```

**Key Flow Decisions:**
- Nadia's view defaults to longer time ranges (30-day, 3-month) vs David's real-time view.
- Cross-referencing across modules (quality + alerts + production lines) is the key analysis pattern.
- Export and reporting are first-class features, not afterthoughts.

**Error Recovery:**
- Insufficient data for trend analysis → "Need X more days of data for reliable trend" indicator
- Export fails → retry with progress bar, offer email delivery as fallback
- Correlation seems spurious → "Small sample size" warning when data points are few

---

### Journey Patterns

Across all 5 journeys, these reusable patterns emerge:

**Navigation Patterns:**

| Pattern | Used In | Implementation |
|---|---|---|
| **Module entry via sidebar** | All journeys | Click module name → land on default tab with primary action visible |
| **Tab-based sub-navigation** | QC, Color Lab, Dashboard | Horizontal tabs within module (Analyze/Compare/Formula/Simulate) |
| **Drill-down from summary** | David, Nadia | Click card/row → expanded detail view → back via breadcrumb |
| **Badge-driven re-entry** | Carlos (validation queue) | Sidebar badge count → click to open queue → select item |

**Decision Patterns:**

| Pattern | Used In | Implementation |
|---|---|---|
| **AI suggests, human confirms** | Fatima (defects), Carlos (recipes) | AI result shown with confidence → user accepts, overrides, or adjusts |
| **Threshold-based status** | All journeys | PASS/WARNING/FAIL with triple reinforcement (color + icon + text) |
| **Side-by-side comparison** | Carlos (validation), Amara (what-if) | Two-panel layout: left = reference/predicted, right = actual/adjusted |
| **What-if iteration** | Amara, Carlos (simulation) | Adjust → predict → compare → repeat until acceptable |

**Feedback Patterns:**

| Pattern | Used In | Implementation |
|---|---|---|
| **Progressive result display** | Fatima, Carlos | Results appear incrementally (scanning overlay → bounding boxes → summary) |
| **Confidence transparency** | Carlos (simulation), Amara (prediction) | Confidence gauge + accuracy history visible alongside every AI result |
| **Audit trail** | All journeys | Every decision logged with timestamp, user, AI input, human override |
| **Real-time dashboard refresh** | David, Nadia | Live-updating metrics with visible "last updated" timestamp |

### Flow Optimization Principles

1. **Minimize steps to value**: Fatima gets defect results in <3 seconds. Carlos's sliders give instant visual feedback. Amara's form is pre-populated.
2. **Progressive disclosure**: Show summary first, details on demand. David sees 14 lines at a glance; drills into one when needed.
3. **Context preservation**: Carlos's image stays in the left panel across tab switches. Amara's original scenario persists during what-if comparisons.
4. **Temporal continuity**: Carlos's pending validation queue bridges the simulation-to-production time gap. Reminders bring him back to the right context.
5. **Escalation clarity**: Critical issues have clear paths upward (Fatima → David → Nadia). Each level sees progressively more context.
6. **Error tolerance**: Factory floor conditions mean mistakes happen. Every action is reversible or correctable. Override options exist for all AI decisions.

## Component Strategy

### Design System Components

**shadcn/ui + Tailwind CSS 4.x** provides 16 foundation components used as-is with Clean Professional theme tokens:

| Component | Used In | Notes |
|---|---|---|
| `Button` | All journeys | Primary (blue), secondary, ghost, destructive variants |
| `Card` | All journeys | White panels on #f5f6f8 background. Add `solid` and `elevated` variants |
| `Tabs` | QC, Color Lab | Module sub-navigation (Analyze/Compare/Formula/Simulate) |
| `Table` | Nadia, David, Carlos | Inspection history, line status, audit trails |
| `Badge` | All journeys | Extended with `pass`, `fail`, `warning` semantic variants |
| `Dialog` | Fatima (quarantine), Carlos (commit) | Destructive confirmations only |
| `Input` / `Select` | Amara (parameters), Carlos (recipe) | Form controls with standard validation |
| `Slider` | Carlos (simulation) | Base for parametric tuning. `parametric` variant added |
| `Toast` | All journeys | Non-blocking success/error feedback |
| `Tooltip` | All journeys | First-use guidance, data labels |
| `Progress` | Fatima, Carlos (upload) | Upload progress. `scanning` variant added |
| `Skeleton` | All journeys | Loading states while AI processes |
| `DropdownMenu` | David (line actions) | Context menus for line management |
| `Avatar` | All journeys | User identity in top bar |
| `Separator` | All journeys | Section dividers within panels |
| `Alert` | David (dashboard alerts) | System alerts with severity styling |

### Custom Components

14 custom components needed for Denim AI SCM-specific interactions:

#### ImageUploadZone

- **Purpose:** Primary entry point for all image-based AI analysis (QC inspection, color lab uploads)
- **Content:** Drag-drop target area, camera capture button (mobile), file picker trigger, upload progress
- **States:** Empty (waiting), Dragging (file hovering), Uploading (progress bar), Processing (scanning overlay), Complete (image displayed), Error (retry prompt)
- **Variants:** `full` (left panel, 100% height), `compact` (inline within validation view)
- **Accessibility:** ARIA dropzone role, keyboard-activatable file picker, progress announced via aria-live
- **Used in:** Fatima Journey 1, Carlos Journey 2

#### ScanningOverlay

- **Purpose:** Visual feedback that the AI is analyzing an uploaded image -- a blue sweep line moving across the image
- **Content:** Directional progress animation overlaid on the uploaded image
- **States:** Scanning (animated sweep), Complete (fade out), Error (red tint + retry)
- **Accessibility:** `aria-busy="true"` during scan, `aria-live` announcement on completion. Respects `prefers-reduced-motion` (falls back to opacity pulse)
- **Used in:** Fatima Journey 1, Carlos Journey 2

#### DefectBoundingBox

- **Purpose:** Overlay on images showing AI-detected defects with type label and confidence score
- **Content:** Rectangular overlay with label (e.g., "Slub defect"), confidence percentage in JetBrains Mono, severity color-coding
- **States:** Default (visible), Selected (highlighted border), Dismissed (user override)
- **Variants:** `defect` (QC bounding boxes), `zone` (color lab zone annotations)
- **Accessibility:** Each box is a focusable element with descriptive aria-label
- **Used in:** Fatima Journey 1, Carlos Journey 2

#### ColorSwatchPanel

- **Purpose:** Display color swatches with LAB values and per-zone breakdown for shade comparison
- **Content:** Color swatch rectangle, LAB value labels (L*, a*, b* in JetBrains Mono), zone dividers (up to 4 zones)
- **States:** Master (solid border), Production (solid border), Predicted (dashed border + "SIM" badge, 60% opacity), Validated (green border + checkmark)
- **Variants:** `single`, `comparison` (side-by-side), `multi-zone` (4-zone breakdown)
- **Accessibility:** Color values read as text (never rely on visual color alone). Zone labels announced.
- **Used in:** Carlos Journey 2

#### DeltaEAnnotation

- **Purpose:** Display Delta E (CIEDE2000) comparison values per zone with PASS/FAIL status
- **Content:** Delta E value in JetBrains Mono, PASS/FAIL badge, zone identifier, threshold reference
- **States:** Pass (green), Fail (red), Warning (amber, near threshold)
- **Accessibility:** Triple reinforcement: color + icon + text. Values announced via screen reader.
- **Used in:** Carlos Journey 2

#### ConfidenceGauge

- **Purpose:** Visual indicator of AI prediction confidence for simulations and analyses
- **Content:** Arc gauge (0-100%), percentage value in JetBrains Mono, historical accuracy context
- **States:** High confidence (green arc), Medium confidence (amber arc), Low confidence (red arc + warning text)
- **Variants:** `large` (prominent, simulation panel), `compact` (inline with results)
- **Accessibility:** `role="meter"` with `aria-valuemin`, `aria-valuemax`, `aria-valuenow`
- **Used in:** Carlos Journey 2 (Simulate), Amara Journey 3

#### ParametricSliderGroup

- **Purpose:** Grouped parameter tuning controls for formula simulation with live preview
- **Content:** Multiple labeled sliders (indigo concentration, wash duration, enzyme level, temperature), current values in JetBrains Mono, unit labels, reset button per slider
- **States:** Default (pre-populated), Adjusted (changed values highlighted in orange), Recalculating (shimmer during backend call)
- **Accessibility:** Each slider labeled, arrow key control with configurable step size
- **Used in:** Carlos Journey 2 (Simulate tab)

#### StatusCard

- **Purpose:** Summary result card at top of result panels showing overall assessment
- **Content:** Status label (PASS/FAIL/WARNING/HIGH/MEDIUM/LOW), icon, metric summary, action button
- **States:** Pass (green left border), Fail (red left border), Warning (amber left border), Processing (blue left border + skeleton)
- **Variants:** `quality` (defect count + score), `shade` (Delta E summary), `risk` (delay estimate + risk level), `validation` (predicted vs actual)
- **Accessibility:** Status announced via aria-live on result completion. Triple reinforcement.
- **Used in:** All journeys

#### MetricCard

- **Purpose:** Dashboard summary cards showing key KPIs at a glance
- **Content:** Metric label, value in JetBrains Mono (large), trend indicator (up/down arrow + percentage), sparkline chart
- **States:** Normal (neutral border), Alert (colored border matching severity), Loading (skeleton)
- **Variants:** `efficiency` (percentage + trend), `quality` (pass rate + trend), `count` (active lines, pending items)
- **Accessibility:** Metric value and trend direction announced. Sparkline has text alternative.
- **Used in:** David Journey 4, Nadia Journey 5

#### LineStatusRow

- **Purpose:** Production line summary row in the dashboard table
- **Content:** Line number, status badge (ACTIVE/MAINTENANCE/IDLE), efficiency percentage, hourly output, quality rate, assigned order
- **States:** Active (green), Maintenance (amber), Idle (gray), Alert (red indicator)
- **Actions:** Click to drill down, context menu for status change / order reassignment
- **Accessibility:** Row is focusable. Status announced. Keyboard-navigable context menu.
- **Used in:** David Journey 4

#### ComparisonLayout

- **Purpose:** Side-by-side panel layout for comparing predicted vs actual, or scenario A vs scenario B
- **Content:** Left panel (reference/predicted), right panel (actual/adjusted), connecting annotations
- **States:** Ready (both populated), Awaiting input (right panel shows upload zone), Calculating (annotations loading)
- **Variants:** `validation` (Color Lab predicted vs actual), `scenario` (Delay Predictor what-if), `shade` (Master vs Production)
- **Used in:** Carlos Journey 2 (Validate), Amara Journey 3

#### RiskFactorCard

- **Purpose:** Display individual risk factor with weighted impact and actionable suggestion
- **Content:** Factor name, current value, impact level (HIGH/MEDIUM/LOW), impact bar visualization, suggested adjustment
- **States:** High impact (red accent), Medium impact (amber accent), Low impact (green accent)
- **Accessibility:** Impact level announced with triple reinforcement. Suggestion text is actionable link.
- **Used in:** Amara Journey 3

#### AlertFeed

- **Purpose:** Severity-sorted notification list for dashboard alerts
- **Content:** Alert message, severity badge, source (line/module), timestamp, acknowledge button
- **States:** Unread (bold + accent border), Read (normal weight), Acknowledged (muted + checkmark)
- **Variants:** `dashboard` (full feed with filtering), `sidebar` (compact badge + count)
- **Accessibility:** New alerts announced via aria-live. Keyboard-navigable list.
- **Used in:** David Journey 4, Nadia Journey 5

#### PendingValidationQueue

- **Purpose:** List of simulations awaiting production validation with reminder status
- **Content:** Simulation name, date committed, recipe summary, reminder status, validate button
- **States:** Pending (neutral), Upcoming reminder (blue accent), Overdue (amber accent + escalated)
- **Accessibility:** Queue count announced via aria-live when changed. Sortable and filterable.
- **Used in:** Carlos Journey 2

### Component Implementation Strategy

| Principle | Rule |
|---|---|
| **Composition over complexity** | Build complex components by composing simpler shadcn/ui primitives (Card + Badge + Progress = StatusCard) |
| **Token-driven styling** | All colors, spacing, typography from design tokens. Zero hardcoded values. |
| **Variant pattern** | Follow shadcn/ui's `cva` (class-variance-authority) pattern for all component variants |
| **Accessibility by default** | Every custom component includes ARIA attributes, keyboard navigation, and screen reader support from day 1 |
| **Responsive built-in** | Every component works at desktop, tablet, and mobile breakpoints using Tailwind responsive utilities |

### Implementation Roadmap

**Phase 1 -- Core Flow Components (Sprint 1-2):**

| Component | Priority | Reason |
|---|---|---|
| ImageUploadZone | P0 | Entry point for both QC and Color Lab -- first thing every user interacts with |
| ScanningOverlay | P0 | Critical feedback during AI processing |
| StatusCard | P0 | Every AI result needs a summary card. Used across all 5 modules |
| StatusBadge (shadcn Badge extended) | P0 | Triple-reinforced PASS/FAIL/WARNING used everywhere |
| DefectBoundingBox | P0 | Core QC output -- Fatima's primary interaction |
| ColorSwatchPanel | P0 | Core Color Lab output -- Carlos's primary interaction |

**Phase 2 -- Simulation & Prediction Components (Sprint 2-3):**

| Component | Priority | Reason |
|---|---|---|
| ParametricSliderGroup | P1 | Formula simulation is the novel differentiator |
| ConfidenceGauge | P1 | Trust calibration for AI predictions |
| DeltaEAnnotation | P1 | Per-zone shade comparison results |
| ComparisonLayout | P1 | Side-by-side layout used in validation and what-if flows |
| RiskFactorCard | P1 | Delay predictor result display |

**Phase 3 -- Dashboard & Management Components (Sprint 3-4):**

| Component | Priority | Reason |
|---|---|---|
| MetricCard | P2 | Dashboard KPI display for David and Nadia |
| LineStatusRow | P2 | Production line management table |
| AlertFeed | P2 | Alert monitoring and response system |
| PendingValidationQueue | P2 | Bridges the simulation-to-validation temporal gap |

## UX Consistency Patterns

### Button Hierarchy

| Level | Variant | Visual | Usage | Example |
|---|---|---|---|---|
| **Primary** | Blue solid (#2563eb), white text | High contrast, rounded-md | One per view. The main action the user came to do. | "Predict", "Commit to Batch", "Upload" |
| **Secondary** | White bg, blue border, blue text | Medium contrast | Supporting actions related to the primary task. | "Compare", "Export", "Save Scenario" |
| **Ghost** | No bg, blue text, hover shows bg | Minimal visual weight | Tertiary actions, inline links, "Cancel" | "Reset Parameters", "View History", "Dismiss" |
| **Destructive** | Red solid (#dc2626), white text | High contrast, red | Irreversible or high-impact actions. Always in a Dialog. | "Quarantine Batch", "Delete Simulation" |
| **Icon-only** | 44px touch target, tooltip on hover | Minimal footprint | Toolbar actions, repetitive row actions | Camera capture, refresh, acknowledge alert |

**Button Rules:**
- Maximum ONE primary button visible per view at any time
- Destructive actions always require Dialog confirmation
- Button text uses verb-first language: "Generate Formula", not "Formula Generation"
- All buttons 44px minimum height on all devices. 48px for primary actions.
- Disabled buttons show `opacity-50` + `cursor-not-allowed` + tooltip explaining why disabled

### Feedback Patterns

**AI Result Feedback (the core pattern):**

| Phase | Feedback | Duration | Component |
|---|---|---|---|
| **Upload accepted** | Image appears in left panel instantly (optimistic) | Immediate | ImageUploadZone |
| **Processing** | Blue scanning overlay sweeps across image | 1-3 seconds | ScanningOverlay |
| **Results arriving** | Bounding boxes / zone annotations appear progressively | 0.5s stagger per result | DefectBoundingBox / DeltaEAnnotation |
| **Complete** | StatusCard appears at top of right panel with summary | After last result | StatusCard |

**Status Feedback (triple reinforcement everywhere):**

| Status | Color | Icon | Text | Border |
|---|---|---|---|---|
| **PASS / Success** | Green (#059669) | Checkmark circle | "PASS" / "Success" / "Validated" | Green left border |
| **WARNING / Medium** | Amber (#d97706) | Alert triangle | "WARNING" / "Medium Risk" | Amber left border |
| **FAIL / Critical** | Red (#dc2626) | X circle | "FAIL" / "High Risk" / "Critical" | Red left border |
| **Info / Processing** | Blue (#2563eb) | Info circle | "Processing" / "Analyzing" | Blue left border |
| **Predicted / Simulated** | Blue at 60% opacity | Dashed border + "SIM" badge | "Predicted" / "Simulated" | Dashed border |

**Toast Notifications:**

| Type | Usage | Duration | Position |
|---|---|---|---|
| **Success** | Action completed (inspection logged, scenario saved) | 3 seconds, auto-dismiss | Bottom-right |
| **Error** | Action failed (upload error, network issue) | Persistent until dismissed | Bottom-right |
| **Warning** | Non-blocking concern (low confidence, stale data) | 5 seconds | Bottom-right |
| **Info** | System status (model updated, new alert) | 3 seconds | Bottom-right |

**Toast Rules:**
- Maximum 3 toasts stacked at once. Oldest dismissed first.
- Toast actions use Ghost buttons ("Retry", "View", "Dismiss")
- Error toasts always include a recovery action (Retry, Contact Support)

### Form Patterns

**Input Validation:**

| Validation Type | When | Visual | Behavior |
|---|---|---|---|
| **Required field empty** | On blur + on submit | Red border + "Required" text below | Focus returns to first invalid field on submit |
| **Invalid format** | On blur (debounced 300ms) | Red border + specific error message | Error clears when user starts correcting |
| **Range violation** | On change for sliders, on blur for inputs | Amber border + "Outside expected range" | Value clamped to valid range for sliders |
| **Valid** | On blur after correction | Green border (brief flash, then neutral) | Green fades after 1 second to avoid visual noise |

**Form Layout Rules:**
- Labels above inputs (never floating labels -- they cause accessibility issues with screen readers)
- 12px gap between label and input, 16px gap between form groups
- Helper text below inputs in muted text (#6b7280)
- Error messages replace helper text (don't stack both)
- Optional fields marked with "(optional)" text, not required fields with asterisks

**Parametric Slider Pattern (specific to Formula Simulation):**
- Slider label + current value (JetBrains Mono) + unit label on same row
- Slider track shows min/max at endpoints
- Changed values highlighted in orange (#ea580c) until committed
- "Reset to default" icon button per slider
- Debounced backend call (300ms) with "Recalculating..." shimmer

### Navigation Patterns

**Sidebar Navigation:**

| State | Visual | Behavior |
|---|---|---|
| **Default** | Icon + text label, muted text (#94a3b8) | Navigates to module default tab |
| **Active** | Blue highlight (#2563eb) bg + white text | Indicates current module |
| **Badge** | Number badge on icon (e.g., pending validations) | Badge count updates in real-time |
| **Hover** | Slightly lighter bg (#1e293b) | Visual affordance |
| **Collapsed** (tablet) | Icon only, 64px width, tooltip on hover | Same navigation, compact display |
| **Mobile** | Bottom tab bar, 5 icons | Replaces sidebar entirely below 768px |

**Tab Navigation (within modules):**

| State | Visual | Behavior |
|---|---|---|
| **Default** | Gray text, no underline | Click to switch content panel |
| **Active** | Blue text + blue underline (2px) | Content panel shows this tab's content |
| **Disabled** | Gray text at 50% opacity | Tooltip explains why (e.g., "Upload an image first") |

**Tab Rules:**
- Tabs never reload the page -- content switches in-place
- Left panel content (uploaded image) persists across tab switches within a module
- Tab order reflects workflow sequence: Analyze → Compare → Formula → Simulate

**Breadcrumb Navigation:**
- Always visible in the top bar below the toolbar
- Format: `Module > Sub-page > Detail` (max 3 levels)
- Clicking any breadcrumb navigates back to that level
- Current page (last item) is non-clickable, semi-bold

**Drill-down Pattern (Dashboard):**
- Click on MetricCard or LineStatusRow → slides to detail view
- Back via breadcrumb (not browser back button -- maintains app state)
- Detail view shows contextual actions (reassign, escalate, acknowledge)
- Maximum 3 levels deep: Overview → Line Detail → Historical Trend

### Empty States & Loading

**Empty States:**

| Context | Message | Action |
|---|---|---|
| **QC -- no inspections yet** | "No inspections recorded. Upload a fabric image to begin." | Primary button: "Upload Image" |
| **Color Lab -- no master swatch** | "Upload a master swatch to start shade comparison." | Upload zone highlighted |
| **Delay Predictor -- no scenarios** | "No predictions yet. Enter order parameters to run your first prediction." | Form fields highlighted |
| **Dashboard -- no data** | "Dashboard will populate as inspections and production data come in." | Link to QC module to start |
| **Pending Queue -- empty** | "No simulations pending validation. Great -- you're all caught up!" | Celebratory checkmark icon |

**Empty State Rules:**
- Always include a clear next action (button or highlighted zone)
- Use illustrations sparingly -- one small icon, not large graphics
- Tone is helpful, not condescending

**Loading States:**

| Context | Pattern | Duration |
|---|---|---|
| **Page load** | Skeleton screens matching final layout | Until data arrives |
| **AI processing** | ScanningOverlay on image + Skeleton in right panel | 1-3 seconds |
| **Backend calculation** | Shimmer effect on affected component | <1 second typical |
| **Data refresh** | Subtle opacity pulse (90% → 100%) on refreshing cards | <500ms |
| **Export generation** | Progress bar in toast with percentage | Variable |

**Loading Rules:**
- Never use spinner icons -- they provide no progress information
- Skeleton screens must match the actual layout to prevent layout shift
- ScanningOverlay is the only animated loading pattern (for AI processing)
- All other loading uses Skeleton or shimmer (no competing animations)

### Data Display Patterns

**Predicted vs Actual Data Distinction:**

| Data Type | Border | Opacity | Badge | Font |
|---|---|---|---|---|
| **Measured / Actual** | Solid | 100% | None | JetBrains Mono, full weight |
| **Predicted / Simulated** | Dashed (2px) | 60% accent colors | "SIM" badge (blue) | JetBrains Mono, normal weight |
| **Validated** | Solid + green | 100% | Checkmark icon | JetBrains Mono, full weight |

**Numeric Data Display:**
- All measured/calculated values in JetBrains Mono
- Delta E values: 1 decimal place in results, full precision in expandable detail
- Confidence percentages: integer only (89%, not 89.3%)
- Temperatures: integer + unit (45°C)
- Timestamps: relative when recent ("2 hours ago"), absolute when older ("Feb 7, 2026 at 14:30")

**Table Patterns:**
- Alternating row backgrounds: #ffffff and #f9fafb (subtle, not zebra-striped)
- Sortable columns show sort indicator (arrow up/down)
- Sticky header row on scroll
- Row hover: #f3f4f6 background
- Row click navigates to detail view (cursor: pointer on entire row)
- Status columns always use triple reinforcement (color + icon + text)

### Modal & Overlay Patterns

**When to use Modals:**
- Destructive actions only (quarantine batch, delete simulation)
- Never for routine confirmations -- use optimistic UI + toast + undo instead

**Modal Rules:**
- Title clearly states the action: "Quarantine Batch #4521?"
- Body explains the consequence: "This will remove 3 rolls from the active queue and alert the supervisor."
- Two buttons only: Ghost "Cancel" (left) + Destructive action (right)
- Click outside or Escape key dismisses (same as Cancel)
- Focus trapped within modal while open

**Overlay Patterns:**
- ScanningOverlay: Semi-transparent blue on uploaded image during AI processing
- Bounding box overlays: Semi-transparent colored rectangles on images, always clickable/focusable
- No full-screen overlays or modals for information display -- use panel content instead

### Search & Command Patterns

**CMD+K Command Palette (power users):**
- Keyboard shortcut: Ctrl/Cmd+K
- Searches across: modules, inspections by ID, simulations, orders, alerts
- Recent items shown by default (no empty state)
- Results grouped by category (Modules, Inspections, Simulations, Orders)
- Not required for basic use -- sidebar and tabs are the primary navigation

**Time Range Selector (dashboard & trends):**
- Preset options: 24H, 7D, 30D, 3M
- Consistent across all trend views (dashboard, quality trends, efficiency charts)
- Default depends on persona: David = 24H, Nadia = 30D
- Custom range picker available via "Custom" option

**Table Filtering:**
- Filter controls above table, left-aligned
- Active filters shown as removable chips
- "Clear all filters" link when any filter is active
- Filter state persisted in URL for shareable views

## Responsive Design & Accessibility

### Responsive Strategy

**Design Philosophy: Desktop-First, Factory-Aware**

Denim AI SCM is primarily a desktop/tablet workstation application. Mobile is a secondary context for on-the-go supervisors and quick inspections. The design adapts down from full desktop rather than up from mobile.

**Desktop (1280px+) -- Primary Context**

| Aspect | Strategy |
|---|---|
| **Layout** | Full sidebar (200px) + top bar + two-panel content (50/50 or 40/60) |
| **Navigation** | Sidebar always visible with icon + text labels. Module tabs in toolbar. |
| **Content density** | Full density. Tables show all columns. Charts render at full resolution. |
| **Interaction** | Mouse + keyboard. Drag-and-drop for image upload. CMD+K command palette available. |
| **Target users** | Carlos (Color Lab desktop), Amara (Planning desk), Nadia (Office reporting) |

**Tablet (768px -- 1279px) -- Factory Floor Context**

| Aspect | Strategy |
|---|---|
| **Layout** | Sidebar collapsed to 64px icons by default (expandable on tap). Single main panel with tab switching for left/right content. |
| **Navigation** | Icon sidebar + breadcrumb. Tab bar scrollable if needed. |
| **Content density** | Medium. Tables hide non-essential columns behind horizontal scroll. Charts simplify to key data points. |
| **Interaction** | Touch-first. 44px minimum touch targets. Image upload via file picker or camera capture. |
| **Special considerations** | Factory glare: high-contrast mode. Gloves: 48px touch targets for primary actions. |
| **Target users** | Fatima (QC workstation), David (floor tablet) |

**Mobile (<768px) -- On-the-Go Context**

| Aspect | Strategy |
|---|---|
| **Layout** | Bottom navigation bar (5 module icons). Single panel with swipe/tab switching between content areas. |
| **Navigation** | Bottom tab bar replaces sidebar. No breadcrumb (back arrow instead). |
| **Content density** | Minimal. Summary cards only. Detail views on tap. Tables convert to card lists. |
| **Interaction** | Touch-only. 48px touch targets everywhere. Camera capture is primary image input (not drag-drop). |
| **Special considerations** | One-handed operation. Quick inspection uploads. Alert response while walking. |
| **Target users** | David (walking the floor), Fatima (quick mobile inspections) |

**Module-Specific Responsive Behavior:**

| Module | Desktop | Tablet | Mobile |
|---|---|---|---|
| **QC Inspection** | Two-panel: image left, results right | Single panel: image + results stacked, tab switch | Camera-first: capture → results list |
| **Color Lab** | Two-panel: swatch left, analysis right. 4 tabs visible. | Single panel: swipe between swatch and analysis | Simplified compare: single zone view, swipe between zones |
| **Delay Predictor** | Two-panel: form left, results right | Single panel: form above, results below | Form and results in separate tabs |
| **Dashboard** | Grid of MetricCards + LineStatusRow table + AlertFeed sidebar | MetricCards stack in 2-column grid. Table below. | MetricCards stack vertically. Tap to drill down. |
| **Validation** | Side-by-side: predicted left, actual right | Stacked: predicted above, actual below | Swipe between predicted and actual panels |

### Breakpoint Strategy

**Tailwind CSS 4.x Breakpoints:**

| Breakpoint | Width | Applies To | CSS |
|---|---|---|---|
| `sm` | 640px | Large phones in landscape | `@media (min-width: 640px)` |
| `md` | 768px | Tablets | `@media (min-width: 768px)` |
| `lg` | 1024px | Small desktops, large tablets | `@media (min-width: 1024px)` |
| `xl` | 1280px | Standard desktops | `@media (min-width: 1280px)` |
| `2xl` | 1536px | Large monitors | `@media (min-width: 1536px)` |

**Layout Transitions:**

| Transition | Breakpoint | What Changes |
|---|---|---|
| Mobile → Tablet | 768px | Bottom nav → icon sidebar. Single column → medium density. Camera capture → file picker option added. |
| Tablet → Desktop | 1280px | Icon sidebar → full sidebar (200px). Single panel → two-panel side-by-side. Tables show all columns. CMD+K enabled. |
| Desktop → Large | 1536px | Content max-width cap at 1440px (prevents content from stretching too wide on ultrawide monitors). Centered with gray margins. |

**Container Strategy:**
- Content max-width: 1440px on 2xl+ screens
- Sidebar: fixed position, not part of content flow
- Main content: fluid within container, respects side margins
- Cards: fill available width, wrap to grid on dashboard

### Accessibility Strategy

**Compliance Target: WCAG 2.1 Level AA**

This is the industry standard for enterprise SaaS. Level AAA is targeted for specific high-impact areas (large text contrast, reading level).

**Accessibility Requirements by Category:**

**Perceivable:**

| Requirement | Implementation | Priority |
|---|---|---|
| **Color contrast** | All body text: 4.5:1 minimum. Large text (18px+): 3:1. Dark foreground (#111827) on light backgrounds (#f5f6f8, #ffffff) exceeds 4.5:1 easily. | AA |
| **Non-text contrast** | Interactive element borders, icons: 3:1 against background. Status colors verified against white card backgrounds. | AA |
| **Triple reinforcement** | Every status uses color + icon + text. Delta E results: green circle + "PASS" text. Defect boxes: colored border + type label + confidence %. Never color alone. | AA |
| **Text alternatives** | All images have alt text. Chart data available as accessible tables. Sparklines have text fallback ("Trending up 5%"). | AA |
| **Adaptable content** | Semantic HTML (headings, landmarks, lists). Content meaningful without CSS. Screen reader navigation via heading hierarchy. | AA |

**Operable:**

| Requirement | Implementation | Priority |
|---|---|---|
| **Keyboard navigation** | All interactive elements focusable via Tab. Enter/Space activates buttons. Arrow keys navigate within components (tabs, sliders, menus). Escape closes modals/dropdowns. | AA |
| **Skip links** | "Skip to main content" link visible on focus, hidden otherwise. Allows keyboard users to bypass sidebar navigation. | AA |
| **Focus indicators** | Blue outline ring (2px, #2563eb) on keyboard focus. Follows Radix UI focus-visible pattern from shadcn/ui. Never removes outline on interactive elements. | AA |
| **Touch targets** | 44px minimum all interactive elements. 48px for primary actions (Upload, Commit, Predict). Touch target spacing: 8px minimum between adjacent targets. | AA |
| **Time limits** | No time-limited interactions. Toast notifications auto-dismiss but are non-critical (action feedback only). No session timeouts during active use. | AA |
| **Motion control** | All animations respect `prefers-reduced-motion`. ScanningOverlay → opacity pulse. No parallax, no auto-playing animations. | AA |

**Understandable:**

| Requirement | Implementation | Priority |
|---|---|---|
| **Language** | `lang="en"` on HTML element. Consistent terminology across modules ("Delta E" not sometimes "color difference"). | AA |
| **Predictable** | Navigation consistent across all modules (sidebar + tabs + breadcrumb). Same interaction patterns everywhere (upload → scan → results). No unexpected context changes. | AA |
| **Input assistance** | Form labels above inputs. Error messages specific ("Delta E threshold must be between 0.5 and 5.0"). Required fields clearly marked. | AA |
| **Error prevention** | Destructive actions require Dialog confirmation. Simulation commit shows summary before confirming. Quarantine requires explicit confirmation. | AA |

**Robust:**

| Requirement | Implementation | Priority |
|---|---|---|
| **Valid HTML** | Semantic elements (nav, main, section, article). Valid nesting. No duplicate IDs. | AA |
| **ARIA usage** | `aria-live` for status changes and AI results. `aria-busy` during processing. `role="meter"` for ConfidenceGauge. `aria-label` on all icon-only buttons. | AA |
| **Assistive tech** | Tested with VoiceOver (macOS/iOS), NVDA (Windows), TalkBack (Android). | AA |

**Factory-Floor Specific Accessibility:**

| Challenge | Solution |
|---|---|
| **Glare on screens** | High-contrast light theme. No low-contrast glass effects. Status colors tested at reduced contrast to simulate glare. |
| **Gloved hands** | 48px touch targets for primary actions. No precision gestures (pinch-zoom disabled on inspection images). Large upload zone. |
| **Noisy environment** | No audio-only feedback. All alerts are visual. No reliance on notification sounds. |
| **Variable lighting** | Neutral white/gray backgrounds maintain readability in fluorescent, natural, and low lighting. |
| **Shared workstations** | Quick session switching. No persistent personal state on shared devices. Login via badge scan or PIN. |

### Testing Strategy

**Responsive Testing Matrix:**

| Device Category | Test Devices | Key Tests |
|---|---|---|
| **Desktop** | Chrome/Firefox/Edge on Windows, Chrome/Safari on macOS | Full two-panel layout, CMD+K, drag-drop, keyboard navigation |
| **Tablet** | iPad 10th gen (10.9"), Samsung Galaxy Tab S9 | Sidebar collapse, touch targets, factory glare simulation, landscape + portrait |
| **Mobile** | iPhone 15, Samsung Galaxy S24, Pixel 8 | Bottom navigation, camera capture, one-handed operation, swipe between panels |
| **Factory tablet** | Budget Android tablet (10" 1080p) | Performance on low-end hardware, touch targets with simulated gloves, high-brightness glare |

**Accessibility Testing Checklist:**

| Test | Tool / Method | Frequency |
|---|---|---|
| **Automated scan** | axe-core (browser extension + CI integration) | Every PR |
| **Keyboard navigation** | Manual: Tab through all flows without mouse | Every sprint |
| **Screen reader** | VoiceOver (macOS), NVDA (Windows) | Every sprint for new components |
| **Color contrast** | Chrome DevTools contrast checker | During design review |
| **Color blindness** | Chrome DevTools rendering emulation (protanopia, deuteranopia, tritanopia) | During design review |
| **Motion sensitivity** | Enable `prefers-reduced-motion` and verify all animations degrade gracefully | Every sprint |
| **Zoom testing** | Browser zoom to 200% -- verify no layout breakage or content clipping | Every sprint |
| **Touch target** | Chrome DevTools mobile overlay showing 44px/48px boundaries | During development |

**Automated CI Integration:**

- axe-core accessibility scan on every PR (fail on any Level A/AA violation)
- Lighthouse accessibility audit (target score: 95+)
- Visual regression tests at 3 breakpoints (mobile/tablet/desktop)
- Touch target size validation (custom lint rule: no interactive element < 44px)

### Implementation Guidelines

**Responsive Development Rules:**

| Rule | Implementation |
|---|---|
| **Use Tailwind responsive prefixes** | `md:grid-cols-2 lg:grid-cols-3` -- never custom media queries |
| **Relative units** | `rem` for typography, `%` or `fr` for layout widths. Fixed `px` only for borders and specific spacing tokens. |
| **Fluid images** | `max-width: 100%; height: auto` on all uploaded images. Object-fit: contain for color swatches. |
| **Container queries** | Use `@container` for components that adapt based on container width, not viewport (e.g., MetricCard in different grid positions). |
| **No horizontal scroll** | Content must never cause horizontal scrolling at any breakpoint. Tables use horizontal scroll within their container only. |
| **Test at boundaries** | Verify layout at exactly 767px, 768px, 1279px, 1280px -- where transitions happen. |

**Accessibility Development Rules:**

| Rule | Implementation |
|---|---|
| **Semantic HTML first** | Use `<nav>`, `<main>`, `<section>`, `<article>`, `<button>` before adding ARIA. ARIA supplements, not replaces. |
| **Heading hierarchy** | Strict `h1` → `h2` → `h3` nesting. One `h1` per page (module name). Never skip levels. |
| **Focus management** | When content changes (tab switch, modal open, AI results arrive), move focus to new content. Use `aria-live` for updates that shouldn't steal focus. |
| **Image alt text** | Uploaded fabric images: `alt="Uploaded fabric image for inspection"`. AI results: `alt="Defect detection results: 3 defects found"`. Decorative icons: `alt=""`. |
| **Form accessibility** | Every input has a visible `<label>` with `htmlFor`. Error messages linked via `aria-describedby`. Required fields use `aria-required="true"`. |
| **Color independence** | Remove all color from the UI (grayscale test). If any information is lost, add icon or text reinforcement. |

