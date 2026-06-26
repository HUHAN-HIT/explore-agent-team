# Explore Agent Team Skill Design

## 1. Background

Large engineering projects are difficult for beginners to understand because business logic is usually scattered across routes, services, models, jobs, configuration, tests, and historical conventions. A new reader often lacks three things:

- A reliable map of the project structure.
- A business-oriented explanation of what each module does.
- Evidence that links explanations back to concrete files, functions, APIs, schemas, tests, or runtime commands.

This project will implement a Codex skill named `explore-agent-team`. The skill coordinates an agent team to investigate a repository, organize business logic by module and flow, and produce a detailed beginner-friendly report with evidence.

## 2. Goal

Build a reusable skill that helps a beginner understand a large codebase by producing a structured business-logic report.

The report must answer:

- What does this project do?
- What are the main modules and business capabilities?
- Where are the key entry points?
- How do the main business flows run end to end?
- What data models, APIs, events, jobs, and external systems matter?
- How can a newcomer read, run, and verify the project safely?
- What is confirmed by code evidence, what is inferred, and what remains unknown?

## 3. Non-Goals

The skill will not:

- Rewrite or refactor the target project.
- Invent business meaning without evidence.
- Produce only a shallow directory summary.
- Depend on one framework or programming language.
- Require all repositories to be Git repositories.
- Force live network access or production service access.

## 4. Recommended Approach

Use a multi-agent, evidence-driven investigation workflow.

Compared with a single-agent summary, this approach is better for large projects because different agents can focus on architecture, modules, business flows, data contracts, runtime behavior, and final report quality. Each agent produces structured findings with evidence. A final editor merges those findings into a coherent report for beginners.

The core design choice is:

- The skill should guide analysis through roles and evidence schemas.
- Scripts should collect deterministic project snapshots.
- Reference files should hold detailed templates and checklists.
- The final report should separate facts, inferences, and unknowns.

## 5. Skill Name And Triggering

Skill name:

```text
explore-agent-team
```

Trigger when the user asks to:

- Understand a large or unfamiliar engineering project.
- Analyze business logic by module.
- Create a project investigation report.
- Use an agent team to inspect a codebase.
- Explain architecture, modules, APIs, data flows, jobs, or business flows for newcomers.
- Produce onboarding documentation from source code.

Example user requests:

- "我是新手，帮我读懂这个工程的业务逻辑。"
- "请用 agent team 分析这个项目，并输出模块说明报告。"
- "帮我梳理这个仓库的业务流程、核心模块和调用链。"
- "给我一份新人接手项目的代码导读文档。"

## 6. User Experience

The skill should feel like a guided codebase investigation.

Expected interaction:

1. The user asks to understand a repository.
2. Codex uses the skill and scans the project structure.
3. Codex identifies language, framework, entry points, tests, build files, and major modules.
4. Codex launches or simulates a team of role-specific investigations depending on available tooling.
5. Codex merges findings into a beginner-friendly report.
6. Codex lists evidence and uncertainty clearly.

The user should not need to know the framework in advance. If the repository is too large, the skill should first produce a navigation map and propose a phased investigation plan.

## 7. Agent Team Roles

### 7.1 Coordinator

Responsibilities:

- Identify repository type, languages, frameworks, and build tools.
- Locate README files, docs, package/build files, configuration, tests, and runtime entry points.
- Divide the project into investigation areas.
- Maintain a list of unknowns and risks.

Inputs:

- Project root.
- User's stated focus, if any.
- Snapshot output from helper scripts.

Outputs:

- Investigation plan.
- Module candidates.
- Entry point candidates.
- Agent assignment list.

### 7.2 Architecture Mapper

Responsibilities:

- Explain the system shape at a high level.
- Identify layers such as UI, API, application services, domain, persistence, jobs, integrations, infrastructure, and tests.
- Map important directories to responsibilities.
- Find startup paths and configuration boundaries.

Outputs:

- Architecture overview.
- Directory map.
- Runtime and deployment notes.
- Evidence references.

### 7.3 Module Analyst

Responsibilities:

- Analyze each major module.
- Explain module responsibility in business language.
- Identify key files, classes, functions, and dependencies.
- Describe inputs, outputs, state changes, and important decisions.

Outputs:

- Module detail records.
- Dependency notes.
- Evidence references.
- Confidence level per module.

### 7.4 Business Flow Tracer

Responsibilities:

- Trace end-to-end business flows from user actions, API routes, CLI commands, jobs, event handlers, or tests.
- Identify the sequence of components involved.
- Explain business rules and decision points.
- Highlight where data is created, validated, transformed, and persisted.

Outputs:

- Flow diagrams or step lists.
- Entry points and terminal effects.
- Business rules with evidence.
- Unknown or ambiguous flow steps.

### 7.5 Data And Contract Analyst

Responsibilities:

- Identify key domain entities and data models.
- Inspect schemas, DTOs, migrations, API contracts, event payloads, configuration files, and external dependency contracts.
- Explain how data moves between modules.
- Detect mismatches or undocumented assumptions when visible.

Outputs:

- Entity map.
- API and contract summary.
- Data flow notes.
- Evidence references.

### 7.6 Runtime And Test Analyst

Responsibilities:

- Identify how to install, build, run, and test the project.
- Find representative tests that reveal business behavior.
- Explain safe verification commands.
- Mark commands that may require network, credentials, external services, or elevated access.

Outputs:

- Runtime guide.
- Test guide.
- Verification command list.
- Risks and prerequisites.

### 7.7 Report Editor And Reviewer

Responsibilities:

- Merge all structured findings.
- Remove duplication and inconsistent terminology.
- Convert implementation details into beginner-friendly explanations.
- Preserve evidence links.
- Separate confirmed facts, inferences, and unknowns.
- Produce the final report.

Outputs:

- Final business-logic report.
- Evidence appendix.
- Open questions.
- Suggested reading path.

## 8. Investigation Workflow

### Phase 1: Project Snapshot

Collect a lightweight snapshot:

- Directory tree, excluding heavy folders such as `.git`, `node_modules`, build outputs, caches, virtual environments, and generated artifacts.
- Package/build files.
- README and documentation files.
- Test files.
- Entry point candidates.
- Configuration files.
- API route files, CLI files, job files, or framework-specific conventions where detectable.

The snapshot should be saved or displayed compactly enough to avoid flooding the main chat.

### Phase 2: Repository Classification

Classify:

- Language and framework.
- Application type.
- Build/test commands.
- Top-level module boundaries.
- Business-facing entry points.
- Evidence quality.

Application type examples:

- Web application.
- Backend API.
- CLI tool.
- Worker/job service.
- Library/package.
- Monorepo.
- Mixed system.

### Phase 3: Agent Assignment

Create investigation assignments from repository evidence.

For small projects, roles may be simulated in one pass.

For large projects, independent subagents may inspect separate areas:

- Architecture and entry points.
- Module group A.
- Module group B.
- API and contracts.
- Tests and runtime.

Every assignment must request structured findings, not free-form impressions.

### Phase 4: Evidence Collection

Each finding must include:

- Claim.
- Evidence path.
- Evidence type.
- Confidence level.
- Reasoning.
- Unknowns.

Evidence types:

- `file`
- `function`
- `class`
- `route`
- `schema`
- `migration`
- `test`
- `config`
- `command-output`
- `documentation`
- `inference`

Confidence levels:

- `high`: directly supported by code or tests.
- `medium`: supported by naming, structure, and partial call flow.
- `low`: plausible but not fully confirmed.

### Phase 5: Synthesis

The report editor merges findings into:

