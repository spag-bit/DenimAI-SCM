---
stepsCompleted:
  - step-01-init.md
  - step-02-discovery.md
  - step-03-success.md
  - step-04-journeys.md
  - step-05-domain.md
  - step-06-innovation.md
  - step-07-project-type.md
  - step-08-scoping.md
  - step-09-functional.md
  - step-10-nonfunctional.md
  - step-11-polish.md
  - step-12-complete.md
inputDocuments:
  - README.md
workflowType: 'prd'
briefCount: 0
researchCount: 0
brainstormingCount: 0
projectDocsCount: 1
classification:
  projectType: saas_b2b
  domain: manufacturing_supply_chain
  complexity: medium
  projectContext: greenfield
---

# Product Requirements Document - Denim AI Supply Chain Manager

**Author:** Master
**Date:** 2026-02-08

## Executive Summary

### Product Vision

The Denim AI Supply Chain Manager is an intelligent, AI-powered SaaS platform for denim garment manufacturing. It integrates advanced machine learning models for color matching, quality control, and production delay prediction to optimize the entire denim production workflow.

### Problem Statement

Denim garment manufacturers face critical challenges in maintaining color consistency across batches, detecting fabric defects efficiently, and predicting production delays accurately. These processes are largely manual, error-prone, and time-consuming, leading to quality inconsistencies, waste, and missed deadlines.

### Target Users

- Factory production managers and supervisors
- Quality control inspectors and teams
- Color lab technicians
- Production planners and schedulers

### Key Differentiator

Combines three AI/ML capabilities (computer vision defect detection, LAB color space analysis, and XGBoost delay prediction) into a single unified platform purpose-built for denim manufacturing - replacing fragmented manual processes with real-time, data-driven decision making.

## Success Criteria

### User Success

- QC inspectors detect fabric defects 5x faster than manual inspection with 90%+ detection accuracy
- Color lab technicians achieve 90%+ first-pass shade approval rate, reducing lab-dip rounds from 6 to 2
- Production planners receive delay warnings with sufficient lead time to take corrective action (reroute production, balance workloads)
- Factory managers gain real-time visibility into line efficiency, quality metrics, and active delays from a single dashboard

### Business Success

- Customers reduce rework and waste costs through early defect detection (target: 30% defect rate reduction within first year)
- Color approval cycle shortened from weeks to days through digital workflows
- On-time delivery rate improvement driven by predictive delay insights
- Platform adoption: 80%+ daily active usage among assigned operators within 90 days of deployment

### Technical Success

- Defect detection accuracy >85% with 0.1mm precision across 18+ defect types
- Color matching within Delta E < 2.0 (CIEDE2000) for pass/fail determination
- Delay predictions within +/- 3 day confidence interval
- API and ML inference performance targets defined in Non-Functional Requirements
- 99.5% platform uptime during factory operating hours

### Measurable Outcomes

- DHU (Defects per Hundred Units) reduction tracked per customer
- Right First Time (RFT) quality rate improvement
- Color approval cycle time (days from submission to approval)
- Prediction accuracy (MAE, RMSE, R² for delay model)

## User Journeys

### Journey 1: Fatima - QC Inspector (Primary User - Core Path)

**Opening Scene:** Fatima arrives at the factory floor at 7 AM. A new shipment of indigo-dyed fabric rolls has arrived for Order #4521 - 10,000 units of slim-fit jeans for a major European retailer. Previously, she'd spend her entire shift manually inspecting rolls under harsh fluorescent lights, squinting for tears, staining, and weaving defects. Her eyes would tire after 30 minutes, and she knew defects slipped through - last month, a batch with oil stains made it to cutting, costing the factory 3 days of rework.

**Rising Action:** Fatima opens the platform on her workstation, navigates to Quality Control, and photographs sections of the first fabric roll. She uploads the image and within seconds, the system highlights two slub defects and one area of uneven dyeing she hadn't noticed. She processes 15 rolls in the time it used to take her to inspect 3. Each inspection returns a quality score, defect locations with bounding boxes, and severity ratings.

