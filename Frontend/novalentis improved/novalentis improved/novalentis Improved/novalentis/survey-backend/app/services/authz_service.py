"""Centralized Authorization & Access Policy Service."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from app.core.exceptions import PermissionDeniedError

logger = logging.getLogger(__name__)

class Authorizer:
    @staticmethod
    def can_manage_user(actor: Any, target_user: Any) -> bool:
        """
        Check if actor can create, update, or deactivate target_user.
        """
        # Robustly extract role name
        actor_role = actor.role.role_name if hasattr(actor, "role") and actor.role else "unknown"
        target_role = target_user.role.role_name if hasattr(target_user, "role") and target_user.role else None
        
        if actor_role == "super_admin":
            return True
        
        if actor_role == "admin_a":
            if target_role in ("super_admin", "admin_a"):
                return False
            return True
            

        if actor_role in ("admin_b", "supervisor"):
            if target_role not in ("supervisor", "surveyor", "agency"):
                print(f"DEBUG: target_role {target_role} not manageable by {actor_role}")
                return False
            if str(actor.region_id) != str(target_user.region_id):
                print(f"DEBUG: region mismatch: {actor.region_id} vs {target_user.region_id}")
                return False
            return True
            
        return False

    @staticmethod
    def assert_can_manage_user(actor: Any, target_user: Any):
        if not Authorizer.can_manage_user(actor, target_user):
            raise PermissionDeniedError("You do not have permission to manage this user")

    @staticmethod
    def can_view_response(actor: Any, response: Any) -> bool:
        """
        Check if actor can view a survey response.
        """
        actor_role = actor.role.role_name
        if actor_role in ("super_admin", "admin_a"):
            return True
            

        res_user = response.user
        if actor_role in ("admin_b", "supervisor"):
            if res_user and str(res_user.region_id) == str(actor.region_id):
                return True
            return False
            

        if actor_role == "surveyor":
            return str(response.user_id) == str(actor.id)
            
        return False

    @staticmethod
    def assert_can_view_response(actor: Any, response: Any):
        if not Authorizer.can_view_response(actor, response):
            raise PermissionDeniedError("You do not have access to this response")

    @staticmethod
    def can_review_response(actor: Any, response: Any) -> bool:
        """
        Check if actor can approve or reject a response.
        """
        actor_role = actor.role.role_name
        # Surveyors can't review anything
        if actor_role == "surveyor":
            return False
            

        return Authorizer.can_view_response(actor, response)

    @staticmethod
    def assert_can_review_response(actor: Any, response: Any):
        if not Authorizer.can_review_response(actor, response):
            raise PermissionDeniedError("You do not have permission to review this response")

    @staticmethod
    def can_assign_survey(actor: Any, target_user: Any) -> bool:
        """
        Check if actor can assign a survey to target_user.
        """
        actor_role = actor.role.role_name
        if actor_role in ("super_admin", "admin_a"):
            return True
            
        if actor_role in ("admin_b", "supervisor"):
            # Must be same region
            if str(actor.region_id) == str(target_user.region_id):
                return True
            return False
            
        return False

    @staticmethod
    def assert_can_assign_survey(actor: Any, target_user: Any):
        if not Authorizer.can_assign_survey(actor, target_user):
            raise PermissionDeniedError("You do not have permission to assign surveys to this user")

    @staticmethod
    def can_manage_survey(actor: Any, survey: Any) -> bool:
        """
        Check if actor can edit/delete a survey template.
        Only global admins usually.
        """
        return actor.role.role_name in ("super_admin", "admin_a")

    @staticmethod
    def assert_can_manage_survey(actor: Any, survey: Any):
        if not Authorizer.can_manage_survey(actor, survey):
            raise PermissionDeniedError("You do not have permission to manage this survey")