- Project overview.
- Newcomer reading path.
- Business capability map.
- Module explanations.
- Core business flows.
- Data and contract map.
- Runtime and test guide.
- Risks and unknowns.
- Evidence appendix.

### Phase 6: Review

Before final output, check:

- Are there unsupported claims?
- Are facts and inferences separated?
- Are important modules missing?
- Are file paths accurate?
- Are beginner explanations clear?
- Is the report too shallow or too noisy?

## 9. Final Report Template

The generated report should use this structure.

```markdown
# Project Business Logic Report

## 1. Executive Summary

## 2. How To Read This Project

## 3. Technology And Runtime Overview

## 4. Top-Level Directory Map

## 5. Business Capability Map

## 6. Module Details

| Module | Business Responsibility | Key Entry Points | Depends On | Evidence | Confidence |
| --- | --- | --- | --- | --- | --- |

## 7. Core Business Flows

### Flow 1: <name>

1. Entry point:
2. Main steps:
3. Business rules:
4. Data changes:
5. Exit condition:
6. Evidence:
7. Unknowns:

## 8. Data Models And Contracts

## 9. APIs, CLI Commands, Jobs, And Events

## 10. External Dependencies And Configuration

## 11. Tests And Verification

## 12. Risks, Unknowns, And Follow-Up Questions

## 13. Evidence Appendix
```

## 10. Proposed Skill File Structure

```text
explore-agent-team/
  SKILL.md
  agents/
    openai.yaml
  references/
    investigation-playbook.md
    agent-roles.md
    evidence-schema.md
    report-template.md
  scripts/
    collect_project_snapshot.py
    summarize_tree.py
    merge_findings.py
```

### 10.1 `SKILL.md`

Purpose:

- Keep the skill body concise.
- Explain when to use the skill.
- Define the top-level workflow.
- Tell Codex which reference files to read for detailed behavior.
- Require evidence-first reporting.

Expected sections:

- Overview.
- Quick workflow.
- Project snapshot rules.
- When to read each reference file.
- Output requirements.
- Safety and evidence rules.

### 10.2 `references/investigation-playbook.md`

Purpose:

- Provide the detailed investigation checklist.
- Define scanning order by project type.
- Include heuristics for common frameworks.
- Explain how to identify module boundaries.

Contents:

- Universal scan sequence.
- README/docs scan.
- Build/test/config scan.
- Entry point discovery.
- Module discovery.
- Flow tracing.
- Runtime verification.
- Large-repository phased strategy.

### 10.3 `references/agent-roles.md`

Purpose:

- Define the agent team.
- Provide role prompts and expected outputs.
- Keep team behavior consistent across repositories.

Contents:

- Coordinator role.
- Architecture Mapper role.
- Module Analyst role.
- Business Flow Tracer role.
- Data And Contract Analyst role.
- Runtime And Test Analyst role.
- Report Editor role.
- Assignment templates.

### 10.4 `references/evidence-schema.md`

Purpose:

- Standardize evidence collection and prevent unsupported claims.

Contents:

- Finding schema.
- Confidence rules.
- Evidence types.
- Unknown handling.
- Claim validation checklist.
- Example findings.

### 10.5 `references/report-template.md`

Purpose:

- Provide the final report format.
- Keep reports consistent and beginner-friendly.

Contents:

- Full report template.
- Module table template.
- Flow template.
- Entity map template.
- Evidence appendix template.
- Writing style rules.

### 10.6 `scripts/collect_project_snapshot.py`

Purpose:

- Collect deterministic repository facts before analysis.
- Avoid manually retyping scanning logic.

Inputs:

- Project root.
- Optional output path.
- Optional max depth.

Outputs:

- JSON snapshot containing:
  - directory summary
  - language indicators
  - build files
  - docs
  - tests
  - config files
  - likely entry points
  - ignored paths

### 10.7 `scripts/summarize_tree.py`

Purpose:

- Produce a compact directory tree for human reading.
- Exclude noisy paths.

Inputs:

- Project root.
- Max depth.
- Ignore pattern list.

Outputs:

- Markdown directory tree.

### 10.8 `scripts/merge_findings.py`

Purpose:

- Merge structured findings from multiple agents into a single report draft.

Inputs:

- JSON or Markdown findings files.
- Report template.

Outputs:

- Draft Markdown report.
- Missing evidence warnings.
- Duplicate claim warnings.

## 11. Data Structures

### 11.1 Finding

```json
{
  "claim": "The billing module creates invoices from approved orders.",
  "business_area": "Billing",
  "module": "billing",
  "evidence": [
    {
      "type": "file",
      "path": "src/billing/invoice_service.py",
      "symbol": "InvoiceService.create_from_order",
      "note": "Creates invoice records after order approval."
    }
  ],
  "confidence": "high",
  "reasoning": "The service method is called from the order approval flow and writes invoice records.",
  "unknowns": []
}
```

### 11.2 Module Summary

```json
{
  "module": "orders",
  "business_responsibility": "Handles order creation, validation, approval, and status changes.",
  "key_files": [
    "src/orders/order_service.py",
    "src/orders/order_controller.py"
  ],
  "entry_points": [
    "POST /orders",
    "POST /orders/{id}/approve"
  ],
  "dependencies": [
    "customers",
    "billing",
    "inventory"
  ],
  "important_rules": [
    "Orders must pass validation before approval."
  ],
  "evidence": [
    "src/orders/order_service.py",
    "tests/orders/test_approval.py"
  ],
  "confidence": "high"
}
```

### 11.3 Business Flow

```json
{
  "name": "Order Approval",
  "entry_point": "POST /orders/{id}/approve",
  "steps": [
    "Load order by id.",
    "Validate order status.",
    "Reserve inventory.",
    "Create invoice.",
    "Mark order as approved."
  ],
  "business_rules": [
    "Only pending orders can be approved."
  ],
  "data_changes": [
    "orders.status changes from pending to approved",
    "inventory reservations are created",
    "invoice record is created"
  ],
  "evidence": [
    "src/orders/order_controller.py",
    "src/orders/order_service.py",
    "src/billing/invoice_service.py"
  ],
  "unknowns": [
    "Payment settlement timing is not visible in this flow."
  ],
  "confidence": "medium"
}
```

## 12. Safety And Quality Rules

The skill must enforce these rules:

- Do not run destructive commands.
- Do not access production systems unless the user explicitly asks and approves.
- Prefer read-only inspection.
- If tests or commands require network, credentials, databases, or containers, report prerequisites before running.
- Do not claim business intent without evidence.
- Use exact file paths in evidence.
- Mark inferred conclusions clearly.
- Preserve uncertainty instead of filling gaps with guesses.
- Keep raw high-volume output out of the main report.

## 13. Beginner-Friendly Writing Rules

The final report should:

- Explain code in business terms first, implementation terms second.
- Use short sections and tables.
- Provide a recommended reading order.
- Define project-specific terms when first used.
- Prefer "This module is responsible for..." over vague labels.
- Include examples of real flows where possible.
- Include "what to inspect next" for each major area.

The report should avoid:

- Pure file listings without explanation.
- Framework jargon without context.
- Unsupported claims.
- Excessively long pasted code snippets.
- Treating tests as implementation unless they are clearly executable examples of behavior.

## 14. Implementation Plan

### Milestone 1: Skill Skeleton

Create the skill directory:

```text
explore-agent-team/
```

Add:

- `SKILL.md`
- `agents/openai.yaml`
- `references/investigation-playbook.md`
- `references/agent-roles.md`
- `references/evidence-schema.md`
- `references/report-template.md`
- `scripts/collect_project_snapshot.py`
- `scripts/summarize_tree.py`
- `scripts/merge_findings.py`

Acceptance criteria:

