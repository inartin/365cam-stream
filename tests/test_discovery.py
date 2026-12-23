import asyncio
import unittest
from unittest.mock import Mock, call, patch

import stream


class DiscoveryTests(unittest.IsolatedAsyncioTestCase):
    async def test_waits_for_pending_packet_and_continues_with_active_camera(self):
        loop = asyncio.get_running_loop()
        transport = Mock()
        transport.get_write_buffer_size.side_effect = [0, 4, 4, 0, 0]
        packets = [b"first", b"second"]

        with (
            patch("socket.socket") as sock,
            patch.object(loop, "create_datagram_endpoint", return_value=(transport, None)),
            patch.object(stream.Discovery, "get_possible_discovery_packets", return_value=packets),
            patch.object(stream, "SESSIONS", {"active": object()}),
            patch("asyncio.sleep") as sleep,
        ):
            sock.return_value.getsockname.return_value = ("192.0.2.1", 0)
            sleep.side_effect = [None, None, asyncio.CancelledError]
            events = Mock()
            events.attach_mock(transport.sendto, "send")
            events.attach_mock(sleep, "wait")
            with self.assertRaises(asyncio.CancelledError):
                await stream.subnet_spray_discover(Mock())

        target = ("255.255.255.255", 32108)
        self.assertEqual(events.mock_calls, [
            call.send(b"first", target),
            call.wait(0.1),
            call.wait(0.1),
            call.send(b"second", target),
            call.wait(0.02),
        ])
        transport.close.assert_called_once()
