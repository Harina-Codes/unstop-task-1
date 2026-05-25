import re
from typing import List
from .models import IntentModel

FEATURE_KEYWORDS = {
    "login": ["login", "signin", "sign in", "auth", "authentication"],
    "contacts": ["contact", "contacts", "crm", "customer list", "address book"],
    "dashboard": ["dashboard", "analytics", "reports", "insights"],
    "roles": ["role", "roles", "role-based", "permissions", "access control"],
    "payments": ["payment", "payments", "billing", "subscription", "plan"],
    "admin": ["admin", "administrator", "superuser"],
    "analytics": ["analytics", "metrics", "reports", "insights"],
    "premium": ["premium", "pro plan", "paid plan", "subscription"]
}

PAGE_TEMPLATES = {
    "login": "Login",
    "contacts": "Contacts",
    "dashboard": "Dashboard",
    "admin": "Admin Console",
    "billing": "Billing",
    "analytics": "Analytics",
    "subscription": "Subscription",
    "profile": "Profile"
}

ROLE_TEMPLATES = {
    "admin": "admin",
    "user": "user",
    "member": "member",
    "viewer": "viewer"
}

DEFAULT_DOMAIN = "business operations"


def _contains_keyword(prompt: str, keyword_list: List[str]) -> bool:
    prompt_lower = prompt.lower()
    return any(re.search(r"\b" + re.escape(token) + r"\b", prompt_lower) for token in keyword_list)


def _extract_features(prompt: str) -> List[str]:
    features = []
    for feature, tokens in FEATURE_KEYWORDS.items():
        if _contains_keyword(prompt, tokens):
            features.append(feature)
    return sorted(set(features))


def _suggest_pages(features: List[str], prompt: str) -> List[str]:
    pages = []
    if "login" in features or _contains_keyword(prompt, ["signin", "login"]):
        pages.append("login")
    if "contacts" in features or "crm" in prompt.lower():
        pages.append("contacts")
    if "dashboard" in features or "analytics" in features:
        pages.append("dashboard")
    if "admin" in features or "roles" in features:
        pages.append("admin")
    if "payments" in features or "premium" in features:
        pages.append("billing")
    if not pages:
        pages.append("dashboard")
    return sorted(set(pages))


def _suggest_roles(features: List[str], prompt: str) -> List[str]:
    roles = ["user"]
    if "admin" in features or "roles" in features or _contains_keyword(prompt, ["admin", "administrator"]):
        roles.append("admin")
    if "premium" in features or "payments" in features:
        roles.append("subscriber")
    return sorted(set(roles))


def _suggest_business_rules(features: List[str]) -> List[str]:
    rules = []
    if "login" in features:
        rules.append("Authentication required for protected pages")
    if "roles" in features:
        rules.append("Admin access gating for administrative resources")
    if "premium" in features or "payments" in features:
        rules.append("Premium features available only to paying subscribers")
    if "analytics" in features or "dashboard" in features:
        rules.append("Admins can view analytics dashboards")
    return rules


def extract_intent(prompt: str) -> IntentModel:
    features = _extract_features(prompt)
    pages = _suggest_pages(features, prompt)
    roles = _suggest_roles(features, prompt)
    rules = _suggest_business_rules(features)
    assumptions = []

    if not features:
        assumptions.append("No explicit features detected, defaulting to dashboard, login, and contact management")
        features = ["login", "contacts", "dashboard"]
        pages = _suggest_pages(features, prompt)
        roles = _suggest_roles(features, prompt)

    if "crm" in prompt.lower() and "contacts" not in features:
        features.append("contacts")
        pages = _suggest_pages(features, prompt)

    if "premium" in prompt.lower() and "payments" not in features:
        features.append("payments")
        pages = _suggest_pages(features, prompt)
        roles = _suggest_roles(features, prompt)
        rules = _suggest_business_rules(features)

    return IntentModel(
        prompt=prompt,
        domain=DEFAULT_DOMAIN if "app" in prompt.lower() or "product" in prompt.lower() else prompt.strip().split(" ")[0],
        features=features,
        pages=pages,
        roles=roles,
        business_rules=rules,
        assumptions=assumptions,
    )
