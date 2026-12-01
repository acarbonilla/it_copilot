import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from unittest import skipUnless
from unittest.mock import patch

from django.db import DatabaseError, connection, connections
from django.db.migrations.executor import MigrationExecutor
from django.db.models.deletion import ProtectedError
from django.test import TestCase, TransactionTestCase
from rest_framework.test import APIClient

from accounts.models import User
from security_audit.models import SecurityAuditEvent

from .models import WebReference
from .validation import normalize_url


BASE = "/api/v1/web-references"
VALUES = {"title": "Runbook", "url": "HTTPS://Docs.Acme.COM:443/path?a=2&a=1#part", "notes": "Notes"}


class ReferenceTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("reference-owner@example.test", None, it_role=User.ITRole.IT_MEMBER)
        self.client.force_login(self.owner)

    def create(self):
        return self.client.post(BASE, VALUES, content_type="application/json")

    def test_anonymous_requests_return_controlled_401(self):
        item = WebReference.objects.create(owner=self.owner, title="Private", url="https://docs.acme.com/")
        detail = f"{BASE}/{item.pk}"
        client = APIClient(enforce_csrf_checks=True)
        for method, path in (("get", BASE), ("post", BASE), ("get", detail), ("patch", detail), ("delete", detail)):
            with self.subTest(method=method, path=path):
                result = getattr(client, method)(path)
                self.assertEqual(result.status_code, 401)
                self.assertEqual(result.json(), {"error": {
                    "code": "authentication_required", "message": "Authentication required",
                }})
                self.assertEqual(result["Cache-Control"], "private, no-store")
        item.refresh_from_db()
        self.assertEqual((item.title, item.revision), ("Private", 1))
        self.assertEqual(WebReference.objects.count(), 1)
        self.assertFalse(SecurityAuditEvent.objects.filter(action__startswith="web_reference.").exists())

    def test_owner_crud_and_revision(self):
        created = self.create()
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.json()["url"], "https://docs.acme.com/path?a=2&a=1")
        path = f'{BASE}/{created.json()["id"]}'
        self.assertEqual(self.client.get(BASE).json()["pagination"]["count"], 1)
        self.assertEqual(self.client.get(path)["ETag"], '"rev-1"')
        self.assertEqual(self.client.get(path)["Cache-Control"], "private, no-store")
        self.assertEqual(self.client.delete(path).status_code, 428)
        self.assertEqual(self.client.delete(path, HTTP_IF_MATCH='W/"rev-1"').status_code, 400)
        updated = self.client.patch(path, {"title": "New"}, content_type="application/json", HTTP_IF_MATCH='"rev-1"')
        self.assertEqual(updated["ETag"], '"rev-2"')
        self.assertEqual(self.client.delete(path, HTTP_IF_MATCH='"rev-1"').status_code, 412)
        self.assertEqual(self.client.delete(path, HTTP_IF_MATCH='"rev-2"').status_code, 204)
        self.assertEqual(self.client.get(path).status_code, 404)
        self.assertEqual(SecurityAuditEvent.objects.filter(action__startswith="web_reference.").count(), 3)

    def test_owner_privacy_and_lifecycle(self):
        created = self.create()
        path = f'{BASE}/{created.json()["id"]}'
        privileged = User.objects.create_user("privileged@example.test", None, it_role=User.ITRole.IT_DOC_ADMIN,
                                              is_app_admin=True, is_superuser=True)
        self.client.force_login(privileged)
        self.assertEqual(self.client.get(BASE).json()["pagination"]["count"], 0)
        self.assertEqual(self.client.get(path).status_code, 404)
        self.assertEqual(self.client.delete(path).json(), self.client.get(path).json())
        self.client.force_login(self.owner)
        User.objects.filter(pk=self.owner.pk).update(lifecycle_state=User.LifecycleState.DEACTIVATED)
        self.assertEqual(self.client.get(path).status_code, 401)
        self.assertEqual(self.create().status_code, 401)
        User.objects.filter(pk=self.owner.pk).update(lifecycle_state=User.LifecycleState.ACTIVE)
        self.assertEqual(self.client.get(path).status_code, 200)

    def test_audit_failure_rolls_back_each_mutation(self):
        with patch("web_references.views.record_critical_event", side_effect=DatabaseError):
            self.assertEqual(self.create().status_code, 503)
        self.assertFalse(WebReference.objects.exists())
        created = self.create()
        path = f'{BASE}/{created.json()["id"]}'
        with patch("web_references.views.record_critical_event", side_effect=DatabaseError):
            self.assertEqual(self.client.patch(path, {"title": "New"}, content_type="application/json",
                                              HTTP_IF_MATCH='"rev-1"').status_code, 503)
            self.assertEqual(self.client.delete(path, HTTP_IF_MATCH='"rev-1"').status_code, 503)
        item = WebReference.objects.get()
        self.assertEqual((item.title, item.revision), ("Runbook", 1))

    def test_allowlist_and_csrf(self):
        self.assertEqual(self.client.post(BASE, {**VALUES, "owner": self.owner.pk},
                                         content_type="application/json").status_code, 400)
        browser = APIClient(enforce_csrf_checks=True)
        browser.force_login(self.owner)
        self.assertEqual(browser.post(BASE, VALUES, format="json").status_code, 403)
        item = WebReference.objects.create(owner=self.owner, title="Private", url="https://docs.acme.com/")
        for method in (browser.patch, browser.delete):
            result = method(f"{BASE}/{item.pk}", HTTP_IF_MATCH='"rev-1"')
            self.assertEqual(result.status_code, 403)
            self.assertEqual(result.json()["error"]["code"], "csrf_failed")

    def test_owner_deletion_is_protected(self):
        self.assertEqual(self.create().status_code, 201)
        with self.assertRaises(ProtectedError):
            self.owner.delete()

    def test_boundaries(self):
        for invalid in ({"title": "x" * 201}, {"notes": "x" * 2001}, {"url": "https://acme.com/" + "x" * 2048}):
            self.assertEqual(self.client.post(BASE, {**VALUES, **invalid},
                                             content_type="application/json").status_code, 400)
        for page_size in (0, 101):
            self.assertEqual(self.client.get(BASE, {"page_size": page_size}).status_code, 400)
        self.assertEqual(self.client.get(BASE).json()["pagination"]["page_size"], 25)

    def test_url_policy(self):
        for url in ("http://docs.acme.com", "https://user@docs.acme.com", "https://127.0.0.1",
                    "https://[::1]", "https://0x7f.1", "https://docs.acme.com:444",
                    "https://docs.acme.com.", "https://localhost", "https://a.localhost",
                    "https://a.local", "https://a.test", "https://a.example", "https://a.invalid",
                    "https://a.onion", "https://a.internal", "https://a.home.arpa", "https://home.arpa",
                    "https://xn--caf-dma.com", "https://café.com", "https://a%2eacme.com",
                    "https://a.acme.com\\x", "https://a.acme.com/%ZZ", "https://a.acme.com/?x=%"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                normalize_url(url)

    def test_shared_browser_url_vectors_and_canonical_limit(self):
        fixtures = Path(__file__).resolve().parents[3] / "tests" / "web-reference-url-vectors.json"
        for vector in json.loads(fixtures.read_text(encoding="utf-8")):
            with self.subTest(url=vector["input"]):
                if vector["stored"] is None:
                    with self.assertRaises(ValueError):
                        normalize_url(vector["input"])
                else:
                    self.assertEqual(normalize_url(vector["input"]), vector["stored"])
                    self.assertEqual(normalize_url(vector["stored"]), vector["stored"])
        base = "https://docs.acme.com/"
        self.assertEqual(len(normalize_url(base + "x" * (2048 - len(base)))), 2048)
        with self.assertRaises(ValueError):
            normalize_url(base + "\u00e9" * 400)
        self.assertEqual(normalize_url(base + "x" * 2048 + "/../end"), base + "end")

    def test_reference_operations_do_not_resolve_remote_urls(self):
        with (
            patch("socket.getaddrinfo", side_effect=AssertionError("Unexpected DNS")) as resolve,
            patch("socket.create_connection", side_effect=AssertionError("Unexpected network")) as connect,
        ):
            created = self.create()
            self.assertEqual(created.status_code, 201)
            self.assertEqual(self.client.get(f'{BASE}/{created.json()["id"]}').status_code, 200)
        resolve.assert_not_called()
        connect.assert_not_called()


@skipUnless(connection.vendor == "mysql", "Native owner-row locking contract")
class NativeReferenceTests(TransactionTestCase):
    def setUp(self):
        self.owner = User.objects.create_user("native-reference@example.test", None, it_role=User.ITRole.IT_MEMBER)

    def race(self, *operations):
        barrier = Barrier(len(operations))

        def run(operation):
            try:
                client = APIClient()
                client.force_login(self.owner)
                barrier.wait(timeout=10)
                return operation(client).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=len(operations)) as workers:
            return sorted(workers.map(run, operations))

    def create(self, client):
        return client.post(BASE, VALUES, format="json")

    def seed(self, count):
        items = [WebReference(owner=self.owner, title="Fixture", url="https://docs.acme.com/") for _ in range(count)]
        WebReference.objects.bulk_create(items)
        return items[0]

    def test_two_creates_at_capacity(self):
        self.seed(499)
        self.assertEqual(self.race(self.create, self.create), [201, 409])
        self.assertEqual(WebReference.objects.filter(owner=self.owner).count(), 500)
        self.assertEqual(SecurityAuditEvent.objects.filter(action="web_reference.created").count(), 1)

    def test_delete_and_create_share_capacity_boundary(self):
        item = self.seed(500)
        path = f"{BASE}/{item.pk}"
        result = self.race(self.create, lambda client: client.delete(path, HTTP_IF_MATCH='"rev-1"'))
        self.assertIn(result, ([201, 204], [204, 409]))
        created = int(201 in result)
        self.assertEqual(WebReference.objects.filter(owner=self.owner).count(), 499 + created)
        self.assertEqual(SecurityAuditEvent.objects.filter(action="web_reference.created").count(), created)
        self.assertEqual(SecurityAuditEvent.objects.filter(action="web_reference.deleted").count(), 1)

    def test_concurrent_patches_and_stale_delete(self):
        item = self.seed(1)
        path = f"{BASE}/{item.pk}"

        def update(client):
            return client.patch(path, {"title": "Edited"}, format="json", HTTP_IF_MATCH='"rev-1"')

        self.assertEqual(self.race(update, update), [200, 412])
        self.assertEqual(self.race(
            lambda client: client.patch(path, {"title": "Latest"}, format="json", HTTP_IF_MATCH='"rev-2"'),
            lambda client: client.delete(path, HTTP_IF_MATCH='"rev-1"'),
        ), [200, 412])
        item.refresh_from_db()
        self.assertEqual(item.revision, 3)
        self.assertEqual(SecurityAuditEvent.objects.filter(action="web_reference.updated").count(), 2)
        self.assertFalse(SecurityAuditEvent.objects.filter(action="web_reference.deleted").exists())


