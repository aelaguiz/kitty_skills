import base64
import sys
import unittest
from pathlib import Path


SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "skills" / "codex" / "terminal-context" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import tc_common  # noqa: E402


class TestDecodeUserVar(unittest.TestCase):
    def test_decodes_base64(self) -> None:
        raw = "main"
        enc = base64.b64encode(raw.encode("utf-8")).decode("ascii")
        self.assertEqual(tc_common.decode_user_var(enc), raw)

    def test_decodes_base64_without_padding(self) -> None:
        raw = "feature/auth"
        enc = base64.b64encode(raw.encode("utf-8")).decode("ascii").rstrip("=")
        self.assertEqual(tc_common.decode_user_var(enc), raw)

    def test_none_is_empty(self) -> None:
        self.assertEqual(tc_common.decode_user_var(None), "")


class TestLsofParsing(unittest.TestCase):
    def test_parses_macos_listen_lines(self) -> None:
        sample = "\n".join(
            [
                "COMMAND     PID     USER   FD   TYPE             DEVICE SIZE/OFF NODE NAME",
                "redis-ser   576 aelaguiz    6u  IPv4 0x362e6d2dbdf6d065      0t0  TCP 127.0.0.1:6379 (LISTEN)",
                "sharingd    512 aelaguiz   20u  IPv6 0x9be1de9832caa5d3      0t0  TCP *:8770 (LISTEN)",
                "notlisten   999 aelaguiz   20u  IPv6 0x9be1de9832caa5d3      0t0  TCP *:9000",
            ]
        )
        listeners = tc_common.parse_lsof_listeners(sample)
        ports = sorted([l.port for l in listeners])
        self.assertEqual(ports, [6379, 8770])


class TestServiceDetection(unittest.TestCase):
    def test_detects_node_dev_server(self) -> None:
        pane = {"cmdline": ["npm", "run", "dev"]}
        svc = tc_common.detect_service_type(pane)
        self.assertIsNotNone(svc)
        self.assertEqual(svc.get("type"), "dev_server")

    def test_detects_editor(self) -> None:
        pane = {"cmdline": ["nvim"]}
        svc = tc_common.detect_service_type(pane)
        self.assertIsNotNone(svc)
        self.assertEqual(svc.get("type"), "editor")


class TestPortToPaneMapping(unittest.TestCase):
    def test_maps_ports_to_panes_by_pid(self) -> None:
        kitty_state = [
            {
                "id": 1,
                "tabs": [
                    {
                        "id": 10,
                        "windows": [
                            {"id": 100, "pid": 111},
                            {"id": 200, "pid": 222},
                        ],
                    }
                ],
            }
        ]
        ports = [
            {"port": 3000, "pid": 222, "process_name": "node", "protocol": "tcp"},
            {"port": 5173, "pid": 999, "process_name": "node", "protocol": "tcp"},
        ]
        mapping = tc_common.map_ports_to_panes(kitty_state, ports)
        self.assertEqual(mapping, {3000: 200})


if __name__ == "__main__":
    unittest.main()

