"""Central role and access configuration."""

from __future__ import annotations

from typing import Final

ROLE_SUPER_ADMIN: Final[str] = "super_admin"
ROLE_ADMIN_A: Final[str] = "admin_a"
ROLE_ADMIN_B: Final[str] = "admin_b"
ROLE_SURVEY_SUPERVISOR: Final[str] = "survey_supervisor"
ROLE_SURVEYOR: Final[str] = "surveyor"

ROLE_ENUM_VALUES: Final[tuple[str, ...]] = (
    ROLE_SUPER_ADMIN,
    ROLE_ADMIN_A,
    ROLE_ADMIN_B,
    ROLE_SURVEY_SUPERVISOR,
    ROLE_SURVEYOR,
)

ADMIN_SIDE_ROLES: Final[set[str]] = {
    ROLE_SUPER_ADMIN,
    ROLE_ADMIN_A,
    ROLE_ADMIN_B,
    ROLE_SURVEY_SUPERVISOR,
}

REGION_SCOPED_REVIEW_ROLES: Final[set[str]] = {
    ROLE_ADMIN_B,
    ROLE_SURVEY_SUPERVISOR,
}

APP_ACCESS_ROLES: Final[set[str]] = {
    ROLE_SURVEYOR,
}

ROLE_CREATE_MATRIX: Final[dict[str, set[str]]] = {
    ROLE_SUPER_ADMIN: set(ROLE_ENUM_VALUES),
    ROLE_ADMIN_A: {
        ROLE_ADMIN_B,
        ROLE_SURVEY_SUPERVISOR,
        ROLE_SURVEYOR,
    },
}

ROLE_DEFINITIONS: Final[dict[str, dict[str, object]]] = {
    ROLE_SUPER_ADMIN: {
        "description": "System owner with full configuration and user control.",
        "permissions": {
            "users.manage_all": True,
            "roles.manage": True,
            "regions.manage": True,
            "surveys.manage": True,
            "assignments.manage": True,
            "responses.review_all": True,
            "analytics.view_all": True,
        },
        "app_access": False,
    },
    ROLE_ADMIN_A: {
        "description": "Group-wise management and creation of regional admin users.",
        "permissions": {
            "users.manage_regional_admins": True,
            "surveys.manage": True,
            "assignments.manage": True,
            "analytics.view_all": True,
        },
        "app_access": False,
    },
    ROLE_ADMIN_B: {
        "description": "Regional survey deployment, monitoring, approval, and rejection.",
        "permissions": {
            "surveys.manage_region": True,
            "assignments.manage_region": True,
            "responses.review_region": True,
            "analytics.view_region": True,
        },
        "app_access": False,
    },
    ROLE_SURVEY_SUPERVISOR: {
        "description": "Monitor surveyors and validate submissions.",
        "permissions": {
            "surveyors.monitor": True,
            "assignments.manage_region": True,
            "responses.review_region": True,
            "responses.validate": True,
        },
        "app_access": False,
    },
    ROLE_SURVEYOR: {
        "description": "Field user who fills surveys from the mobile application.",
        "permissions": {
            "mobile.login": True,
            "surveys.view_assigned": True,
            "responses.submit": True,
            "responses.sync": True,
            "media.upload": True,
        },
        "app_access": True,
    },
}


def get_role_permissions(role_name: str) -> dict[str, object]:
    definition = ROLE_DEFINITIONS.get(role_name, {})
    permissions = definition.get("permissions", {})
    return permissions if isinstance(permissions, dict) else {}


def get_role_description(role_name: str) -> str:
    definition = ROLE_DEFINITIONS.get(role_name, {})
    description = definition.get("description", "")
    return description if isinstance(description, str) else ""


def role_has_app_access(role_name: str) -> bool:
    return role_name in APP_ACCESS_ROLES
