from .models import AppConfig, ValidationIssue, ValidationReport
from .validator import validate_config


def simulate_runtime(config: AppConfig) -> ValidationReport:
    report = validate_config(config)
    if not report.valid:
        return report

    for endpoint in config.api:
        if endpoint.method not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
            report.issues.append(
                ValidationIssue(
                    path=f"api[{endpoint.path}]",
                    message=f"Unsupported HTTP method {endpoint.method}.",
                    severity="error",
                )
            )
    return ValidationReport(valid=not any(issue.severity == "error" for issue in report.issues), issues=report.issues)
