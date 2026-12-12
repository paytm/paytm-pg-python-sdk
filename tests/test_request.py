import json
import unittest
from unittest.mock import patch

from paytmpg.merchant.models.SDKResponse import SDKResponse
from paytmpg.pg.Request import Request
from paytmpg.pg.SDKException import SDKException
from paytmpg.pg.constants.MerchantProperty import MerchantProperty
from paytmpg.pg.response.InitiateTransactionResponse import InitiateTransactionResponse


class FakeResponse:
    """Minimal stand in for requests.Response with the attributes Request uses"""

    def __init__(self, status_code, content):
        self.status_code = status_code
        self.content = content

    def json(self):
        return json.loads(self.content)


class RequestHttpErrorTest(unittest.TestCase):
    def setUp(self):
        MerchantProperty.set_logger_name("request-test")
        self.request = object()
        self.url = "https://securestage.paytmpayments.test/order/initiate"

    def _process(self, status_code, content):
        response = SDKResponse().set_response_object(InitiateTransactionResponse())
        with patch("paytmpg.pg.Request.post", return_value=FakeResponse(status_code, content)):
            Request.process(self.request, self.url, response)
        return response

    def test_http_400_raises_sdk_exception(self):
        content = '{"error":"invalid checksum"}'
        with self.assertRaises(SDKException) as raised:
            self._process(400, content)
        self.assertIn("400", raised.exception.get_msg())
        self.assertEqual(raised.exception.get_raw_data(), content)

    def test_http_500_raises_sdk_exception(self):
        content = "<html>internal server error</html>"
        with self.assertRaises(SDKException) as raised:
            self._process(500, content)
        self.assertIn("500", raised.exception.get_msg())
        self.assertEqual(raised.exception.get_raw_data(), content)

    def test_http_400_keeps_raw_response_body(self):
        content = '{"error":"invalid checksum"}'
        response = SDKResponse().set_response_object(InitiateTransactionResponse())
        with patch("paytmpg.pg.Request.post", return_value=FakeResponse(400, content)):
            with self.assertRaises(SDKException):
                Request.process(self.request, self.url, response)
        self.assertEqual(response.get_json_response(), content)


if __name__ == "__main__":
    unittest.main()
