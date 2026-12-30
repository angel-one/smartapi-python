import os
import sys
import unittest

root_directory = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
sys.path.append(root_directory)

from SmartApi.smartConnect import SmartConnect


class ClientHeaderTests(unittest.TestCase):
    """The values passed to the constructor must be the ones the API sees in the request headers."""

    def setUp(self):
        self.client = SmartConnect(
            api_key="api-key",
            clientPublicIP="203.0.113.9",
            clientLocalIP="10.0.0.5",
            clientMacAddress="aa:bb:cc:dd:ee:ff",
            userType="USER",
            sourceID="APP",
            disable_ssl=True,
        )

    def test_public_ip_header_uses_the_constructor_value(self):
        self.assertEqual(self.client.requestHeaders()["X-ClientPublicIP"], "203.0.113.9")

    def test_local_ip_header_uses_the_constructor_value(self):
        self.assertEqual(self.client.requestHeaders()["X-ClientLocalIP"], "10.0.0.5")

    def test_mac_address_header_uses_the_constructor_value(self):
        self.assertEqual(self.client.requestHeaders()["X-MACAddress"], "aa:bb:cc:dd:ee:ff")

    def test_user_type_and_source_id_use_the_constructor_values(self):
        headers = self.client.requestHeaders()
        self.assertEqual(headers["X-UserType"], "USER")
        self.assertEqual(headers["X-SourceID"], "APP")

    def test_headers_fall_back_to_the_defaults_when_nothing_is_passed(self):
        client = SmartConnect(api_key="api-key", disable_ssl=True)
        headers = client.requestHeaders()
        self.assertEqual(headers["X-ClientPublicIP"], client.clientPublicIp)
        self.assertEqual(headers["X-ClientLocalIP"], client.clientLocalIp)
        self.assertEqual(headers["X-MACAddress"], client.clientMacAddress)
        self.assertEqual(headers["X-UserType"], "USER")
        self.assertEqual(headers["X-SourceID"], "WEB")


if __name__ == "__main__":
    unittest.main()
