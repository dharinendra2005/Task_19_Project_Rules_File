Completed Internship Task 19: Designing a Project Rules File (`AGENTS.md`) for AI Coding Agents!

When working with AI coding agents on real software projects, generic prompts often produce inconsistent naming, missing error handling, or subtle security flaws. For Task 19, I created a structured `AGENTS.md` rules file and built a working Python + SQLite demo application (**SecureNote CLI**) to measure how explicit project rules improve code quality.

What I built and documented:
- **`AGENTS.md` Rules Specification:** Covers technology stack boundaries, setup and execution commands, layered architecture, PEP 8 naming conventions, domain error handling, security rules, pre-modification checklists, and a clear "Things Never To Do" list.
- **Working Demo Project (`SecureNote CLI`):** Clean, modular Python CLI using `sqlite3`, `argparse`, custom domain exceptions, and 33 `pytest` unit, integration, and security tests.
- **Security & Validation Controls:** Enforced parameterized SQL queries (`?` placeholders with escaped `LIKE` wildcards) to prevent SQL injection, and `Path.resolve().is_relative_to()` validation to block directory traversal during Markdown/JSON exports.
- **Before-and-After Evidence:** Compared unconstrained code examples against rule-compliant code across coding style, error handling, and security—reducing automated `ruff` lint and security findings from 12 issues down to 0 while keeping all 33 tests passing.

Key takeaway: Treating AI coding agent instructions like production engineering documentation—specific, layered, security-first, and backed by automated tests—turns inconsistent outputs into reliable, maintainable software.

#SoftwareEngineering #AIAgents #CleanCode #CyberSecurity #Python #SecureCoding #Internship #DeveloperExperience #AGENTSmd