class ReferenceMigrationTests(TransactionTestCase):
    model = ("web_references", "0001_initial")
    audit = ("security_audit", "0015_remove_securityauditevent_audit_action_known_and_more")
    prior_audit = ("security_audit", "0014_alter_securityauditevent_action")

    def migrate(self, target):
        MigrationExecutor(connection).migrate([target])

    def test_empty_reverse_reapply_and_retained_data_guards(self):
        self.addCleanup(self.migrate, self.audit)
        self.addCleanup(self.migrate, self.model)
        self.migrate(("web_references", None))
        self.migrate(self.prior_audit)
        self.migrate(self.audit)
        self.migrate(self.model)
        owner = User.objects.create_user("migration-reference@example.test", None, it_role=User.ITRole.IT_MEMBER)
        client = APIClient()
        client.force_login(owner)
        self.assertEqual(client.post(BASE, VALUES, format="json").status_code, 201)
        with self.assertRaisesRegex(RuntimeError, "retained rows"):
            self.migrate(("web_references", None))
        with self.assertRaisesRegex(RuntimeError, "retained web reference events"):
            self.migrate(self.prior_audit)
        self.assertEqual(WebReference.objects.count(), 1)
        self.assertEqual(SecurityAuditEvent.objects.filter(action="web_reference.created").count(), 1)