**Climax:** On roll #12, the system flags a cluster of structural tears with "high severity" - a pattern suggesting a supplier loom issue. Fatima marks the batch, and the system generates a critical alert that immediately appears on her supervisor's dashboard.

**Resolution:** By noon, Fatima has inspected the entire shipment with confidence. The defective rolls are quarantined before reaching cutting. She reviews her inspection history, sees the factory's DHU trending downward over the past month, and knows exactly which defect types are most common. She no longer dreads the eye strain of manual inspection.

### Journey 2: Carlos - Color Lab Technician (Primary User - Core Path)

**Opening Scene:** Carlos receives a new style request: a vintage-wash indigo for a premium denim line. The buyer has sent a physical swatch as the target color. In the past, Carlos would run multiple dye trials, ship physical lab dips back and forth for weeks, and still sometimes miss the mark - costing time, chemicals, and credibility with the buyer.

**Rising Action:** Carlos photographs the target swatch and uploads it as a master sample. The system extracts LAB color values and identifies 4 dominant color zones from darkest to lightest. When the first production sample comes off the test run, he photographs it and runs a shade comparison. The system calculates Delta E per zone using CIEDE2000 - Zone 1 passes at 1.2, but Zone 3 shows a Delta E of 3.4, flagging it as FAIL.

**Climax:** Instead of guessing at corrections, Carlos uses the recipe generation feature. The system analyzes the gap between his production sample and the master, then suggests adjusting the enzyme wash duration and reducing the bleach concentration by 0.5%. He runs the corrected batch.

**Resolution:** The second production sample comes back at Delta E 1.1 across all zones - PASS. What used to take 6 lab-dip rounds over 6 weeks now took 2 rounds in 3 days. Carlos has a complete audit trail of every comparison and recipe, ready for the buyer's quality review.

### Journey 3: Amara - Production Planner (Primary User - Edge Case / Delay Path)

**Opening Scene:** Amara is juggling 8 active orders across 14 production lines. A major holiday season shipment for a US retailer is due in 30 days, but she has a nagging feeling they're behind. Historically, she relied on gut instinct and spreadsheets - delays would surface too late to fix, and she'd end up paying for air freight to meet deadlines.

**Rising Action:** Amara opens the Delay Predictor and inputs the order parameters: 5,000 units, high complexity (3 washes, 4 colors, 6 sizes), current workforce levels, machine efficiency at 78%, and fabric availability at 90%. The system predicts 34 days to completion - 4 days past the deadline - with a confidence interval of 31-37 days and a "HIGH" risk rating.

**Climax:** The risk factor analysis reveals the bottlenecks: machine efficiency is below target and fabric availability isn't at 100%. Amara sees these as actionable - she can schedule maintenance on Line 7 tonight and expedite the remaining fabric trim order from the supplier.

**Resolution:** After making adjustments and re-running the prediction with updated parameters, the estimate drops to 28 days with "MEDIUM" risk. Amara assigns the order to the two highest-efficiency lines and sets up alerts for any efficiency drops below 80%. She avoids the air freight cost that would have eaten the order's margin.

### Journey 4: David - Factory Floor Supervisor (Operations - Monitoring Path)

**Opening Scene:** David oversees the daily operations of 14 production lines. He used to walk the floor constantly, relying on verbal updates from line leads. Problems would compound before he heard about them - a line running at 50% efficiency for 2 hours before anyone flagged it.

**Rising Action:** David starts his day on the Dashboard. He sees at a glance: 12 lines ACTIVE, 2 in MAINTENANCE, average efficiency at 82%. The production efficiency chart shows Line 4 trending downward over the last 3 hours. An active alert flags "Quality rate drop on Line 4 - 3 defect inspections failed in the last hour."

**Climax:** David drills into Line 4's details. He sees hourly output has dropped from 120 to 75 units and the 7-day quality trend is declining. He updates Line 4's status to MAINTENANCE and reassigns the order to Line 9 which is running at 91% efficiency.

