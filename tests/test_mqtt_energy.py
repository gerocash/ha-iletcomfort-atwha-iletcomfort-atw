"""Tests for ATW MQTT 0x04 energy push frame extraction."""

import json

from custom_components.iletcomfort_atw.mqtt import decode_push_energy_payload


def _push_payload(body: bytes) -> str:
    frame = bytearray([0xAA, 0x00, 0xC3, 0, 0, 0, 0, 0, 0, 0x03])
    frame.extend(body)
    frame[1] = len(frame)
    frame.append((~sum(frame[1:]) + 1) & 0xFF)
    return json.dumps(
        {"messageType": "status", "data": {"commandHex": frame.hex()}}
    )


def test_decode_atw_energy_notify_frame():
    body = bytes([0x04, 0x15]) + (1234).to_bytes(4, "big") + (5678).to_bytes(4, "big") + bytes([0xFE])
    assert decode_push_energy_payload(_push_payload(body)) == body


def test_reject_non_energy_subtype():
    body = bytes([0x01]) + bytes(10)
    assert decode_push_energy_payload(_push_payload(body)) is None


def test_reject_short_energy_body():
    body = bytes([0x04, 0x01]) + bytes(5)
    assert decode_push_energy_payload(_push_payload(body)) is None
