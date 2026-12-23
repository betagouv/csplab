from application.commons.services.log_action import AuditLogDetails
from presentation.recruteur.serializers import AuditLogDetailsSerializer


def test_log_action_details_and_serializer_share_the_same_keys():
    assert set(AuditLogDetails.__annotations__) == set(
        AuditLogDetailsSerializer().fields
    )