- The skill has valid frontmatter.
- The skill description clearly triggers for project business-logic investigation.
- Reference files are linked from `SKILL.md`.

### Milestone 2: Core Skill Instructions

Implement `SKILL.md`.

Acceptance criteria:

- It stays concise.
- It directs Codex to inspect the repository before summarizing.
- It requires evidence-first findings.
- It tells Codex when to read each reference file.
- It defines final output expectations.

### Milestone 3: Investigation References

Implement:

- `investigation-playbook.md`
- `agent-roles.md`
- `evidence-schema.md`
- `report-template.md`

Acceptance criteria:

- Each role has clear responsibilities and output format.
- The evidence schema prevents unsupported conclusions.
- The report template is complete enough to use directly.
- The playbook supports unknown project types.

### Milestone 4: Snapshot Scripts

Implement:

- `collect_project_snapshot.py`
- `summarize_tree.py`

Acceptance criteria:

- Scripts run without external dependencies.
- Scripts ignore noisy folders.
- Scripts produce deterministic output.
- Scripts work on empty directories and non-Git directories.
- Scripts handle Windows paths.

### Milestone 5: Findings Merge Script

Implement `merge_findings.py`.

Acceptance criteria:

- It accepts structured finding files.
- It emits a Markdown draft report.
- It warns about claims without evidence.
- It groups findings by module and flow.

### Milestone 6: Validation

Validate with:

- An empty directory.
- A small single-language project.
- A multi-directory project with tests and config.

Acceptance criteria:

- The skill does not fail on sparse projects.
- The report clearly marks missing evidence.
- The output is useful to a beginner.

### Milestone 7: Forward Test

Use the skill on a real repository.

Acceptance criteria:

- The output contains a project overview, module map, at least one business flow, and an evidence appendix.
- Unsupported claims are either removed or marked as low-confidence inference.
- The report gives a clear reading path for newcomers.

## 15. Test Strategy

### Static Validation

- Validate `SKILL.md` frontmatter.
- Validate `agents/openai.yaml`.
- Run script syntax checks.

### Unit Tests

Test helper scripts for:

- Directory ignoring.
- Entry point detection.
- Build file detection.
- Test file detection.
- Empty directory handling.
- Windows path handling.

### Golden Report Tests

Use sample fixture projects and compare generated report sections against expected outputs:

- Small CLI project.
- Small web API project.
- Project with tests but no README.
- Project with README but weak code organization.

### Manual Review

Review generated reports for:

- Beginner readability.
- Evidence quality.
- Clear uncertainty handling.
- Useful module boundaries.

## 16. Risks And Mitigations

### Risk: Reports Become Too Generic

Mitigation:

- Require exact evidence paths.
- Require module-specific responsibilities.
- Include flow tracing, not only directory summaries.

### Risk: Reports Become Too Noisy

Mitigation:

- Keep raw evidence in appendices.
- Use tables for module summaries.
- Put detailed findings behind concise summaries.

### Risk: Agents Invent Business Meaning

Mitigation:

- Use confidence levels.
- Require evidence for claims.
- Mark inferred business intent clearly.

### Risk: Large Repositories Exceed Context

Mitigation:

- Use snapshots.
- Analyze in phases.
- Split by modules.
- Keep raw outputs in files when possible.

### Risk: Framework-Specific Assumptions Break

Mitigation:

- Start with universal scanning.
- Treat framework detection as a hint, not a requirement.
- Keep framework-specific heuristics in the playbook.

## 17. Delivery Definition

The first usable version is complete when:

- The skill can be discovered by Codex.
- It can inspect a repository and produce a beginner-friendly business-logic report.
- It includes role guidance, evidence schema, and report template.
- Helper scripts can collect a project snapshot.
- The skill has been tested on at least one representative project.

The ideal version is complete when:

- It supports multi-agent investigation cleanly.
- It can merge structured findings.
- It produces consistent reports across different project types.
- It is resilient to sparse documentation and incomplete tests.

## 18. Recommended Next Step

Implement the minimum usable skill:

1. Create `SKILL.md`.
2. Create the four reference files.
3. Create `collect_project_snapshot.py`.
4. Validate against this empty project and one real repository.

After that, add `summarize_tree.py` and `merge_findings.py` to improve automation and consistency.

## 20. Mermaid Architecture And UML Capability Addendum

This addendum extends the skill with mandatory Mermaid-based architecture and UML-style reporting. The skill must not only describe business logic in prose. It must also summarize the target project through diagrams that help beginners see structure, lifecycle, and interaction order.

### 20.1 Capability Requirement

The skill must generate Mermaid diagrams when the target repository exposes enough evidence. Diagrams are required analysis outputs, not decorative illustrations.

Required diagram categories:

- Overall project architecture diagram.
- Major module architecture diagrams.
- State machine diagrams for workflow or business object status rotation.
- Sequence diagrams for core business flows.
- Data model or contract diagrams when schema evidence exists.
- Process flow diagrams for jobs, queues, event pipelines, CLI workflows, or orchestration logic.

Every diagram must be evidence-backed. If a node or edge is inferred, the report must mark it as inference and assign a confidence level.

### 20.2 Mermaid Syntax Rules

The skill must follow these Mermaid rules:

- Use fenced code blocks with `mermaid` language tags.
- Use `flowchart TD` for architecture, module, and process diagrams.
- Use `sequenceDiagram` for timed interactions.
- Use `stateDiagram-v2` for lifecycle and state rotation diagrams.
- Use `erDiagram` only when entity relationships are visible from schemas, migrations, ORM models, or tests.
- Quote node labels that contain spaces.
- Use subgraph IDs separate from display names.
- Split crowded diagrams into smaller diagrams.
- Put evidence notes below diagrams instead of overloading node labels.

### 20.3 Skill Internal Architecture

The implemented skill should use this architecture:

```mermaid
flowchart TD
  user["User Request"] --> skill["explore-agent-team SKILL.md"]
  skill --> snapshot["Project Snapshot Scripts"]
  skill --> refs["Reference Guides"]
  snapshot --> coordinator["Coordinator"]
  refs --> coordinator
  coordinator --> arch["Architecture Mapper"]
  coordinator --> module["Module Analyst"]
  coordinator --> flow["Business Flow Tracer"]
  coordinator --> data["Data And Contract Analyst"]
  coordinator --> runtime["Runtime And Test Analyst"]
  arch --> findings["Structured Findings"]
  module --> findings
  flow --> findings
  data --> findings
  runtime --> findings
  findings --> editor["Report Editor And Reviewer"]
  editor --> report["Business Logic Report With Mermaid Diagrams"]
```

### 20.4 Skill Resource Architecture

The skill should keep high-level routing in `SKILL.md`, detailed reusable instructions in `references/`, and deterministic scanning or merge logic in `scripts/`.

```mermaid
flowchart TD
  subgraph skillroot["explore-agent-team"]
    skillmd["SKILL.md"]
    agents["agents/openai.yaml"]
    subgraph refs["references"]
      playbook["investigation-playbook.md"]
      roles["agent-roles.md"]
      evidence["evidence-schema.md"]
      diagrams["diagram-guide.md"]
      template["report-template.md"]
    end
    subgraph scripts["scripts"]
      snapshot["collect_project_snapshot.py"]
      tree["summarize_tree.py"]
      merge["merge_findings.py"]
    end
  end
  skillmd --> playbook
  skillmd --> roles
  skillmd --> evidence
  skillmd --> diagrams
  skillmd --> template
  snapshot --> tree
  merge --> template
```

The `diagram-guide.md` reference is now part of the planned skill resources. It should define Mermaid templates, evidence rules, and syntax guardrails.

