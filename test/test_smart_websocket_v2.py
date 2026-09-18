import os
import struct
import sys
import unittest

root_directory = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
sys.path.append(root_directory)

from SmartApi.smartWebSocketV2 import SmartWebSocketV2


def _pack_best5_level(flag, quantity, price, orders):
    return struct.pack("<H", flag) + struct.pack("<q", quantity) + struct.pack("<q", price) + struct.pack("<H", orders)


def _build_snap_quote_packet(buy_prices, sell_prices):
    packet = bytearray(379)
    struct.pack_into("<B", packet, 0, SmartWebSocketV2.SNAP_QUOTE)
    struct.pack_into("<B", packet, 1, SmartWebSocketV2.NSE_FO)
    token = b"TESTTOKEN"
    packet[2:2 + len(token)] = token
    levels = []
    for price in buy_prices:
        levels.append(_pack_best5_level(0, 100, price, 2))
    for price in sell_prices:
        levels.append(_pack_best5_level(1, 100, price, 2))
    packet[147:347] = b"".join(levels)
    return bytes(packet)


class TestSnapQuoteBest5(unittest.TestCase):
    def setUp(self):
        self.ws = SmartWebSocketV2("auth", "key", "client", "feed")

    def test_best5_sides_are_not_swapped(self):
        buy_prices = [100, 101, 102, 103, 104]
        sell_prices = [200, 201, 202, 203, 204]
        parsed = self.ws._parse_binary_data(_build_snap_quote_packet(buy_prices, sell_prices))
        buy_out = [level["price"] for level in parsed["best_5_buy_data"]]
        sell_out = [level["price"] for level in parsed["best_5_sell_data"]]
        self.assertEqual(sorted(buy_out), buy_prices)
        self.assertEqual(sorted(sell_out), sell_prices)
        self.assertTrue(all(level["flag"] == 0 for level in parsed["best_5_buy_data"]))
        self.assertTrue(all(level["flag"] == 1 for level in parsed["best_5_sell_data"]))
        self.assertLess(max(buy_out), min(sell_out))

    def test_best5_bucketing_by_flag(self):
        raw = _pack_best5_level(0, 10, 50, 1) + _pack_best5_level(1, 10, 60, 1)
        out = self.ws._parse_best_5_buy_and_sell_data(raw)
        self.assertEqual([level["price"] for level in out["best_5_buy_data"]], [50])
        self.assertEqual([level["price"] for level in out["best_5_sell_data"]], [60])


if __name__ == "__main__":
    unittest.main()
