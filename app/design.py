from typing import Dict, List
from .models import IntentModel

ENTITY_MAP = {
    "contacts": ["Contact", "User", "Subscription"],
    "dashboard": ["Activity", "Metrics", "Report"],
    "admin": ["AdminEvent", "Permission"],
    "payments": ["Subscription", "Invoice", "Payment"],
    "analytics": ["AnalyticsEvent", "Report"],
    "login": ["User", "Session"],
}

FLOW_TEMPLATES = {
    "login": "Users authenticate before accessing protected pages.",
    "contacts": "Users manage contacts, import/export, and search customer records.",
    "dashboard": "Users see summary metrics, charts, and recent activity.",
    "admin": "Admins manage users, roles, and system configuration.",
    "billing": "Subscribers manage their plan, payments, and invoices.",
    "analytics": "Authorized users review analytics reports and trends.",
}

ROLE_TEMPLATES = {
    "admin": "full access to administrative and analytics endpoints.",
    "user": "access to core CRM pages and personal data.",
    "subscriber": "access to premium features and billing pages.",
}


def design_architecture(intent: IntentModel) -> Dict[str, List[str]]:
    entities = []
    flows = []
    for feature in intent.features:
        entities.extend(ENTITY_MAP.get(feature, []))
        description = FLOW_TEMPLATES.get(feature)
        if description:
            flows.append(description)
    entities = sorted(set(entities))
    roles = intent.roles
    pages = intent.pages
    if "admin" in intent.features and "admin" not in pages:
        pages.append("admin")
    return {
        "entities": entities,
        "flows": flows or ["Core app lifecycle with authentication, CRUD, and reporting."],
        "roles": roles,
        "pages": pages,
    }
