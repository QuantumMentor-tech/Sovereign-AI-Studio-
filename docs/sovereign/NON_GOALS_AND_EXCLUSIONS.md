# Sovereign AI Studio Non-Goals and Exclusions

> **Document type:** Authoritative non-goals, exclusions, and deferred capability register
> **Status:** Confirmed for Phase 1 Step 4
> **Purpose:** Prevent scope creep by explicitly recording what the platform is not
> intended to become and what has been deliberately excluded from the current roadmap.

Non-goals and exclusions in this document may only be changed through the formal scope-change
process defined in `PRODUCT_SCOPE.md`. Removing a non-goal requires a written proposal,
impact analysis, and project-owner approval.

---

## 1. Official Non-Goals for Version 1.0

Sovereign AI Studio version 1.0 is explicitly **not** intended to:

### Infrastructure and Scale

- Build, operate, or require a private datacenter for any core feature
- Schedule or manage compute clusters or distributed training infrastructure
- Provide enterprise-scale multi-tenant administration or team collaboration
- Provide cloud synchronization of user data, models, or project memory

### Model Ambition

- Train a frontier-scale LLM from scratch
- Guarantee performance parity with leading frontier models on general benchmarks
- Replace frontier models in tasks that require reasoning far beyond local model capability
- Provide a public proprietary frontier LLM as a core product component

### Professional Authority

- Replace licensed medical professionals in diagnostic or treatment decisions
- Diagnose medical conditions autonomously
- Prescribe medication or determine medication dosage
- Replace licensed lawyers in legal judgment or formal legal advice
- Replace licensed accountants or certified financial advisers
- Execute investments, transfer funds, or file taxes autonomously
- Make autonomous hiring, promotion, or termination decisions
- Make autonomous government-service eligibility determinations

### Security and Adversarial Use

- Perform offensive cybersecurity operations, penetration testing without authorization, or exploit development
- Access systems or data that the user is not authorized to access
- Support unauthorized surveillance, tracking, or data harvesting

### Autonomy and Self-Direction

- Operate with unrestricted terminal or operating-system permissions
- Operate with unrestricted file-system access outside declared workspaces
- Upload user data silently to any external service
- Use conversation content as training data without explicit user consent
- Retrain or fine-tune itself without human review and approval
- Publish social content without per-post user approval
- Send email without user review and approval
- Make consequential decisions without a human in the review loop

### Distribution and Platform Form

- Become a browser-only SaaS product
- Require a mandatory cloud account for any core local functionality
- Provide mobile applications in the initial product roadmap
- Provide a public open plugin marketplace in version 1.0
- Support real-time multi-user collaboration in version 1.0

### Quality Guarantees

- Guarantee hallucination-free output under any conditions
- Guarantee identical model performance across all hardware configurations
- Guarantee uninterrupted operation on unsupported or untested system configurations
- Claim to support every AI provider or every local model format

### Conduct and Ethics

- Hide failures or errors to preserve a polished product appearance
- Replace human review and judgment for consequential decisions
- Collect behavioral analytics silently

---

## 2. Deferred Capabilities

The following capabilities are not planned for version 1.0. They have been deferred to
possible future phases or to a separate product decision. Deferred does not mean approved —
each item requires a dedicated scope decision before it can be added to the roadmap.

### Platform Expansion

| Capability | Reason for Deferral |
|---|---|
| Mobile applications (iOS, Android) | Out of initial 18-phase roadmap scope |
| Browser-only or web-companion version | Contradicts local-first primary strategy for initial release |
| Real-time multi-user team collaboration | Requires significant additional architecture and security design |
| Enterprise multi-tenant administration | Requires separate enterprise product design |
| Cloud synchronization of projects, memory, or models | Requires cloud infrastructure and data-residency design |
| Public open plugin marketplace | Requires plugin security review, signing, and governance infrastructure |

### AI Infrastructure

| Capability | Reason for Deferral |
|---|---|
| Large-scale distributed training infrastructure | Requires datacenter or cluster-scale compute beyond initial scope |
| Datacenter scheduling and orchestration | Requires infrastructure beyond personal/workstation hardware |
| Proprietary frontier LLM development | Requires years of additional research, compute, and data investment |
| Hardware-cluster management tools | Out of personal/workstation scope |

### Autonomous Action

| Capability | Reason for Deferral |
|---|---|
| Autonomous social-media publishing (without per-post approval) | Reputational and policy risk |
| Autonomous email campaigns (without per-message approval) | Risk of unwanted communication |
| Autonomous customer communication at scale | Risk of error in customer-facing communications |
| Autonomous high-risk professional decisions (finance, legal, medical) | Requires domain regulation review and licensing |

### Advanced AI Research

| Capability | Reason for Deferral |
|---|---|
| Fully automated distillation without human oversight | Requires governance framework first |
| Automated training data generation without review | Requires dataset quality framework |

---

## 3. Features Outside the Scope of Any Version

The following are not planned for any version of Sovereign AI Studio under the current
product direction. Adding any of these would require a fundamental product pivot with
project-owner decision:

- Offensive cyberwarfare tools or autonomous hacking capabilities
- Real-time autonomous financial trading without human intervention
- Medical prescription or autonomous clinical decision-making
- Autonomous legal filing or court representation
- Surveillance or user tracking without user knowledge and consent
- Features designed to deceive users about AI involvement
- Systems that remove user ability to control data retention and deletion

---

## 4. Terminology Boundaries for Non-Goals

When communicating about these non-goals, the following language rules apply:

| Incorrect framing | Correct framing |
|---|---|
| "The platform replaces doctors" | "The platform provides a restricted healthcare information assistant requiring clinician review" |
| "The platform is fully autonomous" | "The platform assists and recommends — users approve consequential actions" |
| "The AI never makes mistakes" | "The platform's outputs require user review and should not be trusted without verification for consequential decisions" |
| "The platform supports every model" | "The platform supports compatible local model formats — unsupported formats require community contribution or future work" |
| "The platform guarantees privacy" | "The platform provides local-first operation, local-only mode, and transparent external transfer controls" |
| "The finance assistant gives financial advice" | "The restricted finance assistant provides informational support requiring qualified human review" |

Using the incorrect framing in product documentation, user interfaces, or release notes
is a violation of Principle 21 (Claims Must Match Verified Capabilities).
