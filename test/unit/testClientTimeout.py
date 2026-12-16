import sys
import os
import unittest

sys.path.append(os.path.abspath('.'))

import requests
from mock import MagicMock, patch

from trolley.client import Client, DEFAULT_TIMEOUT
from trolley.configuration import Configuration
from trolley.exceptions.invalidServerConnectionException import InvalidServerConnectionException


def ok_response():
    response = MagicMock()
    response.status_code = 200
    response.content = b'{"ok": true}'
    return response


class TestClientTimeout(unittest.TestCase):

    def client(self, **kwargs):
        return Client.create(Configuration("publickey", "privatekey", **kwargs))

    def test_every_method_sends_the_default_timeout(self):
        for method in ("get", "post", "patch", "delete"):
            with patch('trolley.client.requests.' + method, return_value=ok_response()) as call:
                self.client().sendRequest("/v1/balances", method.upper(), {} if method != "get" else "")
                self.assertEqual(call.call_args[1]["timeout"], DEFAULT_TIMEOUT, method)

    def test_timeout_is_configurable(self):
        with patch('trolley.client.requests.post', return_value=ok_response()) as call:
            self.client(timeout=30).post("/v1/batches", {})
            self.assertEqual(call.call_args[1]["timeout"], 30)

    def test_gateway_passes_timeout_to_configuration(self):
        gateway = Configuration.gateway("publickey", "privatekey", timeout=(5, 60))
        self.assertEqual(gateway.config.timeout, (5, 60))

    def test_class_level_configuration_uses_default_timeout(self):
        with patch('trolley.client.requests.get', return_value=ok_response()) as call:
            Client.create(Configuration).get("/v1/balances")
            self.assertEqual(call.call_args[1]["timeout"], DEFAULT_TIMEOUT)

    def test_timeout_raises_connection_exception_with_cause(self):
        with patch('trolley.client.requests.get', side_effect=requests.exceptions.ReadTimeout("slow")):
            with self.assertRaises(InvalidServerConnectionException) as raised:
                self.client().get("/v1/balances")
            self.assertIsInstance(raised.exception.__cause__, requests.exceptions.Timeout)


if __name__ == '__main__':
    unittest.main()