**Resolution:** Within the hour, production is back on track. David acknowledges the alert, checks the overall dashboard metrics, and sees today's output is still on target. He has a clear record of the issue, his response, and the outcome - useful for the weekly operations review.

### Journey 5: Nadia - Admin / Operations Manager (Secondary User - Oversight Path)

**Opening Scene:** Nadia manages the factory's overall performance and reports to ownership. She needs to understand trends across quality, color, production, and delays - not individual inspections, but the big picture. Monthly reports used to take her 2 days to compile from scattered spreadsheets and verbal updates from department heads.

**Rising Action:** Nadia opens the Dashboard and reviews the unified metrics: production line efficiency trends over 30 days, quality pass rates this week (94%), color lab checks today (12, 92% pass rate), 2 active delays affecting 450 units. She switches to the 3-month efficiency view to prepare for the quarterly review.

**Climax:** She notices the defect statistics show a spike in "stain - oil" defects over the past 2 weeks, correlated with orders on Lines 6 and 7. She cross-references with the alerts page and sees 5 warnings from those lines. This pattern points to a maintenance issue with the oiling system on those lines.

**Resolution:** Nadia schedules preventive maintenance, documents the finding, and presents the quarterly review with data-backed insights instead of anecdotes. The ownership team sees clear ROI: defect rates down 25%, on-time delivery up 12%, color rejections down 60% compared to pre-platform baselines.

### Journey Requirements Summary

| Journey | Capabilities Revealed |
|---|---|
| Fatima (QC) | Image upload, defect detection, quality scoring, severity ratings, inspection history, alert generation |
| Carlos (Color) | Master sample upload, LAB extraction, shade comparison, Delta E calculation, recipe generation, audit trail |
| Amara (Planner) | Delay prediction, risk analysis, parameter input, alert configuration |
| David (Supervisor) | Dashboard, efficiency charts, alert management, status updates, order reassignment |
| Nadia (Admin) | Unified metrics, trend analysis, statistics aggregation, cross-module correlation, historical reporting |

## Project Scoping & Phased Development

### MVP Strategy & Philosophy

**MVP Approach:** Problem-solving MVP - deliver all three core AI capabilities from day one so factories can immediately replace manual color, quality, and planning workflows in a single platform.

### MVP Feature Set (Phase 1)

**Core User Journeys Supported:** Fatima (QC), Carlos (Color), Amara (Planner), Nadia (Admin). David's (Supervisor) journey partially supported via Dashboard.

**Must-Have Capabilities:**
- **Authentication & RBAC**: JWT-based auth, configurable role permissions, tenant isolation
- **Color Lab**: Master sample upload, LAB extraction, single-zone and multi-zone shade comparison (Delta E/CIEDE2000), recipe generation engine
- **Quality Control**: Single image defect detection (YOLOv8), 6 categories / 18+ defect types, quality scoring, pass/fail
- **Delay Predictor**: Basic prediction with core parameters, confidence intervals, risk level assessment
- **Dashboard**: Unified metrics across all modules, production efficiency charts, feature quick access
- **Alerts**: Critical/warning/info severity levels, status tracking (active/acknowledged/resolved)
- **User Management**: Admin can create users, assign roles, configure module access per factory

### Post-MVP Features

**Phase 2 (Growth):**
- **Production Line Monitoring**: Real-time status tracking, efficiency metrics, order assignment, status management
- Multi-zone palette extraction and zone-by-zone comparison
- Batch image processing (up to 20 images)
- Enhanced 19-parameter delay prediction with risk factor analysis
- Batch correction with corrective action recommendations
- Inspection history with filtering and statistics
- Auto-refresh dashboards with configurable intervals
- Multi-factory support (multiple factories per tenant)
- Custom permission profiles

**Phase 3 (Expansion):**
- Order Management System with full CRUD
- Report Generation (PDF/Excel exports)
- Email/SMS alerts for critical issues
- Custom defect model training interface
- Mobile app (React Native)
- Demand forecasting
- Predictive maintenance for machines
- Advanced analytics and BI dashboards
- External integrations (ERP, spectrophotometers, IoT)