### 20.5 Investigation State Machine

The skill should model its own investigation flow as a state machine so long-running analysis can be resumed and reviewed.

```mermaid
stateDiagram-v2
  [*] --> Intake
  Intake --> Snapshot: project root confirmed
  Snapshot --> Classify: snapshot collected
  Classify --> AssignAgents: modules and entry points found
  AssignAgents --> Investigate: assignments created
  Investigate --> CollectEvidence: findings produced
  CollectEvidence --> Synthesize: evidence normalized
  Synthesize --> DrawDiagrams: report sections drafted
  DrawDiagrams --> Review: Mermaid diagrams generated
  Review --> Done: report passes checks
  Review --> Rework: missing evidence or invalid diagram
  Rework --> Investigate: more source inspection needed
  Done --> [*]
```

### 20.6 Agent Team Sequence

The normal multi-agent interaction should follow this sequence:

```mermaid
sequenceDiagram
  actor User
  participant Codex
  participant Coordinator
  participant ArchitectureMapper
  participant ModuleAnalyst
  participant FlowTracer
  participant DataAnalyst
  participant RuntimeAnalyst
  participant ReportEditor

  User->>Codex: Request project business logic report
  Codex->>Coordinator: Provide project root and user focus
  Coordinator->>Coordinator: Collect snapshot and classify repository
  Coordinator->>ArchitectureMapper: Assign architecture investigation
  Coordinator->>ModuleAnalyst: Assign module investigation
  Coordinator->>FlowTracer: Assign business flow tracing
  Coordinator->>DataAnalyst: Assign data and contract analysis
  Coordinator->>RuntimeAnalyst: Assign runtime and test analysis
  ArchitectureMapper-->>Coordinator: Architecture findings and diagrams
  ModuleAnalyst-->>Coordinator: Module findings and diagrams
  FlowTracer-->>Coordinator: Flow findings, sequences, and state machines
  DataAnalyst-->>Coordinator: Entity and contract findings
  RuntimeAnalyst-->>Coordinator: Verification findings
  Coordinator->>ReportEditor: Send normalized findings
  ReportEditor-->>Codex: Final beginner-friendly report
  Codex-->>User: Report with evidence and Mermaid diagrams
```

### 20.7 Target Project Overall Architecture Template

The final report should include a project-specific version of this diagram when the repository exposes the needed evidence:

```mermaid
flowchart TD
  actor["User Or External Caller"] --> entry["Entry Points"]
  entry --> app["Application Layer"]
  app --> domain["Domain Or Business Services"]
  domain --> data["Persistence Layer"]
  domain --> jobs["Background Jobs"]
  domain --> integrations["External Integrations"]
  data --> store["Database Or Storage"]
  jobs --> queue["Queue Or Scheduler"]
  integrations --> external["External Systems"]
```

Generated diagrams must replace generic labels with names found in the target repository.

### 20.8 Target Module Architecture Template

For each major module, the report should include a module-level Mermaid diagram when enough evidence exists:

```mermaid
flowchart TD
  route["Route Or Command"] --> controller["Controller Or Handler"]
  controller --> service["Application Service"]
  service --> rules["Business Rules"]
  service --> repository["Repository Or Gateway"]
  repository --> model["Model Or Entity"]
  service --> event["Event Or Job Publisher"]
```

The generated diagram should use the target project's own naming. For example, if the project uses handlers, use handler names. If it uses use cases or interactors, use those terms.

### 20.9 State Machine Template

For workflows with statuses, stages, phases, or lifecycle fields, the report should include state rotation diagrams:

```mermaid
stateDiagram-v2
  [*] --> Created
  Created --> Validating: validation starts
  Validating --> Active: validation passes
  Validating --> Rejected: validation fails
  Active --> Suspended: pause condition met
  Suspended --> Active: resume condition met
  Active --> Closed: terminal condition met
  Rejected --> [*]
  Closed --> [*]
```

Generated state names must come from code evidence such as enums, constants, database values, tests, or branch conditions.

### 20.10 Sequence Diagram Template

For core business flows, the report should include sequence diagrams:

```mermaid
sequenceDiagram
  actor Caller
  participant EntryPoint
  participant Service
  participant Repository
  participant Store
  participant Integration

  Caller->>EntryPoint: Submit request
  EntryPoint->>Service: Validate and execute command
  Service->>Repository: Load or persist domain data
  Repository->>Store: Read or write records
  Service->>Integration: Call external dependency when required
  Integration-->>Service: Return result
  Service-->>EntryPoint: Return business outcome
  EntryPoint-->>Caller: Return response
```

Generated messages must name real calls, routes, commands, events, or observable behavior when possible.

### 20.11 Diagram Evidence Requirements

Every diagram in the final report must include one of these evidence patterns:

- A table below the diagram mapping nodes to files or symbols.
- A bullet list naming the files used to construct the diagram.
- Inline confidence notes for inferred relationships.

Example evidence table:

| Diagram Element | Evidence | Confidence |
| --- | --- | --- |
| `OrderController` | `src/orders/order_controller.py` | high |
| `InvoiceService` | `src/billing/invoice_service.py` | high |
| `OrderController --> InvoiceService` | `OrderService.approve_order` calls invoice creation | medium |

### 20.12 Report Template Extension

The final report template must add these sections:

```markdown
## Overall Architecture

Include Mermaid architecture diagram and evidence table.

## Module Architecture Diagrams

Include one Mermaid diagram per major module when evidence exists.

## State Machines And Lifecycle Rules

Include Mermaid state diagrams for important business objects or workflows.

## Core Business Sequence Diagrams

Include Mermaid sequence diagrams for important end-to-end flows.

## Diagram Evidence Appendix

Map diagram nodes and edges to source evidence and confidence levels.
```

### 20.13 Planned File Structure Update

The planned skill file structure should become:

```text
explore-agent-team/
  SKILL.md
  agents/
    openai.yaml
  references/
    investigation-playbook.md
    agent-roles.md
    evidence-schema.md
    diagram-guide.md
    report-template.md
  scripts/
    collect_project_snapshot.py
    summarize_tree.py
    merge_findings.py
```

### 20.14 Additional Acceptance Criteria

The first usable version must also satisfy:

- `SKILL.md` routes diagram work to `references/diagram-guide.md`.
- `report-template.md` includes required Mermaid sections.
- `evidence-schema.md` supports diagram artifacts.
- The skill can produce at least one architecture diagram and one sequence diagram for a representative project.
- The skill marks missing state machine evidence instead of fabricating lifecycle transitions.
- The final report includes a diagram evidence appendix.

### 20.15 Diagram Artifact Schema

```json
{
  "title": "Order Approval Sequence",
  "diagram_type": "sequenceDiagram",
  "mermaid": "sequenceDiagram\n  actor Caller\n  participant OrderController\n  Caller->>OrderController: Approve order",
  "source_findings": [
    "finding-order-approval-entry",
    "finding-order-approval-service"
  ],
  "evidence": [
    {
      "type": "route",
      "path": "src/orders/order_controller.py",
      "symbol": "approve_order",
      "note": "Receives the order approval request."
    }
  ],
  "confidence": "medium",
  "unknowns": [
    "The payment settlement step is not visible in this repository."
  ]
}
```

## 21. Large Module Parallel Investigation Strategy

When the target project has many modules, the skill should use module-scoped subagents. This is a core capability for large codebases, not an optional optimization.

The recommended rule is:

- One important business module should usually get one dedicated Module Subagent.
- One very large module should be split by subdomain, entry flow, or internal layer.
- Several small utility, infrastructure, or support modules may be grouped under one subagent.
- Cross-module business flows must be handled by a separate Business Flow Tracer, not owned by one module agent.
- Shared contracts, schemas, and entities must be summarized by the Data And Contract Analyst to prevent duplicated or conflicting explanations.

