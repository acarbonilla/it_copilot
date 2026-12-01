from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('security_audit', '0012_remove_securityauditevent_audit_target_type_known_and_more'),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='securityauditevent',
            name='audit_action_known',
        ),
        migrations.AlterField(
            model_name='securityauditevent',
            name='action',
            field=models.CharField(choices=[('copilot.mock_answer_generated', 'Copilot mock answer generated'), ('auth.login_success', 'Authentication login succeeded'), ('auth.login_denied', 'Authentication login denied'), ('account.invite_created', 'Account invitation created'), ('account.invite_revoked', 'Account invitation revoked'), ('account.invite_reissued', 'Account invitation reissued'), ('account.activation_succeeded', 'Account activation succeeded'), ('account.activation_denied', 'Account activation denied'), ('account.deactivated', 'Account deactivated'), ('account.reactivated', 'Account reactivated'), ('account.role_changed', 'Account role changed'), ('account.deletion_review_requested', 'Account deletion review requested'), ('authorization.denied', 'Authorization denied'), ('document.created', 'Document created'), ('document.metadata_updated', 'Document metadata updated'), ('document.archived', 'Document archived'), ('document.restored', 'Document restored'), ('document.deleted', 'Document deleted'), ('document.upload_created', 'Document upload created'), ('document.retry_requested', 'Document processing retry requested'), ('document.reconciled', 'Document recovery reconciled'), ('document.processing_succeeded', 'Document processing succeeded'), ('document.processing_failed', 'Document processing failed'), ('vault.created', 'Vault credential created'), ('vault.updated', 'Vault credential updated'), ('vault.revealed', 'Vault credential revealed'), ('vault.deleted', 'Vault credential deleted'), ('vault.restored', 'Vault credential restored'), ('vault.reauthentication_succeeded', 'Vault reauthentication succeeded'), ('vault.reauthentication_denied', 'Vault reauthentication denied'), ('vault.grant_issued', 'Vault grant issued'), ('vault.grant_used', 'Vault grant used'), ('vault.grant_denied', 'Vault grant denied'), ('vault.grant_revoked', 'Vault grant revoked'), ('vault.maintenance_denied', 'Vault maintenance authorization denied'), ('vault.hold_created', 'Vault maintenance hold created'), ('vault.hold_released', 'Vault maintenance hold released'), ('vault.purge_assessed', 'Vault purge assessed'), ('vault.purge_executed', 'Vault purge executed'), ('vault.rotation_checkpoint', 'Vault rotation checkpoint'), ('vault.backup_checkpoint', 'Vault backup checkpoint'), ('vault.recovery_checked', 'Vault recovery checked'), ('vault.key_retirement_checked', 'Vault key retirement checked')], max_length=40),
        ),
        migrations.AddConstraint(
            model_name='securityauditevent',
            constraint=models.CheckConstraint(condition=models.Q(('action__in', ('copilot.mock_answer_generated', 'auth.login_success', 'auth.login_denied', 'account.invite_created', 'account.invite_revoked', 'account.invite_reissued', 'account.activation_succeeded', 'account.activation_denied', 'account.deactivated', 'account.reactivated', 'account.role_changed', 'account.deletion_review_requested', 'authorization.denied', 'document.created', 'document.metadata_updated', 'document.archived', 'document.restored', 'document.deleted', 'document.upload_created', 'document.retry_requested', 'document.reconciled', 'document.processing_succeeded', 'document.processing_failed', 'vault.created', 'vault.updated', 'vault.revealed', 'vault.deleted', 'vault.restored', 'vault.reauthentication_succeeded', 'vault.reauthentication_denied', 'vault.grant_issued', 'vault.grant_used', 'vault.grant_denied', 'vault.grant_revoked', 'vault.maintenance_denied', 'vault.hold_created', 'vault.hold_released', 'vault.purge_assessed', 'vault.purge_executed', 'vault.rotation_checkpoint', 'vault.backup_checkpoint', 'vault.recovery_checked', 'vault.key_retirement_checked'))), name='audit_action_known'),
        ),
    ]
