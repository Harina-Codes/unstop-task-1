from typing import List
from .models import (
    APIEndpoint,
    APIField,
    AppConfig,
    AuthConfig,
    ComponentAction,
    ComponentConfig,
    IntentModel,
    PermissionRule,
    TableColumn,
    TableRelation,
    TableSchema,
    UIPage,
)


def _build_table(name: str, columns: List[TableColumn], relations: List[TableRelation] = None) -> TableSchema:
    return TableSchema(name=name, columns=columns, relations=relations or [])


def _api_field(name: str, type_: str, required: bool = True, example=None) -> APIField:
    return APIField(name=name, type=type_, required=required, example=example)


def _page_action(page_id: str, endpoint: str, method: str, label: str) -> ComponentAction:
    return ComponentAction(type="fetch", endpoint=endpoint, method=method,)


def _component(id_: str, type_: str, label: str, description: str = None, action: ComponentAction = None) -> ComponentConfig:
    return ComponentConfig(id=id_, type=type_, label=label, description=description, action=action)


def generate_app_config(intent: IntentModel, architecture: dict) -> AppConfig:
    ui_pages = []
    api_endpoints: List[APIEndpoint] = []
    db_tables: List[TableSchema] = []
    auth_roles = intent.roles or ["user"]

    page_to_endpoint = {
        "login": "/api/auth/login",
        "contacts": "/api/contacts",
        "dashboard": "/api/dashboard",
        "admin": "/api/admin/users",
        "billing": "/api/billing/subscription",
        "analytics": "/api/analytics",
    }

    if "login" in intent.pages:
        ui_pages.append(
            UIPage(
                id="login",
                name="Login",
                path="/login",
                description="Authentication entry point.",
                components=[
                    _component(
                        "login-form",
                        "form",
                        "Login form",
                        "Collect credentials and submit authentication request.",
                        _page_action("login", page_to_endpoint["login"], "POST", "Authenticate"),
                    )
                ],
            )
        )
        api_endpoints.append(
            APIEndpoint(
                path=page_to_endpoint["login"],
                method="POST",
                description="Authenticate user credentials and return a session token.",
                request=[_api_field("email", "string", True, "user@example.com"), _api_field("password", "string", True, "Password123")],
                response=[_api_field("token", "string", True, "jwt-token")],
                auth=[],
            )
        )

    if "contacts" in intent.pages:
        ui_pages.append(
            UIPage(
                id="contacts",
                name="Contacts",
                path="/contacts",
                description="Contact management screen.",
                components=[
                    _component(
                        "contact-list",
                        "table",
                        "Contacts list",
                        "Displays contacts and allows creation or editing.",
                        _page_action("contacts", page_to_endpoint["contacts"], "GET", "List contacts"),
                    ),
                    _component(
                        "create-contact",
                        "button",
                        "Add contact",
                        action=_page_action("contacts", page_to_endpoint["contacts"], "POST", "Create contact"),
                    ),
                ],
            )
        )
        api_endpoints.extend(
            [
                APIEndpoint(
                    path=page_to_endpoint["contacts"],
                    method="GET",
                    description="List contacts for the current user.",
                    response=[_api_field("contacts", "Contact[]", True)],
                    auth=auth_roles,
                ),
                APIEndpoint(
                    path=page_to_endpoint["contacts"],
                    method="POST",
                    description="Create a new contact record.",
                    request=[_api_field("name", "string"), _api_field("email", "string"), _api_field("phone", "string", False)],
                    response=[_api_field("id", "string", True)],
                    auth=auth_roles,
                ),
            ]
        )
        db_tables.append(
            _build_table(
                "contacts",
                [
                    TableColumn(name="id", type="uuid", primary_key=True),
                    TableColumn(name="owner_id", type="uuid", nullable=False),
                    TableColumn(name="name", type="string", nullable=False),
                    TableColumn(name="email", type="string", nullable=False, unique=True),
                    TableColumn(name="phone", type="string", nullable=True),
                ],
                [
                    TableRelation(field="owner_id", target_table="users", target_field="id", relation="one-to-many")
                ],
            )
        )

    if "dashboard" in intent.pages or "analytics" in intent.features:
        ui_pages.append(
            UIPage(
                id="dashboard",
                name="Dashboard",
                path="/dashboard",
                description="Key metrics and summary view.",
                components=[
                    _component(
                        "summary-cards",
                        "cards",
                        "Metrics summary",
                        "Shows active users, revenue, and contact trends.",
                        _page_action("dashboard", page_to_endpoint["dashboard"], "GET", "Fetch dashboard metrics"),
                    )
                ],
            )
        )
        api_endpoints.append(
            APIEndpoint(
                path=page_to_endpoint["dashboard"],
                method="GET",
                description="Return dashboard metrics and analytics summaries.",
                response=[
                    _api_field("userCount", "integer", True, 120),
                    _api_field("contactCount", "integer", True, 350),
                    _api_field("revenue", "number", True, 1499.99),
                ],
                auth=auth_roles,
            )
        )
        db_tables.append(
            _build_table(
                "metrics",
                [
                    TableColumn(name="id", type="uuid", primary_key=True),
                    TableColumn(name="name", type="string", nullable=False),
                    TableColumn(name="value", type="string", nullable=False),
                    TableColumn(name="captured_at", type="datetime", nullable=False),
                ],
            )
        )

    if "billing" in intent.pages or "payments" in intent.features or "premium" in intent.features:
        ui_pages.append(
            UIPage(
                id="billing",
                name="Billing",
                path="/billing",
                description="Subscription and payment management.",
                components=[
                    _component(
                        "subscription-summary",
                        "panel",
                        "Subscription status",
                        "Show current plan and payment details.",
                        _page_action("billing", page_to_endpoint["billing"], "GET", "Fetch subscription"),
                    ),
                    _component(
                        "upgrade-button",
                        "button",
                        "Upgrade plan",
                        action=_page_action("billing", page_to_endpoint["billing"], "POST", "Upgrade subscription"),
                    ),
                ],
            )
        )
        api_endpoints.extend(
            [
                APIEndpoint(
                    path=page_to_endpoint["billing"],
                    method="GET",
                    description="Return subscription status and billing details.",
                    response=[
                        _api_field("plan", "string", True, "premium"),
                        _api_field("status", "string", True, "active"),
                    ],
                    auth=auth_roles,
                ),
                APIEndpoint(
                    path=page_to_endpoint["billing"],
                    method="POST",
                    description="Upgrade or activate a premium subscription.",
                    request=[_api_field("plan", "string", True, "premium")],
                    response=[_api_field("success", "boolean", True, True)],
                    auth=auth_roles,
                ),
            ]
        )
        db_tables.append(
            _build_table(
                "subscriptions",
                [
                    TableColumn(name="id", type="uuid", primary_key=True),
                    TableColumn(name="user_id", type="uuid", nullable=False),
                    TableColumn(name="plan", type="string", nullable=False),
                    TableColumn(name="status", type="string", nullable=False),
                ],
                [
                    TableRelation(field="user_id", target_table="users", target_field="id", relation="one-to-many")
                ],
            )
        )

    if "admin" in intent.pages or "roles" in intent.features:
        ui_pages.append(
            UIPage(
                id="admin",
                name="Admin Console",
                path="/admin",
                description="Administration panel for user and role management.",
                components=[
                    _component(
                        "user-management",
                        "table",
                        "Manage users",
                        "List and update user roles.",
                        _page_action("admin", page_to_endpoint["admin"], "GET", "List users"),
                    )
                ],
            )
        )
        api_endpoints.append(
            APIEndpoint(
                path=page_to_endpoint["admin"],
                method="GET",
                description="List users and roles for administrative review.",
                response=[_api_field("users", "User[]", True)],
                auth=["admin"],
            )
        )
        db_tables.append(
            _build_table(
                "users",
                [
                    TableColumn(name="id", type="uuid", primary_key=True),
                    TableColumn(name="email", type="string", nullable=False, unique=True),
                    TableColumn(name="name", type="string", nullable=True),
                    TableColumn(name="role", type="string", nullable=False),
                    TableColumn(name="password_hash", type="string", nullable=False),
                ],
            )
        )

    permissions = []
    for role in auth_roles:
        if role == "admin":
            permissions.extend(
                [
                    PermissionRule(role=role, resource="/api/admin/*", action="read", effect="allow"),
                    PermissionRule(role=role, resource="/api/*", action="write", effect="allow"),
                ]
            )
        elif role == "subscriber":
            permissions.extend(
                [
                    PermissionRule(role=role, resource="/api/billing/*", action="read", effect="allow"),
                    PermissionRule(role=role, resource="/api/billing/*", action="write", effect="allow"),
                ]
            )
        else:
            permissions.append(PermissionRule(role=role, resource="/api/*", action="read", effect="allow"))

    if not any(table.name == "users" for table in db_tables):
        db_tables.append(
            _build_table(
                "users",
                [
                    TableColumn(name="id", type="uuid", primary_key=True),
                    TableColumn(name="email", type="string", nullable=False, unique=True),
                    TableColumn(name="name", type="string", nullable=True),
                    TableColumn(name="role", type="string", nullable=False),
                    TableColumn(name="password_hash", type="string", nullable=False),
                ],
            )
        )

    metadata = {
        "generated_by": "app-generation-pipeline",
        "version": "1.0",
        "domain": intent.domain,
        "features": intent.features,
    }

    return AppConfig(metadata=metadata, intent=intent, ui=ui_pages, api=api_endpoints, db=db_tables, auth=AuthConfig(roles=auth_roles, permissions=permissions))