### 21.1 Why Module Subagents Are Needed

Large repositories create three recurring problems:

- A single agent loses detail when too many modules compete for context.
- Directory-level summaries miss real business responsibilities.
- Final reports become shallow when module internals are not read deeply.

Module Subagents solve this by giving each important module a focused investigation pass. Each subagent reads the module deeply, writes a module report fragment, and attaches exact evidence. The final Report Editor then turns these fragments into one coherent report.

### 21.2 Module Assignment Decision Rules

The Coordinator should assign modules using business boundaries first and directory boundaries second.

Use a dedicated Module Subagent when a candidate area has any of these signals:

- It exposes user-facing or API-facing behavior.
- It owns important domain entities.
- It has its own service, controller, handler, job, command, adapter, or repository layer.
- It has tests that describe business behavior.
- It participates in core workflows.
- It has lifecycle statuses, state machines, or approval flows.
- It integrates with external systems.

Group modules together when:

- They are tiny helper modules.
- They only contain constants, formatting, generic utilities, or thin wrappers.
- They are infrastructure-only and not central to the user's requested business understanding.
- They are tightly coupled and make more sense as one conceptual area.

Split a large module when:

- It contains multiple business capabilities.
- It has several unrelated entry points.
- It contains multiple state machines.
- It has more files than one subagent can inspect deeply in one pass.
- It mixes API handlers, jobs, data contracts, and domain services in a way that would produce an oversized report fragment.

### 21.3 Coordinator Assignment Output

Before dispatching module subagents, the Coordinator should produce an assignment table:

| Assignment ID | Scope | Reason | Key Paths | Expected Diagrams | Risk |
| --- | --- | --- | --- | --- | --- |
| `module-orders` | Orders business module | Owns order lifecycle and approval APIs | `src/orders`, `tests/orders` | module, state, sequence | high |
| `module-shared-utils` | Shared utility group | Small helpers used by many modules | `src/common`, `src/utils` | dependency flow if needed | low |

The Coordinator should also identify cross-cutting scopes that should not be assigned to only one module:

- Authentication and authorization.
- Shared data models.
- Event bus and job orchestration.
- API response contracts.
- Persistence and migration conventions.
- Global configuration.

### 21.4 Module Subagent Contract

Each Module Subagent owns a module report fragment, not the final report. Its job is to produce complete local evidence that the editor can trust.

Each module fragment must include:

- Module name.
- Business responsibility in beginner-friendly language.
- Key paths inspected.
- Entry points.
- Important files, classes, functions, routes, jobs, and tests.
- Internal architecture summary.
- Mermaid module architecture diagram when evidence supports it.
- State machine diagram when statuses or lifecycle transitions exist.
- Sequence diagram for the most important module-local flow.
- Dependencies used by the module.
- Downstream consumers or callers when visible.
- Business rules.
- Data read, written, emitted, or consumed.
- Evidence table.
- Confidence level.
- Unknowns and follow-up questions.

The subagent must avoid:

- Explaining unrelated modules in detail.
- Claiming global business intent from local evidence alone.
- Drawing cross-module conclusions without marking them as inference.
- Producing final-report prose that assumes no editor will review it.

### 21.5 Module Fragment Schema

```json
{
  "assignment_id": "module-orders",
  "module_name": "Orders",
  "business_responsibility": "Handles order creation, validation, approval, and lifecycle changes.",
  "scope": {
    "paths": [
      "src/orders",
      "tests/orders"
    ],
    "excluded_paths": [
      "src/orders/generated"
    ]
  },
  "entry_points": [
    {
      "kind": "route",
      "name": "POST /orders/{id}/approve",
      "path": "src/orders/order_controller.py",
      "confidence": "high"
    }
  ],
  "key_components": [
    {
      "name": "OrderService",
      "kind": "service",
      "path": "src/orders/order_service.py",
      "responsibility": "Coordinates validation and approval state changes."
    }
  ],
  "business_rules": [
    {
      "rule": "Only pending orders can be approved.",
      "evidence": [
        "src/orders/order_service.py",
        "tests/orders/test_approval.py"
      ],
      "confidence": "high"
    }
  ],
  "diagrams": [
    {
      "title": "Orders Module Architecture",
      "diagram_type": "flowchart TD",
      "confidence": "medium"
    }
  ],
  "dependencies": [
    {
      "module": "Billing",
      "relationship": "Creates invoice after approval.",
      "evidence": [
        "src/orders/order_service.py"
      ],
      "confidence": "medium"
    }
  ],
  "unknowns": [
    "Payment settlement timing is not visible in the orders module."
  ]
}
```

### 21.6 Module Subagent Prompt Template

The skill should include this prompt template in `references/agent-roles.md`:

```text
You are the Module Subagent for assignment <assignment_id>.

Scope:
- Inspect only these paths first: <paths>.
- You may inspect directly referenced files outside the scope only when needed to explain dependencies.
- Do not summarize the whole repository.

Goal:
- Explain this module's business responsibility for a beginner.
- Identify entry points, core components, business rules, data changes, dependencies, tests, and unknowns.
- Produce Mermaid diagrams when evidence supports them.

Required output:
- Module summary.
- Evidence-backed component table.
- Module architecture diagram.
- State machine diagram if lifecycle states exist.
- Sequence diagram for the most important local flow.
- Dependency notes.
- Unknowns and confidence levels.

Evidence rules:
- Cite exact file paths and symbols when possible.
- Mark inferred relationships as inference.
- Do not invent business meaning.
```

### 21.7 Merge And Review Rules

The Report Editor must treat module fragments as inputs, not final truth.

Merge responsibilities:

- Normalize module names and terminology.
- Remove duplicate explanations.
- Resolve contradictory claims by checking evidence.
- Promote cross-module dependencies into the global architecture section.
- Promote multi-module flows into the core business flow section.
- Keep module-local details in module chapters.
- Preserve each module fragment's unknowns.

Contradiction handling:

- If two module subagents describe the same relationship differently, the editor must mark a conflict and inspect evidence before choosing wording.
- If evidence is insufficient, the final report must say the relationship is unclear.
- If one module claims ownership of a flow but another module is the real entry point, the report must distinguish "entry owner" from "business rule owner".

### 21.8 Parallel Investigation Flow

```mermaid
flowchart TD
  coordinator["Coordinator"] --> map["Build Module Assignment Map"]
  map --> m1["Module Subagent A"]
  map --> m2["Module Subagent B"]
  map --> m3["Module Subagent C"]
  map --> flow["Business Flow Tracer"]
  map --> data["Data And Contract Analyst"]
  m1 --> fragments["Module Fragments"]
  m2 --> fragments
  m3 --> fragments
  flow --> crossflow["Cross-Module Flow Findings"]
  data --> contracts["Shared Contract Findings"]
  fragments --> editor["Report Editor"]
  crossflow --> editor
  contracts --> editor
  editor --> report["Unified Report"]
```

### 21.9 Module Coverage Matrix

The final report should include a coverage matrix for large repositories:

| Module | Assigned Agent | Coverage | Diagrams | Evidence Quality | Unknowns |
| --- | --- | --- | --- | --- | --- |
| Orders | Module Subagent A | deep | module, state, sequence | high | payment settlement timing |
| Billing | Module Subagent B | deep | module, sequence | medium | external gateway details |
| Shared Utils | Module Subagent C | grouped | none | medium | low business relevance |

Coverage values:

