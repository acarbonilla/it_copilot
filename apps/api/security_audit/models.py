from django.core.exceptions import ValidationError
from django.db import models


ACTION_VALUES = (
    "web_reference.created",
    "web_reference.updated",
    "web_reference.deleted",
    "copilot.mock_answer_generated",
    "auth.login_success",
    "auth.login_denied",
    "account.invite_created",
    "account.invite_revoked",
    "account.invite_reissued",
    "account.activation_succeeded",
    "account.activation_denied",
    "account.deactivated",
    "account.reactivated",
    "account.role_changed",
    "account.deletion_review_requested",
    "authorization.denied",
    "document.created",
    "document.metadata_updated",
    "document.archived",
    "document.restored",
    "document.deleted",
    "document.upload_created",
    "document.retry_requested",
    "document.reconciled",
    "document.processing_succeeded",
    "document.processing_failed",
    "vault.created",
    "vault.updated",
    "vault.revealed",
    "vault.deleted",
    "vault.restored",
    "vault.reauthentication_succeeded",
    "vault.reauthentication_denied",
    "vault.grant_issued",
    "vault.grant_used",
    "vault.grant_denied",
    "vault.grant_revoked",
    "vault.maintenance_denied",
    "vault.hold_created",
    "vault.hold_released",
    "vault.purge_assessed",
    "vault.purge_executed",
    "vault.rotation_checkpoint",
    "vault.backup_checkpoint",
    "vault.recovery_checked",
    "vault.key_retirement_checked",
)
TARGET_TYPE_VALUES = ("account", "account_invitation", "authentication", "it_document", "private_resource",
                      "vault_record", "vault_maintenance_operation")
OUTCOME_VALUES = ("success", "denied", "failure")


