"""Data models for DOSS workflow entities."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class WorkflowStatus(Enum):
    """Workflow status enumeration."""

    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    DRAFT = "DRAFT"
    ARCHIVED = "ARCHIVED"


class TriggerType(Enum):
    """Types of workflow triggers."""

    MANUAL = "MANUAL"
    AUTO = "AUTO"
    API = "API"
    FREQUENCY = "FREQUENCY"
    FORM = "FORM"
    TABLE_ROW_CREATE = "TABLE_ROW_CREATE"
    TABLE_ROW_UPDATE = "TABLE_ROW_UPDATE"
    TABLE_ROW_DELETE = "TABLE_ROW_DELETE"
    WEBHOOK = "WEBHOOK"


class StepType(Enum):
    """Types of workflow action steps."""

    # Data manipulation
    CREATE_TABLE_ROW = "CREATE_TABLE_ROW"
    INSERT_TABLE_ROW = "INSERT_TABLE_ROW"  # Alias for CREATE
    UPDATE_TABLE_ROW = "UPDATE_TABLE_ROW"
    DELETE_TABLE_ROW = "DELETE_TABLE_ROW"
    TABLE_QUERY = "TABLE_QUERY"
    QUERY = "QUERY"  # Alias for TABLE_QUERY

    # Communication
    SEND_EMAIL = "SEND_EMAIL"
    SEND_SLACK = "SEND_SLACK"

    # Control flow
    CONDITIONAL = "CONDITIONAL"
    BRANCH = "BRANCH"  # Alias for CONDITIONAL
    LOOP = "LOOP"
    MAP = "MAP"
    MERGE = "MERGE"
    ARRAY_SELECT = "ARRAY_SELECT"
    GROUP_BY = "GROUP_BY"
    UNIQUE_BY = "UNIQUE_BY"

    # Computation
    FORMULA = "FORMULA"
    SCRIPT = "SCRIPT"

    # File operations
    GENERATE_FILE = "GENERATE_FILE"
    PARSE_FILE = "PARSE_FILE"

    # Integration
    HTTP_REQUEST = "HTTP_REQUEST"
    READ_INTEGRATION = "READ_INTEGRATION"
    WRITE_INTEGRATION = "WRITE_INTEGRATION"

    # Workflow control
    RUN_WORKFLOW = "RUN_WORKFLOW"
    RUN_ACTION = "RUN_ACTION"
    WAIT = "WAIT"

    # Data storage
    DATASTORE_WRITE = "DATASTORE_WRITE"

    # Other
    DEMO = "DEMO"


@dataclass
class WorkflowTrigger:
    """Represents a workflow trigger."""

    id: str
    type: TriggerType
    name: Optional[str] = None
    configuration: Dict[str, Any] = field(default_factory=dict)
    table_id: Optional[str] = None
    table_name: Optional[str] = None
    conditions: List[Dict[str, Any]] = field(default_factory=list)
    cron_expression: Optional[str] = None


@dataclass
class WorkflowStep:
    """Represents a single step in a workflow action."""

    id: str
    name: str
    type: StepType
    order: int
    configuration: Dict[str, Any] = field(default_factory=dict)
    conditions: List[Dict[str, Any]] = field(default_factory=list)
    table_id: Optional[str] = None
    table_name: Optional[str] = None
    fields_referenced: List[str] = field(default_factory=list)
    fields_modified: List[str] = field(default_factory=list)
    step_references: List[str] = field(default_factory=list)  # References to other steps


@dataclass
class DatastoreVariable:
    """Represents a datastore variable in a workflow."""

    id: str
    name: str
    type: str
    default_value: Any = None
    description: Optional[str] = None


@dataclass
class WorkflowAction:
    """Represents an action within a workflow."""

    id: str
    name: str
    slug: str
    description: Optional[str] = None
    status: WorkflowStatus = WorkflowStatus.ACTIVE
    order: int = 0
    alert_slack: bool = False
    show_notification: bool = False
    workflow_id: Optional[str] = None
    workflow_name: Optional[str] = None
    triggers: List[WorkflowTrigger] = field(default_factory=list)
    steps: List[WorkflowStep] = field(default_factory=list)
    datastore_variables: List[DatastoreVariable] = field(default_factory=list)
    validation_messages: List[str] = field(default_factory=list)
    raw_configuration: Optional[Dict[str, Any]] = None


@dataclass
class Workflow:
    """Represents a complete workflow."""

    id: str
    name: str
    description: Optional[str] = None
    status: WorkflowStatus = WorkflowStatus.ACTIVE
    is_user_visible: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    organization_id: Optional[str] = None
    organization_name: Optional[str] = None
    actions: List[WorkflowAction] = field(default_factory=list)
    tables_referenced: List[str] = field(default_factory=list)
    tables_modified: List[str] = field(default_factory=list)
    raw_configuration: Optional[Dict[str, Any]] = None


@dataclass
class WorkflowRelationship:
    """Represents a relationship between workflows or workflow elements."""

    source_id: str
    source_name: str
    source_type: str  # "workflow", "action", "step"
    target_id: str
    target_name: str
    target_type: str
    relationship_type: str  # "calls", "triggers", "depends_on", "modifies"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkflowExtraction:
    """Complete workflow extraction result."""

    organization_id: str
    organization_name: str
    extraction_timestamp: datetime
    workflows: List[Workflow] = field(default_factory=list)
    relationships: List[WorkflowRelationship] = field(default_factory=list)
    statistics: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

__all__ = ['WorkflowStatus', 'TriggerType', 'StepType', 'WorkflowTrigger', 'WorkflowStep', 'WorkflowAction', 'WorkflowRelationship', 'DatastoreVariable', 'Workflow', 'WorkflowExtraction']