- `deep`: subagent inspected module internals and tests.
- `medium`: subagent inspected key files and entry points.
- `shallow`: only directory or naming evidence was available.
- `skipped`: module was out of scope or irrelevant to the user's request.

### 21.10 Additional Skill Resource

Add a new reference file:

```text
references/module-investigation.md
```

Purpose:

- Define module assignment rules.
- Provide the Module Subagent prompt template.
- Define the module fragment schema.
- Define merge and contradiction handling.
- Provide coverage matrix templates.

`SKILL.md` should route to this file when the repository has many modules or when the user explicitly asks for detailed per-module analysis.

### 21.11 Updated Acceptance Criteria

For large projects, the skill is successful only when:

- The Coordinator creates a module assignment map before deep analysis.
- Important modules have dedicated module fragments.
- Small support modules are intentionally grouped or skipped with reason.
- Each module fragment includes evidence and confidence.
- Mermaid diagrams are generated per module when supported.
- Cross-module flows are synthesized separately from module-local summaries.
- The final report includes a module coverage matrix.
- The editor resolves or records contradictions across module fragments.

## 22. Canonical Design Revision After Adversarial Review

This section is the authoritative revision that resolves conflicts found by the adversarial review. When this section conflicts with earlier sections, this section wins. A later cleanup pass should fold these decisions back into the main body and remove duplicated older milestones.

### 22.1 Non-Negotiable Decisions

The skill must support real subagents.

Single-context role simulation is allowed only as a degraded fallback when the active runtime has no subagent capability. It must not be presented as equivalent to real subagent investigation. Large-module investigation, cross-module flow tracing, independent review, and forward testing must use real subagents when the runtime provides them.

Investigation artifacts must be written to durable files.

Default artifact location:

```text
<target-repository>/docs/explore-agent-team/runs/<run-id>/
```

The user may override this with an explicit output directory:

```text
<user-output-directory>/<run-id>/
```

The skill must never assume chat-only output is enough for large-project investigation. Chat should contain a compact summary and links or paths to the durable report artifacts.

### 22.2 Canonical Resource Manifest

The skill implementation must use this file structure as the single source of truth:

```text
explore-agent-team/
  SKILL.md
  agents/
    openai.yaml
  references/
    investigation-playbook.md
    agent-roles.md
    execution-modes.md
    artifact-layout.md
    evidence-schema.md
    module-investigation.md
    diagram-guide.md
    report-template.md
    command-policy.md
    validation-rubric.md
  scripts/
    collect_project_snapshot.py
    summarize_tree.py
    validate_artifacts.py
    merge_findings.py
```

Resource responsibilities:

| Resource | Responsibility |
| --- | --- |
| `SKILL.md` | Short trigger, routing, workflow, and mandatory real-subagent rule |
| `agents/openai.yaml` | Human-facing metadata plus role catalog references; not the only source of role behavior |
| `investigation-playbook.md` | Repository scan, classification, module discovery, flow tracing |
| `agent-roles.md` | Coordinator, module, architecture, flow, data, runtime, editor role contracts |
| `execution-modes.md` | Real subagent execution, degraded fallback, dispatch rules, retry rules |
| `artifact-layout.md` | Run directory, artifact names, state file, resume behavior |
| `evidence-schema.md` | Versioned JSON schema for findings, evidence, modules, flows, diagrams |
| `module-investigation.md` | Module assignment, module subagent prompt, module fragment schema |
| `diagram-guide.md` | Mermaid templates, syntax guardrails, diagram budgets |
| `report-template.md` | Final report structure and required sections |
| `command-policy.md` | Command risk levels, approval requirements, evidence capture |
| `validation-rubric.md` | Manual and automated acceptance checks |
| `collect_project_snapshot.py` | Deterministic repository snapshot JSON |
| `summarize_tree.py` | Compact Markdown tree from snapshot or filesystem |
| `validate_artifacts.py` | Validate JSON schemas, required files, and Mermaid fences |
| `merge_findings.py` | Merge versioned JSON artifacts into Markdown report |

### 22.3 Execution Modes

The skill must define exactly three execution modes.

#### Mode A: Real Subagent Team

Use when subagent tools are available. This is the default required mode for substantial projects.

Behavior:

1. Coordinator creates a project snapshot and assignment map.
2. Coordinator dispatches role-specific subagents.
3. Each subagent receives only its assignment, relevant snapshot excerpts, required schema, and allowed paths.
4. Each subagent writes or returns a structured JSON artifact.
5. Coordinator validates artifacts.
6. Report Editor merges findings and writes the final report.

Required for:

- Large repositories.
- Multi-module repositories.
- Requests explicitly asking for agent team work.
- Independent module investigations.
- Forward testing the skill itself.

#### Mode B: Real Subagent Team With Phased Batches

Use when the repository is too large for one dispatch wave.

Behavior:

1. Coordinator runs an initial navigation pass.
2. Coordinator creates a phase plan.
3. Subagents run by module group or flow group.
4. The Report Editor emits a partial report after each phase.
5. Later phases append or revise durable artifacts.

Required when:

- Detected module count is greater than 8.
- File count exceeds the configured snapshot budget.
- There are multiple apps or services in a monorepo.
- The user requests deep module-by-module documentation.

#### Mode C: Degraded Single-Context Fallback

Use only when no subagent capability is available.

Rules:

- The report must disclose that independence is degraded.
- The skill may still use the same role prompts and schemas.
- The skill must not claim independent multi-agent review.
- The skill should prefer smaller scope and ask the user to confirm deep analysis if the repository is large.
- The final report should mark coverage as `simulated` for role outputs.

### 22.4 Subagent Dispatch Contract

Every subagent assignment must include:

```json
{
  "schema_version": "explore-agent-team.assignment.v1",
  "run_id": "2026-06-26T070000Z-target-slug",
  "assignment_id": "module-orders",
  "role": "module-subagent",
  "target_root": "E:/path/to/repository",
  "artifact_root": "E:/path/to/repository/docs/explore-agent-team/runs/2026-06-26T070000Z-target-slug",
  "scope": {
    "include_paths": ["src/orders", "tests/orders"],
    "allow_direct_references_outside_scope": true,
    "exclude_paths": ["node_modules", ".git", "dist", "build"]
  },
  "required_outputs": [
    "findings.json",
    "module-fragment.json",
    "module-report.md"
  ],
  "diagram_policy": {
    "required_when_evidence_exists": ["module", "state", "sequence"],
    "max_diagrams": 3
  },
  "evidence_rules": {
    "require_exact_paths": true,
    "mark_inference": true,
    "confidence_values": ["high", "medium", "low"]
  }
}
```

Subagents must return:

- Artifact paths written.
- Coverage summary.
- Warnings and unknowns.
- Any scope expansions used.
- Whether output validated locally.

### 22.5 Artifact Layout

Default run layout:

```text
<artifact-root>/
  run-state.json
  snapshot/
    project-snapshot.json
    tree.md
    classification.json
  assignments/
    assignment-map.json
    module-orders.assignment.json
  findings/
    architecture.findings.json
    module-orders.findings.json
    data-contracts.findings.json
    runtime-tests.findings.json
  fragments/
    module-orders.fragment.json
    module-orders.md
  diagrams/
    overall-architecture.mmd
    module-orders-architecture.mmd
    order-approval-sequence.mmd
    order-lifecycle-state.mmd
  reports/
    project-business-logic-report.md
    project-business-logic-report.summary.md
  validation/
    schema-validation.json
    merge-warnings.json
    review-checklist.md
```

Rules:

- If the target repository is writable, use the repository-local artifact root by default.
- If the target repository is read-only or the user specifies a directory, use the user output directory.
- Never write artifacts outside the repository or user-specified directory without approval.
- If writing into a repository, keep artifacts under `docs/explore-agent-team/runs/` to avoid mixing generated investigation state with source code.
- The final report path must be shown to the user.

