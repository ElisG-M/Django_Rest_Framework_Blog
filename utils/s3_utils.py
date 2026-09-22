import logging
import boto3
from django.conf import settings
from botocore.exceptions import ClientError
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding

logger = logging.getLogger(__name__)


def generate_presigned_url(S3_client, client_method, method_parameters, expires_in):
    """
    Generate a presigned URL for an S3 object.

    :param S3_client: Boto3 S3 client
    :param client_method: The name of the client method to call (e.g., 'get_object', 'put_object')
    :param method_parameters: A dictionary of parameters to pass to the client method
    :param expires_in: Time in seconds for the presigned URL to remain valid
    :return: Presigned URL as string. If error, returns None.
    """
    try:
        url = S3_client.generate_presigned_url(
            ClientMethod=client_method,
            Params=method_parameters,
            ExpiresIn=expires_in
        )
        logger.info("Got presigned URL: %S", url)
    except ClientError:
        logger.exception(
            "couldn't get a presigned URL for client  method '%S'.", client_method)
        raise
    return url


def rsa_signer(message):
    private_key = serialization.load_pem_private_key(
        settings.AWS_CLOUDFRONT_KEY,
        password=None,
        backend=default_backend()
    )

    signature = private_key.sign(
        message,
        padding.PKCS1v15(),
        hashes.SHA1()
    )
    return signature
