from django.db import migrations, models


def guard_reverse(apps, schema_editor):
    message = apps.get_model("copilot", "CopilotMessage")
    if message.objects.using(schema_editor.connection.alias).filter(
        models.Q(generation_evidence__isnull=False) | ~models.Q(content=""),
        generation_mode="MOCK",
    ).exists():
        raise RuntimeError("Rollback blocked by persisted mock generation metadata")


class Migration(migrations.Migration):
    atomic = False
    dependencies = [("copilot", "0003_copilotconversation_copilotmessage_and_more")]
    operations = [
        migrations.AddField(
            model_name="copilotmessage", name="generation_mode",
            field=models.CharField(max_length=16, default="DISABLED",
                                   choices=[("DISABLED", "Disabled"), ("MOCK", "Local mock")]),
        ),
        migrations.AddField(
            model_name="copilotmessage", name="generation_evidence",
            field=models.JSONField(null=True, blank=True, editable=False),
        ),
        migrations.AddConstraint(
            model_name="copilotmessage",
            constraint=models.CheckConstraint(
                name="copilot_message_generation_state",
                condition=(
                    models.Q(generation_mode="DISABLED", generation_evidence__isnull=True)
                    | (models.Q(generation_mode="MOCK", role="ASSISTANT",
                                grounding_status="REFERENCES", provider_status="DISABLED")
                       & (models.Q(content="", generation_evidence__isnull=True)
                          | (~models.Q(content="") & models.Q(generation_evidence__isnull=False))))
                ),
            ),
        ),
        migrations.RunPython(migrations.RunPython.noop, guard_reverse),
    ]
