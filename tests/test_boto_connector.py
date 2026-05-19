import os
from unittest.mock import MagicMock, patch

from moto import mock_aws

from tap_dynamodb.connectors.aws_boto_connector import AWSBotoConnector


@patch(
    "tap_dynamodb.connectors.aws_boto_connector.boto3.Session",
    return_value="mock_session",
)
@mock_aws
def test_get_session_base(patch):
    auth = AWSBotoConnector(
        {
            "aws_access_key_id": "foo",
            "aws_secret_access_key": "bar",
            "aws_default_region": "baz",
        },
        "dynamodb",
    )
    session = auth.get_session()
    patch.assert_called_with(
        aws_access_key_id="foo",
        aws_secret_access_key="bar",
        region_name="baz",
    )
    assert session == "mock_session"


@patch(
    "tap_dynamodb.connectors.aws_boto_connector.boto3.Session",
    return_value="mock_session",
)
@mock_aws
def test_get_session_w_token(patch):
    auth = AWSBotoConnector(
        {
            "aws_access_key_id": "foo",
            "aws_secret_access_key": "bar",
            "aws_session_token": "abc",
            "aws_default_region": "baz",
        },
        "dynamodb",
    )
    session = auth.get_session()
    patch.assert_called_with(
        aws_access_key_id="foo",
        aws_secret_access_key="bar",
        aws_session_token="abc",
        region_name="baz",
    )
    assert session == "mock_session"


@patch(
    "tap_dynamodb.connectors.aws_boto_connector.boto3.Session",
    return_value="mock_session",
)
@mock_aws
def test_get_session_w_profile(patch):
    auth = AWSBotoConnector(
        {
            "aws_profile": "foo",
        },
        "dynamodb",
    )
    session = auth.get_session()
    patch.assert_called_with(
        profile_name="foo",
    )
    assert session == "mock_session"


@patch(
    "tap_dynamodb.connectors.aws_boto_connector.boto3.Session",
    return_value="mock_session",
)
@mock_aws
def test_get_session_implicit(patch):
    auth = AWSBotoConnector({}, "dynamodb")
    session = auth.get_session()
    patch.assert_called_with()
    assert session == "mock_session"


@mock_aws
def test_get_session_assume_role():
    auth = AWSBotoConnector(
        {
            "aws_access_key_id": "foo",
            "aws_secret_access_key": "bar",
            "aws_default_region": "baz",
            "aws_assume_role_arn": "arn:aws:iam::123456778910:role/my-role-name",
        },
        "dynamodb",
    )
    auth.get_session()


@mock_aws
def test_get_client():
    auth = AWSBotoConnector(
        {
            "aws_access_key_id": "foo",
            "aws_secret_access_key": "bar",
            "aws_default_region": "baz",
        },
        "dynamodb",
    )
    session = auth.get_session()
    auth.get_client(session, "dynamodb")


@mock_aws
def test_get_resource():
    auth = AWSBotoConnector(
        {
            "aws_access_key_id": "foo",
            "aws_secret_access_key": "bar",
            "aws_default_region": "baz",
        },
        "dynamodb",
    )
    session = auth.get_session()
    auth.get_resource(session, "dynamodb")


@mock_aws
def test_get_client_without_endpoint_url():
    auth = AWSBotoConnector({}, "dynamodb")
    session = MagicMock()
    session.client = MagicMock(return_value="mock_client")

    client = auth.get_client(session, "dynamodb")

    session.client.assert_called_once_with("dynamodb")
    assert client == "mock_client"


@mock_aws
@patch.dict(os.environ, {"TAP_DYNAMODB_AWS_ENDPOINT_URL": "http://localhost:4566"})
def test_get_client_with_endpoint_url_from_env():
    auth = AWSBotoConnector({}, "dynamodb")
    session = MagicMock()
    session.client = MagicMock(return_value="mock_client")

    client = auth.get_client(session, "dynamodb")

    session.client.assert_called_once_with(
        "dynamodb",
        endpoint_url="http://localhost:4566",
    )
    assert client == "mock_client"


@mock_aws
@patch.dict(os.environ, {"TAP_DYNAMODB_AWS_ENDPOINT_URL": "http://localhost:4566"})
def test_assume_role_sts_client_uses_endpoint_url():
    auth = AWSBotoConnector(
        {
            "aws_access_key_id": "foo",
            "aws_secret_access_key": "bar",
            "aws_default_region": "baz",
            "aws_assume_role_arn": "arn:aws:iam::123456778910:role/my-role-name",
        },
        "dynamodb",
    )
    session = MagicMock()
    sts_client = MagicMock()
    sts_client.assume_role.return_value = {
        "Credentials": {
            "AccessKeyId": "assumed-key",
            "SecretAccessKey": "assumed-secret",
            "SessionToken": "assumed-token",
        }
    }
    session.client = MagicMock(return_value=sts_client)

    with patch(
        "tap_dynamodb.connectors.aws_boto_connector.boto3.Session",
        return_value=session,
    ):
        auth.get_session()

    session.client.assert_called_once_with(
        "sts",
        endpoint_url="http://localhost:4566",
    )