### 22.6 Run State Schema

`run-state.json` must track resumability:

```json
{
  "schema_version": "explore-agent-team.run-state.v1",
  "run_id": "2026-06-26T070000Z-target-slug",
  "target_root": "E:/path/to/repository",
  "artifact_root": "E:/path/to/repository/docs/explore-agent-team/runs/2026-06-26T070000Z-target-slug",
  "mode": "real-subagent-team",
  "stage": "collect_evidence",
  "assignments": [
    {
      "assignment_id": "module-orders",
      "role": "module-subagent",
      "status": "completed",
      "artifact_paths": [
        "findings/module-orders.findings.json",
        "fragments/module-orders.fragment.json"
      ],
      "warnings": []
    }
  ],
  "open_questions": [],
  "merge_status": "pending",
  "validation_status": "pending"
}
```

Allowed stages:

```text
intake -> snapshot -> classify -> assign_agents -> investigate -> collect_evidence -> synthesize -> draw_diagrams -> review -> done
```

Failed or partial subagent outputs must be recorded in `run-state.json` instead of disappearing from the final report.

### 22.7 Versioned Artifact Schemas

All machine-merged artifacts must be JSON with stable IDs.

Minimum common fields:

```json
{
  "schema_version": "explore-agent-team.artifact.v1",
  "artifact_id": "finding-orders-approval-rule",
  "artifact_type": "finding",
  "run_id": "2026-06-26T070000Z-target-slug",
  "assignment_id": "module-orders",
  "created_by": "module-subagent",
  "confidence": "high",
  "evidence": []
}
```

Artifact types:

- `finding`
- `module_summary`
- `business_flow`
- `diagram_artifact`
- `module_fragment`
- `classification`
- `assignment_map`
- `merge_warning`

`merge_findings.py` must consume JSON artifacts. Markdown is rendering output, not interchange format, for v1.

### 22.8 Diagram Budget

Mermaid diagrams are required, but bounded.

Default diagram requirements:

- Always generate one overall architecture diagram when evidence exists.
- Generate sequence diagrams for the top 3 core business flows.
- Generate state diagrams only for explicit lifecycle states found in code, schemas, constants, tests, or docs.
- Generate module diagrams only for high-value modules selected by the Coordinator.
- Do not generate more than 12 diagrams in a default report unless the user explicitly requests exhaustive diagrams.

Large-project priority:

1. Overall architecture.
2. Top business flow sequences.
3. State machines for core domain objects.
4. Architecture diagrams for top business modules.
5. Data/contract diagrams.
6. Support-module diagrams only on request.

### 22.9 Command Policy

The skill must classify commands before execution.

| Command Type | Examples | Default Behavior |
| --- | --- | --- |
| Read-only local scan | `rg --files`, read config, inspect tests | allowed |
| Local deterministic script | snapshot and validation scripts | allowed |
| Local tests without external services | unit tests with no network/database | ask if runtime cost is unclear |
| Install/build commands | package install, build tools | ask before running |
| Network/database/container commands | service probes, integration tests | require explicit user approval |
| Destructive commands | delete, reset, migration write, production mutation | forbidden unless user explicitly asks and approves |

Command outputs used as evidence must be saved under:

```text
<artifact-root>/validation/command-evidence/
```

### 22.10 Revised Delivery Phases

#### MVP

Goal: usable evidence-backed report skill with real subagent support available when runtime provides it.

Deliverables:

- `SKILL.md`
- `agents/openai.yaml`
- `references/investigation-playbook.md`
- `references/agent-roles.md`
- `references/execution-modes.md`
- `references/artifact-layout.md`
- `references/evidence-schema.md`
- `references/report-template.md`
- `references/command-policy.md`
- `scripts/collect_project_snapshot.py`
- `scripts/validate_artifacts.py`

MVP must produce:

- Project snapshot.
- Assignment map.
- At least one real subagent assignment when subagent tools are available.
- Structured JSON findings.
- Beginner-readable Markdown report.
- Evidence appendix.
- Durable artifacts in repository or user-specified output directory.

#### v1

Add:

- `references/diagram-guide.md`
- `scripts/summarize_tree.py`
- Mermaid overall architecture diagram.
- Sequence diagrams for top business flows.
- Diagram evidence appendix.

#### v1.1

Add:

- `references/module-investigation.md`
- Module-scoped subagent batching.
- Module fragments.
- Module coverage matrix.
- Top-module architecture diagrams.

#### v2

Add:

- `scripts/merge_findings.py`
- Cross-run resume support.
- Schema-driven merge warnings.
- Multi-phase large-monorepo investigation.
- Rich state machine and ER diagram generation.

### 22.11 Updated Acceptance Criteria

The design is implementation-ready only when these conditions are met:

- Real subagent support is treated as mandatory capability, not optional aspiration.
- Single-context fallback is explicitly degraded.
- All investigation outputs write to the target repository by default or to a user-specified directory.
- Artifact paths are shown in the final response.
- Machine-merged artifacts use versioned JSON schemas with stable IDs.
- The first implementation does not require exhaustive Mermaid or large-module coverage.
- Later diagram and module-subagent capabilities are phased without contradicting MVP scope.
- Command execution policy is explicit.
- Run state and partial failures are recorded durably.

## 23. Claude Code And OpenCode Subagent Runtime Support

This section extends the canonical revision. The skill must support real subagent execution in both Claude Code and OpenCode. Support means the delivered skill bundle includes adapter instructions and copy-ready subagent definitions that can be installed into each runtime and used to dispatch the explore-agent-team roles as real subagents.

### 23.1 Mandatory Runtime Targets

The skill must support these runtimes:

| Runtime | Required Capability | Status In Skill |
| --- | --- | --- |
| Claude Code | Trigger role-specific subagents from project or user agent definitions | mandatory |
| OpenCode | Trigger role-specific subagents with `mode: subagent` definitions | mandatory |
| Codex | Use available subagent tools when present; otherwise degraded fallback | supported but not the only target |

The skill must not be considered complete if only Codex single-context simulation works. Claude Code and OpenCode must each have a documented installation path and a verified dispatch path.

### 23.2 Canonical Resource Manifest Update

Add runtime adapter resources to the skill bundle:

```text
explore-agent-team/
  SKILL.md
  agents/
    openai.yaml
  references/
    investigation-playbook.md
    agent-roles.md
    execution-modes.md
    runtime-adapters.md
    artifact-layout.md
    evidence-schema.md
    module-investigation.md
    diagram-guide.md
    report-template.md
    command-policy.md
    validation-rubric.md
  assets/
    claude-code/
      agents/
        explore-coordinator.md
        explore-architecture-mapper.md
        explore-module-analyst.md
        explore-business-flow-tracer.md
        explore-data-contract-analyst.md
        explore-runtime-test-analyst.md
        explore-report-editor.md
    opencode/
      agents/
        explore-coordinator.md
        explore-architecture-mapper.md
        explore-module-analyst.md
        explore-business-flow-tracer.md
        explore-data-contract-analyst.md
        explore-runtime-test-analyst.md
        explore-report-editor.md
  scripts/
    collect_project_snapshot.py
    summarize_tree.py
    validate_artifacts.py
    merge_findings.py
    install_runtime_agents.py
```

`references/runtime-adapters.md` must be the one-level-deep reference loaded when the user asks about Claude Code, OpenCode, agent installation, subagent triggering, or runtime compatibility.

`assets/claude-code/agents/` and `assets/opencode/agents/` are required because these are runtime-specific deployable resources, not general prose references.

