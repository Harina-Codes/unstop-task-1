import json
from typing import Dict, List, Set
from .models import APIEndpoint, AppConfig, TableSchema, ValidationIssue, ValidationReport


def _json_safe(data) -> bool:
    try:
        json.dumps(data)
        return True
    except (TypeError, ValueError):
        return False


def validate_config(config: AppConfig) -> ValidationReport:
    issues: List[ValidationIssue] = []

    if not _json_safe(config.model_dump()):
        issues.append(ValidationIssue(path="config", message="Generated config is not valid JSON.", severity="error"))

    if not config.ui:
        issues.append(ValidationIssue(path="ui", message="No UI definitions generated.", severity="error"))
    if not config.api:
        issues.append(ValidationIssue(path="api", message="No API endpoints generated.", severity="error"))
    if not config.db:
        issues.append(ValidationIssue(path="db", message="No database tables generated.", severity="error"))
    if not config.auth.roles:
        issues.append(ValidationIssue(path="auth.roles", message="No auth roles defined.", severity="error"))

    db_table_names: Set[str] = {table.name for table in config.db}
    api_paths = {endpoint.path for endpoint in config.api}
    ui_endpoints = set()
    for page in config.ui:
        for component in page.components:
            if component.action and component.action.endpoint:
                ui_endpoints.add(component.action.endpoint)
    missing_endpoints = ui_endpoints - api_paths
    for endpoint in missing_endpoints:
        issues.append(ValidationIssue(path="ui.components.action", message=f"UI action references missing API endpoint {endpoint}.", severity="error"))
    if not config.auth.permissions:
        issues.append(ValidationIssue(path="auth.permissions", message="No auth permission rules generated.", severity="warning"))

    roles_set = set(config.auth.roles)
    for endpoint in config.api:
        if endpoint.auth:
            missing_roles = set(endpoint.auth) - roles_set
            for missing in missing_roles:
                issues.append(ValidationIssue(path=f"api[{endpoint.path}].auth", message=f"Auth role '{missing}' is not defined.", severity="error"))

    required_tables = set()
    for endpoint in config.api:
        if "/contacts" in endpoint.path:
            required_tables.add("contacts")
        if "/billing" in endpoint.path or "/subscription" in endpoint.path:
            required_tables.add("subscriptions")
        if "/admin" in endpoint.path:
            required_tables.add("users")
        if "/dashboard" in endpoint.path or "/analytics" in endpoint.path:
            required_tables.add("metrics")
        if "/auth" in endpoint.path:
            required_tables.add("users")
    missing_tables = required_tables - db_table_names
    for name in missing_tables:
        issues.append(ValidationIssue(path="db", message=f"Missing required DB table '{name}' for API endpoints.", severity="error"))

    return ValidationReport(valid=not any(issue.severity == "error" for issue in issues), issues=issues)


def repair_config(config: AppConfig) -> AppConfig:
    report = validate_config(config)
    if report.valid:
        return config

    changed = False
    existing_path_map = {endpoint.path: endpoint for endpoint in config.api}
    for page in config.ui:
        for component in page.components:
            action = component.action
            if action and action.endpoint not in existing_path_map:
                config.api.append(
                    APIEndpoint(
                        path=action.endpoint,
                        method=action.method,
                        description=f"Auto-generated endpoint for UI action on {page.id}.",
                        response=[],
                        auth=config.auth.roles,
                    )
                )
                changed = True
    db_names = {table.name for table in config.db}
    for endpoint in config.api:
        if "/contacts" in endpoint.path and "contacts" not in db_names:
            config.db.append(
                TableSchema(name="contacts", columns=[], relations=[])
            )
            db_names.add("contacts")
            changed = True
        if "/billing" in endpoint.path and "subscriptions" not in db_names:
            config.db.append(
                TableSchema(name="subscriptions", columns=[], relations=[])
            )
            db_names.add("subscriptions")
            changed = True
        if "/admin" in endpoint.path and "users" not in db_names:
            config.db.append(
                TableSchema(name="users", columns=[], relations=[])
            )
            db_names.add("users")
            changed = True
    if changed:
        return repair_config(config)
    return config