### Risk Mitigation Strategy

**Technical Risks:**
- **CRITICAL: No denim-specific YOLOv8 training data available.** Mitigation: start with pre-trained general fabric defect model, use transfer learning from public textile defect datasets, build data collection pipeline into MVP where inspectors label/confirm detections to build training data over time
- Recipe generation engine relies on domain knowledge for chemical process suggestions - validate with real color lab technicians during development

**Market Risks:**
- Factory floor adoption requires reliable performance under factory conditions (variable lighting, limited connectivity)
- MVP validation: target 1-2 pilot factories before broader rollout

**Resource Risks:**
- If resources are constrained, minimum viable slice: Auth + Color Lab + Quality Control + Dashboard (deferring Delay Predictor to fast-follow)

## SaaS B2B Platform Requirements

### Tenant Model

- Company-level multi-tenancy: each customer organization is an isolated tenant
- A company can have multiple factories under one tenant
- Data visibility flows upward: factory-level users see their factory, company-level users (admins, executives) see all factories
- Complete data isolation between tenants
- Tenant-scoped resources: master samples, inspections, production lines, predictions, and alerts are all scoped to the owning tenant

### RBAC Matrix

- Configurable role-based access control managed by admins and supervisors
- Admins define which platform modules each role can access per factory
- Base roles: QC Inspector, Color Lab Technician, Production Planner, Factory Supervisor, Admin/Operations Manager
- Permission dimensions: module access (Color Lab, Quality Control, Delay Predictor, Production Lines, Dashboard, Alerts), data scope (own factory vs. all factories), and action level (view, create, edit, manage)
- Admins can create custom permission profiles and assign users to roles
- Supervisors can manage users within their assigned factory

### Subscription Tiers

- Deferred to future business model definition
- Architecture supports tier-based feature gating for when pricing is defined

### Integration Requirements

- MVP: Standalone platform, no external system integrations
- Growth: API-ready architecture to support future integrations (ERP, spectrophotometers, IoT sensors)
- Image upload via standard HTTP (JPEG, PNG) from any device with a camera

### Implementation Considerations

- Tenant isolation at database level (tenant ID on all records, enforced at query layer)
- JWT-based authentication with tenant and role claims
- Factory hierarchy: Tenant > Factory > Production Lines
- Image storage: tenant-scoped object storage for fabric photos, master samples, and inspection results
- API design: RESTful endpoints with tenant context derived from authenticated session

## Functional Requirements

### Authentication & Access Control

- FR1: Users can register and log in with email and password credentials
- FR2: Users can reset their password via email verification
- FR3: Authenticated sessions persist across browser sessions until explicitly logged out or expired
- FR4: Users can only access platform modules permitted by their assigned role
- FR5: Users scoped to a single factory can only view data from that factory
- FR6: Company-level users can view data across all factories within their tenant

### Color Lab & Shade Management

- FR7: Color lab technicians can upload a reference image and register it as a master sample with a style code and name
- FR8: The system extracts LAB color values and identifies dominant color zones (darkest to lightest) from uploaded images
- FR9: Color lab technicians can compare a production sample image against a selected master sample
- FR10: The system calculates Delta E per color zone using CIEDE2000 and returns PASS/FAIL/WARNING status
- FR11: Color lab technicians can generate a denim processing recipe based on a target color image
- FR12: The recipe engine suggests dry processes (laser, whiskers, grinding) and wet processes (enzyme wash, stone wash, bleach) with concentrations and parameters
- FR13: Color lab technicians can analyze a production batch and receive corrective action recommendations
- FR14: Users can view a complete history of all color comparisons with results
- FR15: Users can view all generated recipes with their target colors and confidence scores
- FR16: Users can view color lab statistics (checks performed, pass rates)

### Quality Control & Defect Detection

