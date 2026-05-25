from __future__ import annotations
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field, root_validator

ActionType = Literal["navigate", "fetch", "submit"]
HttpMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]
Severity = Literal["error", "warning"]

class IntentModel(BaseModel):
    prompt: str
    domain: str
    features: List[str]
    pages: List[str]
    roles: List[str]
    business_rules: List[str]
    assumptions: List[str] = Field(default_factory=list)

class ComponentAction(BaseModel):
    type: ActionType
    endpoint: str
    method: HttpMethod

class ComponentConfig(BaseModel):
    id: str
    type: str
    label: str
    description: Optional[str] = None
    props: Dict[str, Any] = Field(default_factory=dict)
    action: Optional[ComponentAction] = None

class UIPage(BaseModel):
    id: str
    name: str
    path: str
    description: Optional[str] = None
    components: List[ComponentConfig]

class APIField(BaseModel):
    name: str
    type: str
    required: bool = True
    example: Optional[Any] = None

class APIEndpoint(BaseModel):
    path: str
    method: HttpMethod
    description: str
    request: Optional[List[APIField]] = None
    response: Optional[List[APIField]] = None
    auth: Optional[List[str]] = None

class TableColumn(BaseModel):
    name: str
    type: str
    primary_key: bool = False
    nullable: bool = False
    unique: bool = False

class TableRelation(BaseModel):
    field: str
    target_table: str
    target_field: str
    relation: Literal["one-to-one", "one-to-many", "many-to-many"]

class TableSchema(BaseModel):
    name: str
    description: Optional[str] = None
    columns: List[TableColumn]
    relations: List[TableRelation] = Field(default_factory=list)

class PermissionRule(BaseModel):
    role: str
    resource: str
    action: str
    effect: Literal["allow", "deny"] = "allow"

class AuthConfig(BaseModel):
    roles: List[str]
    permissions: List[PermissionRule]

class AppConfig(BaseModel):
    metadata: Dict[str, Any]
    intent: IntentModel
    ui: List[UIPage]
    api: List[APIEndpoint]
    db: List[TableSchema]
    auth: AuthConfig

class ValidationIssue(BaseModel):
    path: str
    message: str
    severity: Severity

class ValidationReport(BaseModel):
    valid: bool
    issues: List[ValidationIssue] = Field(default_factory=list)
    repairs: List[str] = Field(default_factory=list)