class SecurityAuditEvent(models.Model):
    class Action(models.TextChoices):
        COPILOT_MOCK_ANSWER_GENERATED = "copilot.mock_answer_generated", "Copilot mock answer generated"
        WEB_REFERENCE_CREATED = "web_reference.created", "Web reference created"
        WEB_REFERENCE_UPDATED = "web_reference.updated", "Web reference updated"
        WEB_REFERENCE_DELETED = "web_reference.deleted", "Web reference deleted"
        AUTH_LOGIN_SUCCESS = "auth.login_success", "Authentication login succeeded"
        AUTH_LOGIN_DENIED = "auth.login_denied", "Authentication login denied"
        ACCOUNT_INVITE_CREATED = "account.invite_created", "Account invitation created"
        ACCOUNT_INVITE_REVOKED = "account.invite_revoked", "Account invitation revoked"
        ACCOUNT_INVITE_REISSUED = "account.invite_reissued", "Account invitation reissued"
        ACCOUNT_ACTIVATION_SUCCEEDED = "account.activation_succeeded", "Account activation succeeded"
        ACCOUNT_ACTIVATION_DENIED = "account.activation_denied", "Account activation denied"
        ACCOUNT_DEACTIVATED = "account.deactivated", "Account deactivated"
        ACCOUNT_REACTIVATED = "account.reactivated", "Account reactivated"
        ACCOUNT_ROLE_CHANGED = "account.role_changed", "Account role changed"
        ACCOUNT_DELETION_REVIEW_REQUESTED = "account.deletion_review_requested", "Account deletion review requested"
        AUTHORIZATION_DENIED = "authorization.denied", "Authorization denied"
        DOCUMENT_CREATED = "document.created", "Document created"
        DOCUMENT_METADATA_UPDATED = "document.metadata_updated", "Document metadata updated"
        DOCUMENT_ARCHIVED = "document.archived", "Document archived"
        DOCUMENT_RESTORED = "document.restored", "Document restored"
        DOCUMENT_DELETED = "document.deleted", "Document deleted"
        DOCUMENT_UPLOAD_CREATED = "document.upload_created", "Document upload created"
        DOCUMENT_RETRY_REQUESTED = "document.retry_requested", "Document processing retry requested"
        DOCUMENT_RECONCILED = "document.reconciled", "Document recovery reconciled"
        DOCUMENT_PROCESSING_SUCCEEDED = "document.processing_succeeded", "Document processing succeeded"
        DOCUMENT_PROCESSING_FAILED = "document.processing_failed", "Document processing failed"
        VAULT_CREATED = "vault.created", "Vault credential created"
        VAULT_UPDATED = "vault.updated", "Vault credential updated"
        VAULT_REVEALED = "vault.revealed", "Vault credential revealed"
        VAULT_DELETED = "vault.deleted", "Vault credential deleted"
        VAULT_RESTORED = "vault.restored", "Vault credential restored"
        VAULT_REAUTHENTICATION_SUCCEEDED = "vault.reauthentication_succeeded", "Vault reauthentication succeeded"
        VAULT_REAUTHENTICATION_DENIED = "vault.reauthentication_denied", "Vault reauthentication denied"
        VAULT_GRANT_ISSUED = "vault.grant_issued", "Vault grant issued"
        VAULT_GRANT_USED = "vault.grant_used", "Vault grant used"
        VAULT_GRANT_DENIED = "vault.grant_denied", "Vault grant denied"
        VAULT_GRANT_REVOKED = "vault.grant_revoked", "Vault grant revoked"
        VAULT_MAINTENANCE_DENIED = "vault.maintenance_denied", "Vault maintenance authorization denied"
        VAULT_HOLD_CREATED = "vault.hold_created", "Vault maintenance hold created"
        VAULT_HOLD_RELEASED = "vault.hold_released", "Vault maintenance hold released"
        VAULT_PURGE_ASSESSED = "vault.purge_assessed", "Vault purge assessed"
        VAULT_PURGE_EXECUTED = "vault.purge_executed", "Vault purge executed"
        VAULT_ROTATION_CHECKPOINT = "vault.rotation_checkpoint", "Vault rotation checkpoint"
        VAULT_BACKUP_CHECKPOINT = "vault.backup_checkpoint", "Vault backup checkpoint"
        VAULT_RECOVERY_CHECKED = "vault.recovery_checked", "Vault recovery checked"
        VAULT_KEY_RETIREMENT_CHECKED = "vault.key_retirement_checked", "Vault key retirement checked"

    class TargetType(models.TextChoices):
        ACCOUNT = "account", "Account"
        ACCOUNT_INVITATION = "account_invitation", "Account invitation"
        AUTHENTICATION = "authentication", "Authentication"
        IT_DOCUMENT = "it_document", "IT document"
        PRIVATE_RESOURCE = "private_resource", "Private resource"
        VAULT_RECORD = "vault_record", "Vault record"
        VAULT_MAINTENANCE_OPERATION = "vault_maintenance_operation", "Vault maintenance operation"

    class Outcome(models.TextChoices):
        SUCCESS = "success", "Success"
        DENIED = "denied", "Denied"
        FAILURE = "failure", "Failure"

    action = models.CharField(max_length=40, choices=Action.choices)
    actor_user_id = models.BigIntegerField(null=True, blank=True)
    target_type = models.CharField(max_length=32, choices=TargetType.choices)
    target_id = models.CharField(max_length=128, null=True, blank=True)
    outcome = models.CharField(max_length=16, choices=Outcome.choices)
    occurred_at = models.DateTimeField(auto_now_add=True, editable=False)
    request_id = models.CharField(max_length=64, null=True, blank=True)

    class Meta:
        ordering = ("-occurred_at", "-id")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(action__in=ACTION_VALUES),
                name="audit_action_known",
            ),
            models.CheckConstraint(
                condition=models.Q(target_type__in=TARGET_TYPE_VALUES),
                name="audit_target_type_known",
            ),
            models.CheckConstraint(
                condition=models.Q(outcome__in=OUTCOME_VALUES),
                name="audit_outcome_known",
            ),
            models.CheckConstraint(
                condition=models.Q(actor_user_id__isnull=True) | models.Q(actor_user_id__gt=0),
                name="audit_actor_positive",
            ),
        ]
        indexes = [
            models.Index(fields=("action", "occurred_at"), name="audit_action_time_idx"),
            models.Index(fields=("actor_user_id", "occurred_at"), name="audit_actor_time_idx"),
        ]

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise ValidationError("Security audit events are immutable")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Security audit events cannot be deleted through the model")