- FR17: QC inspectors can upload a fabric image (JPEG, PNG) for defect analysis
- FR18: The system detects and classifies defects across 6 categories (structural, stains, color, weaving, finishing, stitching) and 18+ defect types
- FR19: The system returns defect locations with bounding boxes, severity levels (low/medium/high), and repairability status for each detected defect
- FR20: The system generates a quality score (0-100) and pass/fail decision per inspection
- FR21: The system provides actionable recommendations based on detected defects
- FR22: QC inspectors can view their complete inspection history with filtering by date, result, and defect type
- FR23: Users can view aggregated defect statistics and trends
- FR24: The system generates a critical alert when high-severity defects are detected

### Production Delay Prediction

- FR25: Production planners can input order parameters (quantity, complexity, washes, colors, sizes) and capacity metrics to predict production timeline
- FR26: The system returns estimated completion days with confidence intervals (low/high range)
- FR27: The system assigns a risk level (low/medium/high) to each prediction
- FR28: The system identifies specific risk factors contributing to potential delays with severity ratings
- FR29: Users can re-run predictions with updated parameters to evaluate what-if scenarios
- FR30: Users can view model performance metrics (MAE, RMSE, R²)

### Dashboard & Analytics

- FR31: Users can view a unified dashboard showing key metrics across all platform modules
- FR32: The dashboard displays production efficiency data with configurable time ranges (7D/30D/3M)
- FR33: The dashboard shows quality control summary (pass rate, inspections count, defects found)
- FR34: The dashboard shows color lab summary (checks today, pass rate)
- FR35: The dashboard shows active delays with affected unit counts
- FR36: Users can navigate to any feature module directly from the dashboard
- FR37: The dashboard displays active alerts with severity indicators

### Alert Management

- FR38: The system generates alerts from production, quality, color, and delay events
- FR39: Alerts have severity levels (critical, warning, info) and source attribution
- FR40: Users can view, acknowledge, and resolve alerts
- FR41: Users can browse alert history with pagination
- FR42: Alert status tracks lifecycle (active, acknowledged, resolved)

### User & Tenant Management

- FR43: Admins can create, edit, and deactivate user accounts within their tenant
- FR44: Admins can define roles with configurable module access permissions
- FR45: Admins can assign users to specific factories and roles
- FR46: Supervisors can manage users within their assigned factory
- FR47: The platform enforces complete data isolation between tenants
- FR48: All resources (samples, inspections, predictions, alerts) are scoped to the owning tenant

## Non-Functional Requirements

### Performance

- API response times: color analysis <500ms, defect detection <800ms, delay prediction <150ms, dashboard aggregation <300ms per request
- Image upload and processing: complete analysis returned within 3 seconds of upload for single images
- Dashboard loads within 2 seconds on initial page load
- System supports 50 concurrent users per tenant without performance degradation
- ML model inference runs within the API response time targets without queuing under normal load

### Security

- All data encrypted in transit (TLS 1.2+) and at rest
- JWT tokens expire after 8 hours of inactivity; refresh tokens expire after 30 days
- Tenant data isolation enforced at the query layer - no cross-tenant data leakage under any condition
- Passwords hashed using industry-standard algorithms (bcrypt or equivalent)
- Failed login attempts rate-limited (5 attempts per 5-minute window per account)
- Uploaded images stored in tenant-scoped storage with access controls
- API endpoints validate tenant context on every request
- Audit logging for authentication events and administrative actions (user creation, role changes, deactivation)

### Scalability

- System supports up to 20 tenants with up to 5 factories each in initial deployment
- Database architecture supports horizontal scaling for future growth
- Image storage supports accumulation of up to 100,000 images per tenant per year
- ML model serving can be scaled independently of the application layer

### Reliability

- 99.5% platform uptime during factory operating hours (6 AM - 10 PM local time)
- Graceful degradation: if ML model service is temporarily unavailable, platform remains accessible for viewing history and dashboards
- Database backups performed daily with 30-day retention
- No data loss on system failure - all inspections, comparisons, and predictions persist once submitted