### 23.3 Role Mapping

Both runtimes must expose the same logical roles:

| Logical Role | Claude Code Agent | OpenCode Agent | Required |
| --- | --- | --- | --- |
| Coordinator | `explore-coordinator` | `explore-coordinator` | yes |
| Architecture Mapper | `explore-architecture-mapper` | `explore-architecture-mapper` | yes |
| Module Analyst | `explore-module-analyst` | `explore-module-analyst` | yes |
| Business Flow Tracer | `explore-business-flow-tracer` | `explore-business-flow-tracer` | yes |
| Data And Contract Analyst | `explore-data-contract-analyst` | `explore-data-contract-analyst` | yes |
| Runtime And Test Analyst | `explore-runtime-test-analyst` | `explore-runtime-test-analyst` | yes |
| Report Editor | `explore-report-editor` | `explore-report-editor` | yes |

Optional future roles:

- `explore-cross-module-flow-reviewer`
- `explore-diagram-reviewer`
- `explore-schema-validator`
- `explore-final-arbiter`

### 23.4 Claude Code Adapter Requirements

Claude Code subagents must be shipped as Markdown files under:

```text
assets/claude-code/agents/*.md
```

Installation locations:

```text
<target-repository>/.claude/agents/
~/.claude/agents/
```

Claude Code frontmatter requirements:

```markdown
---
name: explore-module-analyst
description: Investigate one assigned project module and produce evidence-backed module findings, diagrams, and a module report fragment for explore-agent-team.
tools: Read, Grep, Glob
---
```

Claude Code rules:

- Use `name`, `description`, and `tools` frontmatter.
- `tools` must be a comma-separated list.
- Coordinator may use `Read, Grep, Glob, Bash` for read-only evidence collection and local script execution.
- Module, architecture, flow, data, runtime review, and arbiter-like roles should default to read-only tools unless the role writes an artifact.
- Report Editor may use `Read, Write` to create report artifacts when the runtime allows it.
- The main session is responsible for dispatching subagents and merging outputs.

Claude Code trigger example:

```text
Use explore-agent-team on this repository. Create a project snapshot, then dispatch real subagents: explore-architecture-mapper, one explore-module-analyst per selected module, explore-business-flow-tracer, explore-data-contract-analyst, explore-runtime-test-analyst, and explore-report-editor. Write artifacts to docs/explore-agent-team/runs/<run-id>/.
```

Claude Code acceptance check:

- Copy at least `explore-module-analyst.md` into `.claude/agents/`.
- Dispatch it on a tiny fixture module.
- Confirm it returns or writes a schema-valid module fragment.
- Confirm the artifact path is under the configured artifact root.

### 23.5 OpenCode Adapter Requirements

OpenCode subagents must be shipped as Markdown files under:

```text
assets/opencode/agents/*.md
```

Installation locations:

```text
<target-repository>/.opencode/agents/
~/.config/opencode/agents/
```

OpenCode frontmatter requirements:

```markdown
---
description: Investigate one assigned project module and produce evidence-backed module findings, diagrams, and a module report fragment for explore-agent-team.
mode: subagent
temperature: 0.1
tools:
  write: false
  edit: false
  bash: false
---
```

OpenCode rules:

- The filename is the agent name. Do not rely on a `name:` frontmatter field.
- `mode: subagent` is mandatory. Without it, the agent may behave as a primary agent and must be treated as invalid.
- Tools must be an enable/disable map, not a comma-separated list.
- Read-only reviewers should use `write: false`, `edit: false`, `bash: false`.
- Coordinator may allow `bash: true` only for approved read-only scans and local deterministic scripts.
- Report Editor may allow `write: true` only for artifact output under the artifact root.
- Subagents should be invoked by the Coordinator using runtime dispatch or by explicit `@` mention when manual testing.

OpenCode trigger example:

```text
@explore-module-analyst investigate assignment module-orders using the artifact root docs/explore-agent-team/runs/<run-id>/ and return schema-valid module findings.
```

OpenCode acceptance check:

- Copy at least `explore-module-analyst.md` into `.opencode/agents/`.
- Confirm it is dispatchable as a subagent and does not appear as a primary working agent.
- Dispatch it on a tiny fixture module.
- Confirm it returns or writes a schema-valid module fragment.

### 23.6 Runtime Adapter Reference Content

`references/runtime-adapters.md` must include:

- Claude Code installation instructions.
- Claude Code frontmatter schema.
- Claude Code tool allocation per role.
- Claude Code dispatch examples.
- OpenCode installation instructions.
- OpenCode frontmatter schema.
- OpenCode tool map requirements.
- OpenCode dispatch examples.
- Runtime compatibility matrix.
- Verification checklist for both runtimes.
- Known incompatibilities between Claude Code and OpenCode agent files.

The reference must explicitly state that Claude Code and OpenCode agent files are not interchangeable.

### 23.7 Install Script

Add:

```text
scripts/install_runtime_agents.py
```

Purpose:

- Copy packaged agent definitions into a target repository or user-level agent directory.
- Avoid hand-copy mistakes between Claude Code and OpenCode formats.

Required CLI:

```text
python scripts/install_runtime_agents.py --runtime claude-code --target <repo-or-home-scope>
python scripts/install_runtime_agents.py --runtime opencode --target <repo-or-home-scope>
```

Required behavior:

- For `claude-code --target repo`, copy to `<repo>/.claude/agents/`.
- For `claude-code --target user`, copy to `~/.claude/agents/`.
- For `opencode --target repo`, copy to `<repo>/.opencode/agents/`.
- For `opencode --target user`, copy to `~/.config/opencode/agents/`.
- Refuse unknown runtime values.
- Preserve runtime-specific frontmatter.
- Print copied paths.
- Do not overwrite existing files unless `--force` is passed.

### 23.8 Runtime-Specific Agent Validation

`validate_artifacts.py` or a dedicated validation mode must verify runtime agent files.

Claude Code validation:

- Every file has `name`.
- Every file has `description`.
- Every file has `tools` as a comma-separated list.
- Agent names match the role mapping table.

OpenCode validation:

- Every file has `description`.
- Every file has `mode: subagent`.
- Every file uses a tools map when tools are specified.
- No OpenCode file depends on `name:` as the runtime identifier.
- Filenames match the role mapping table.

Cross-runtime validation:

- Same logical roles exist in both runtime asset directories.
- Each role references the same artifact schema version.
- Each role writes or returns compatible output.
- Claude Code and OpenCode instructions are not copied into the wrong runtime directory.

### 23.9 Revised MVP Requirement

MVP now requires Claude Code and OpenCode subagent support.

MVP deliverables must include:

- `references/runtime-adapters.md`
- `assets/claude-code/agents/*.md`
- `assets/opencode/agents/*.md`
- `scripts/install_runtime_agents.py`
- Runtime-specific validation checks.

MVP acceptance now requires:

- At least one Claude Code subagent definition can be installed and triggered.
- At least one OpenCode subagent definition can be installed and triggered.
- The triggered subagent can produce schema-valid output for a fixture module.
- The output artifact lands under the repository artifact root or the user-specified output directory.

### 23.10 Updated Non-Negotiable Acceptance Criteria

The skill is not complete until:

- Real subagent execution is supported in Claude Code.
- Real subagent execution is supported in OpenCode.
- The runtime adapter reference explains the different frontmatter and tool syntax.
- Runtime assets are packaged separately for Claude Code and OpenCode.
- A validation step catches missing `mode: subagent` in OpenCode definitions.
- A validation step catches malformed Claude Code `tools` frontmatter.
- The report workflow still writes durable artifacts to the repository by default or to the user-specified directory.
