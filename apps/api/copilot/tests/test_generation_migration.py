from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase
from django.utils import timezone

from accounts.models import User


class GenerationMigrationTests(TransactionTestCase):
    before = ("copilot", "0003_copilotconversation_copilotmessage_and_more")
    after = ("copilot", "0004_copilotmessage_generation_metadata")

    def migrate(self, target):
        executor = MigrationExecutor(connection)
        executor.migrate([target])
        return executor.loader.project_state([target]).apps

    def retrieval_schema(self):
        if connection.vendor != "mysql":
            return None
        with connection.cursor() as cursor:
            cursor.execute("SHOW CREATE TABLE copilot_retrievalchunk")
            return cursor.fetchone()[1]

    def test_historical_fallback_reverse_reapply_and_success_guard(self):
        retrieval_schema = self.retrieval_schema()
        legacy = self.migrate(self.before)
        self.addCleanup(self.migrate, self.after)
        owner = User.objects.create_user("migration@example.test", None)

        now = timezone.now()
        conversation = legacy.get_model("copilot", "CopilotConversation").objects.create(
            owner_id=owner.pk, title="Legacy", last_activity_at=now, retention_expires_at=now,
        )
        original = legacy.get_model("copilot", "CopilotMessage").objects.create(
            conversation_id=conversation.pk, role="ASSISTANT",
            grounding_status="REFERENCES", provider_status="DISABLED", citations=[{"id": "legacy"}],
        )
        model = self.migrate(self.after).get_model("copilot", "CopilotMessage")
        existing = model.objects.get(pk=original.pk)
        self.assertEqual((existing.generation_mode, existing.generation_evidence), ("DISABLED", None))
        self.assertEqual(existing.citations, [{"id": "legacy"}])
        model.objects.filter(pk=existing.pk).update(generation_mode="MOCK")
        self.migrate(self.before)
        model = self.migrate(self.after).get_model("copilot", "CopilotMessage")
        self.assertEqual(model.objects.get(pk=existing.pk).generation_mode, "DISABLED")
        model.objects.filter(pk=existing.pk).update(
            generation_mode="MOCK", content="Protected excerpt", generation_evidence={"test": True},
        )
        with self.assertRaisesRegex(RuntimeError, "Rollback blocked"):
            self.migrate(self.before)
        self.assertEqual(model.objects.get(pk=existing.pk).content, "Protected excerpt")
        self.assertEqual(self.retrieval_schema(), retrieval_schema)
