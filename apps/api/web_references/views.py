from django.db import DatabaseError, transaction
from django.views.decorators.csrf import csrf_protect
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from security_audit.models import SecurityAuditEvent
from security_audit.services import record_critical_event

from .models import WebReference
from .validation import REVISION, fields


def resource(item):
    return {"id": str(item.pk), "title": item.title, "url": item.url, "notes": item.notes,
            "revision": item.revision, "created_at": item.created_at, "updated_at": item.updated_at}


def response(data=None, status=200, item=None):
    headers = {"ETag": f'"rev-{item.revision}"'} if item else {}
    return Response(data, status=status, headers=headers)


def error(code, message, status):
    return response({"error": {"code": code, "message": message}}, status)


def audit(action, actor, reference_id):
    record_critical_event(action=action, actor_user_id=actor.pk,
                          target_type=SecurityAuditEvent.TargetType.PRIVATE_RESOURCE,
                          target_id=str(reference_id), outcome=SecurityAuditEvent.Outcome.SUCCESS)


class ReferencesView(APIView):
    permission_classes = []

    def dispatch(self, request, *args, **kwargs):
        # A session needs CSRF protection. Anonymous requests reach the 401 handler.
        dispatch = super().dispatch
        if getattr(getattr(request, "user", None), "is_authenticated", False):
            dispatch = csrf_protect(dispatch)
        return dispatch(request, *args, **kwargs)

    def finalize_response(self, request, result, *args, **kwargs):
        result = super().finalize_response(request, result, *args, **kwargs)
        result["Cache-Control"] = "private, no-store"
        return result

    def actor(self, request, *, lock=False):
        user = request.user
        if not getattr(user, "is_authenticated", False):
            return None
        users = User.objects.select_for_update() if lock else User.objects
        return users.filter(pk=user.pk, is_active=True, lifecycle_state=User.LifecycleState.ACTIVE,
                            it_role__in=(User.ITRole.IT_MEMBER, User.ITRole.IT_EDITOR,
                                         User.ITRole.IT_DOC_ADMIN)).first()

    def unavailable(self):
        return error("not_found", "Reference not found", 404)

    def denied(self):
        return error("authentication_required", "Authentication required", 401)

    def invalid(self):
        return error("invalid_request", "Request is invalid", 400)

    def failed(self):
        return error("request_failed", "Request could not be completed", 503)

    def get(self, request, reference_id=None):
        actor = self.actor(request)
        if actor is None:
            return self.denied()
        owned = WebReference.objects.filter(owner=actor)
        if reference_id is not None:
            item = owned.filter(pk=reference_id).first()
            return response(resource(item), item=item) if item else self.unavailable()
        try:
            page = int(request.query_params.get("page", "1"))
            size = int(request.query_params.get("page_size", "25"))
            if page < 1 or not 1 <= size <= 100:
                return self.invalid()
        except ValueError:
            return self.invalid()
        count = owned.count()
        start = (page - 1) * size
        items = [] if start >= count else [resource(item) for item in owned[start:start + size]]
        return response({"references": items, "pagination": {"page": page, "page_size": size,
                         "count": count, "total_pages": (count + size - 1) // size}})

    def post(self, request):
        try:
            with transaction.atomic():
                actor = self.actor(request, lock=True)
                if actor is None:
                    return self.denied()
                values = fields(request.data, create=True)
                if WebReference.objects.filter(owner=actor).count() >= 500:
                    return error("reference_capacity", "Reference capacity reached", 409)
                item = WebReference.objects.create(owner=actor, **values)
                audit(SecurityAuditEvent.Action.WEB_REFERENCE_CREATED, actor, item.pk)
                return response(resource(item), 201, item)
        except ValueError:
            return self.invalid()
        except DatabaseError:
            return self.failed()

class ReferenceDetailView(ReferencesView):
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def patch(self, request, reference_id):
        return self.mutate(request, reference_id, delete=False)

    def delete(self, request, reference_id):
        return self.mutate(request, reference_id, delete=True)

    def mutate(self, request, reference_id, *, delete):
        try:
            with transaction.atomic():
                actor = self.actor(request, lock=True)
                if actor is None:
                    return self.denied()
                item = WebReference.objects.select_for_update().filter(pk=reference_id, owner=actor).first()
                if item is None:
                    return self.unavailable()
                token = request.headers.get("If-Match")
                if token is None:
                    return error("revision_required", "If-Match is required", 428)
                if not REVISION.fullmatch(token):
                    return self.invalid()
                if token != f'"rev-{item.revision}"':
                    return error("revision_conflict", "Reference has changed", 412)
                if delete:
                    if request.data:
                        return self.invalid()
                    item.delete()
                    audit(SecurityAuditEvent.Action.WEB_REFERENCE_DELETED, actor, reference_id)
                    return response(status=204)
                values = fields(request.data)
                for key, value in values.items():
                    setattr(item, key, value)
                item.revision += 1
                item.save(update_fields=(*values, "revision", "updated_at"))
                audit(SecurityAuditEvent.Action.WEB_REFERENCE_UPDATED, actor, item.pk)
                return response(resource(item), item=item)
        except ValueError:
            return self.invalid()
        except DatabaseError:
            return self.failed()
