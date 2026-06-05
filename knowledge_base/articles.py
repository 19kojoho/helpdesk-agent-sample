"""Mock knowledge base. Twenty articles across three business units.

Generic enterprise IT scenarios. Domain names use `acme.corp` as a
placeholder. Replace the content with your own KB to make the agent
useful for your environment; the agent code does not depend on any
specific article content.
"""
from __future__ import annotations

from typing import TypedDict


class KBArticle(TypedDict):
    id: str
    title: str
    content: str
    tags: list[str]


ARTICLES: list[KBArticle] = [
    # Authentication and SSO (cross-cutting)
    {
        "id": "KB-001", "tags": ["vpn", "network", "access"],
        "title": "Connecting to the corporate VPN",
        "content": (
            "Install the approved VPN client from the Software Catalog. "
            "Connect to vpn.acme.corp using your SSO credentials. MFA is "
            "enforced; if you see 'authentication failed' but your password "
            "works elsewhere, your MFA token has likely expired. Re-enroll "
            "a new factor in your SSO portal."
        ),
    },
    {
        "id": "KB-002", "tags": ["sso", "password", "access"],
        "title": "SSO password reset and account lockout",
        "content": (
            "Self-serve reset at sso.acme.corp/reset. Requires a backup "
            "phone, a registered authenticator app, or a hardware security "
            "key. After 5 failed login attempts the account is locked for "
            "30 minutes. To unlock immediately, call the IT support desk "
            "with your employee ID."
        ),
    },
    {
        "id": "KB-003", "tags": ["mfa", "yubikey", "auth", "security"],
        "title": "Setting up hardware MFA (security keys)",
        "content": (
            "Hardware keys are recommended for any role with privileged "
            "access. Pick up a YubiKey 5 from the IT support desk; no "
            "manager approval required. Register at sso.acme.corp/mfa "
            "under Security Keys, then Add. Test on a non-critical SaaS "
            "app before relying on it for production access."
        ),
    },
    {
        "id": "KB-004", "tags": ["403", "permissions", "access", "entitlement"],
        "title": "Why do I get a 403 Forbidden after SSO login?",
        "content": (
            "A 403 after a successful SSO authentication almost always "
            "means you are missing an app-specific role in the identity "
            "provider. Check your assigned roles at sso.acme.corp/myapps. "
            "If the role you need is missing, request it through your "
            "manager. Role propagation can take up to 15 minutes after "
            "approval."
        ),
    },

    # Finance AI Platform
    {
        "id": "KB-005", "tags": ["finance", "dashboard", "tableau", "bi"],
        "title": "Accessing the finance reporting dashboard",
        "content": (
            "The finance reporting dashboard is published at "
            "reports.acme.corp/finance and renders via Tableau Server. "
            "Access requires two entitlements: the 'Finance Reader' role "
            "in the identity provider, and a Tableau Server license. "
            "Request both through the Finance IT Operations queue. "
            "Dashboard refresh runs nightly at 02:00 UTC."
        ),
    },
    {
        "id": "KB-006", "tags": ["finance", "warehouse", "snowflake", "bi"],
        "title": "Connecting to the finance data warehouse from BI tools",
        "content": (
            "The finance warehouse is hosted on Snowflake. Approved client "
            "tools: Tableau Desktop, Power BI, dbt Cloud, and JetBrains "
            "DataGrip. Connection details and a service account request "
            "form are in the Data Platform portal at data.acme.corp. "
            "Direct connections from custom Python scripts require a "
            "separate service account and are subject to a 10K row export "
            "cap unless promoted."
        ),
    },
    {
        "id": "KB-007", "tags": ["finance", "python", "packages", "compliance"],
        "title": "Approved Python packages for financial-data work",
        "content": (
            "Public PyPI is blocked from the corporate network. Use the "
            "internal Artifactory proxy at pypi.acme.corp as your index. "
            "The Data Risk team maintains an allow-list of packages cleared "
            "for financial-data work; additions require a 5-business-day "
            "review. Pandas, NumPy, Polars, DuckDB, scikit-learn, and "
            "PyTorch are pre-approved."
        ),
    },
    {
        "id": "KB-008", "tags": ["finance", "dashboard", "refresh", "incident"],
        "title": "Finance dashboards showing stale data",
        "content": (
            "Dashboards refresh nightly from the warehouse. If the 'as of' "
            "timestamp is more than 24 hours old, the upstream pipeline "
            "has likely failed. Check the Data Operations status page at "
            "status.acme.corp/data before filing a ticket; most pipeline "
            "failures are auto-recovered within 4 hours. For "
            "business-critical month-end reports, escalate to Finance IT "
            "Operations directly."
        ),
    },

    # HR AI Platform
    {
        "id": "KB-009", "tags": ["hr", "workspace", "analytics", "access"],
        "title": "Requesting access to the HR analytics workspace",
        "content": (
            "The HR analytics workspace lives in the Looker instance at "
            "hr.acme.corp/looker. Access is restricted to HR Business "
            "Partners, People Analytics, and approved Finance partners. "
            "Request via the HR Operations queue with manager approval and "
            "a documented business need. Provisioning SLA is 3 business "
            "days."
        ),
    },
    {
        "id": "KB-010", "tags": ["hr", "pii", "compliance", "policy"],
        "title": "Handling personally identifiable information in HR queries",
        "content": (
            "HR queries that touch employee names, employee IDs, "
            "compensation, or termination data must be run inside the "
            "approved HR workspace. Exporting raw PII to laptops, personal "
            "storage, or unmanaged SaaS tools is a policy violation. "
            "Aggregated reports (counts and percentages with no fewer than "
            "10 individuals per bucket) may be shared more broadly."
        ),
    },
    {
        "id": "KB-011", "tags": ["hr", "workday", "integration", "api"],
        "title": "Requesting a Workday integration token",
        "content": (
            "Workday API tokens are issued by the HRIS team. To request: "
            "file a ticket in the HR Operations queue with the integration "
            "name, the read/write scope you need, and your manager's "
            "approval. Tokens are tied to a named service account, not a "
            "human user. Rotation policy is every 90 days with a 14-day "
            "grace period."
        ),
    },

    # Platform Engineering
    {
        "id": "KB-012", "tags": ["gpu", "cluster", "compute", "ml"],
        "title": "Requesting GPU cluster access for ML workloads",
        "content": (
            "The internal GPU cluster supports A100, H100, and L40S "
            "partitions. Submit a request via the Platform Engineering "
            "portal with: expected job duration, GPU type and count, "
            "dataset size, and business justification. Manager approval "
            "required. Standard SLA is 3 business days; expedited "
            "turnaround for time-bound experiments needs a director-level "
            "override."
        ),
    },
    {
        "id": "KB-013", "tags": ["devtools", "cli", "kubectl", "approved"],
        "title": "Installing approved engineering CLI tools",
        "content": (
            "The approved CLI bundle ships through the Software Catalog "
            "and includes kubectl, helm, terraform, the AWS CLI v2, "
            "gcloud, and the corporate kubeconfig manager. Unapproved "
            "versions of these tools may fail certificate validation "
            "against the internal control plane. If you need a version "
            "not in the catalog, file a ticket with the Platform "
            "Engineering Tooling team."
        ),
    },
    {
        "id": "KB-014", "tags": ["registry", "artifactory", "npm", "pypi"],
        "title": "Connecting to the internal package registry",
        "content": (
            "The internal Artifactory instance at packages.acme.corp "
            "serves as the canonical proxy for npm, PyPI, Maven, and "
            "Docker. Configure your clients to point at the per-language "
            "endpoints listed at packages.acme.corp/docs. Connections from "
            "outside the corporate network require either VPN or the Zero "
            "Trust client; package fetches fail silently on a public "
            "Wi-Fi network."
        ),
    },
    {
        "id": "KB-015", "tags": ["service-account", "ci-cd", "cd"],
        "title": "Requesting a service account for CI/CD",
        "content": (
            "Service accounts for CI/CD pipelines are issued by the "
            "Platform Engineering Identity team. Request via the "
            "Engineering Operations queue with the repository, the target "
            "environment (dev, staging, prod), and the minimum set of "
            "permissions you need. Production-scope service accounts "
            "require a security review and a documented rotation plan."
        ),
    },

    # Cross-cutting ops
    {
        "id": "KB-016", "tags": ["jira", "tickets", "workflow"],
        "title": "Filing an IT support ticket: categories and SLAs",
        "content": (
            "All IT tickets are filed in the IT Support project (ITSUP) "
            "in Jira. Required fields: category (Access, Hardware, "
            "Software, Network, Data), urgency (P1-P4), and affected "
            "service. P1 = production outage with broad impact, response "
            "SLA 30 minutes. P2 = significant degradation, 4 hours. P3 = "
            "single-user issue, 1 business day. P4 = informational, no "
            "SLA. P1 tickets must include the manager and on-call lead on "
            "the watcher list."
        ),
    },
    {
        "id": "KB-017", "tags": ["confluence", "wiki", "search"],
        "title": "Wiki search returning incomplete results",
        "content": (
            "The internal wiki reindexes nightly at 03:00 UTC. "
            "Newly-published pages may not appear in search for up to 24 "
            "hours. Workarounds: use the exact page title in the global "
            "search, or use the URL filter syntax "
            "wiki.acme.corp/search?query=X&types=page&dateRange=30d. "
            "Spaces with restricted permissions are filtered out of your "
            "results entirely if you do not have read access."
        ),
    },
    {
        "id": "KB-018", "tags": ["email", "outlook", "exchange"],
        "title": "Outlook cannot connect to Exchange",
        "content": (
            "The most common cause is a stale Modern Authentication token "
            "after a password reset. Fix: remove the account in Outlook "
            "under File, then Account Settings; then re-add it. If the "
            "re-add fails with 'autodiscover error', clear the Outlook "
            "profile via Control Panel, then Mail, then Show Profiles, "
            "then Remove; restart Outlook and follow the setup wizard. "
            "Persistent failures are an identity provider issue; escalate "
            "to IT Identity Operations."
        ),
    },
    {
        "id": "KB-019", "tags": ["bitlocker", "encryption", "laptop"],
        "title": "Finding your BitLocker recovery key",
        "content": (
            "Recovery keys are escrowed in the IT identity provider and "
            "visible at sso.acme.corp/devices. Filter by your asset tag "
            "to find the right entry. Your manager has parallel visibility "
            "to your keys for emergency cases. If neither portal shows a "
            "key, your device was likely provisioned outside the standard "
            "image; call the IT support desk with your asset tag."
        ),
    },
    {
        "id": "KB-020", "tags": ["onboarding", "contractor", "checklist"],
        "title": "IT checklist for onboarding a new contractor",
        "content": (
            "Hiring manager files an Onboarding ticket with the "
            "contractor's legal name, start date, manager of record, "
            "project, and required access systems. IT provisions the SSO "
            "account within 1 business day of start, then email and chat, "
            "VPN, baseline laptop image, MFA enrollment. System-specific "
            "access (warehouses, repos, GPU cluster) is requested "
            "separately by the project lead after the contractor's first "
            "day. Contracts run on a 90-day renewal cycle; access reviews "
            "trigger at day 60."
        ),
    },
]


def all_articles() -> list[KBArticle]:
    return ARTICLES
