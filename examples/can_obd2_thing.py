"""
Example: CAN bus / OBD-II vehicle telemetry -> ThingWorx

Why this example exists
-----------------------
It shows the *real* reason to reach for Python when prototyping an edge
solution: the protocol library already exists. Reading a vehicle's CAN bus or
an OBD-II diagnostic port is two `pip install`s away --

    pip install python-can   # raw CAN frames (SocketCAN, PCAN, Vector, ...)
    pip install obd          # high-level OBD-II PID decoding over ELM327

...and the ThingWorx wrapper turns the decoded values into platform properties
with the same handful of calls used in `simple_thing.py`.

Hardware / transport options
----------------------------
- Raw CAN:  USB-CAN adapter (PCAN, Kvaser, Vector) or a Linux SocketCAN
            interface ("can0"). python-can abstracts the driver away.
- OBD-II:   a cheap ELM327 USB/Bluetooth dongle in the car's diagnostic port.
            The `obd` library speaks ELM327 and decodes standard PIDs
            (RPM, SPEED, COOLANT_TEMP, THROTTLE_POS, ...).

This file is a prototype scaffold: it runs against a real adapter if one is
present, and otherwise falls back to a built-in simulator so the ThingWorx
half can be demonstrated on any laptop.

Platform setup
--------------
Create a Thing "VehicleTelemetry" in Composer (Base Template:
RemoteThingWithAllFeatures so the SDK can push the property metadata), or
predefine the properties below on a plain RemoteThing.
"""

import random
import time

from thingworx import ThingWorxClient, Thing, BaseType, LogLevel, ThingWorxError

# ---------------------------------------------------------------------------
# Configuration -- edit for your environment
# ---------------------------------------------------------------------------
PLATFORM_HOST = "localhost"
PLATFORM_PORT = 8016                       # 8016 = HTTP/WS, 443 = HTTPS/WSS
APP_KEY = "*****"
THING_NAME = "VehicleTelemetry"

# TLS anchor (only relevant on a TLS port). REQUIRED if the platform cert is
# self-signed or internal-CA: the C SDK enables SSL_VERIFY_PEER during the
# handshake and loads no trust anchors (it ignores the OS trust store), so
# self_signed_ok alone cannot make it verify. Export with:
#   openssl s_client -connect <host>:443 -showcerts </dev/null \
#     | openssl x509 -out platform_ca.pem
CA_CERT = None                             # e.g. "platform_ca.pem"

OBD_PORT = None        # e.g. "COM5" / "/dev/ttyUSB0"; None = auto-detect
CAN_CHANNEL = "can0"   # SocketCAN channel (Linux) or adapter channel
PUSH_INTERVAL_S = 1.0

# The OBD-II signals we expose as ThingWorx properties.
#   property name        OBD command   ThingWorx BaseType
SIGNALS = {
    "EngineRPM":          ("RPM",          BaseType.NUMBER),
    "VehicleSpeed":       ("SPEED",        BaseType.NUMBER),
    "CoolantTemp":        ("COOLANT_TEMP", BaseType.NUMBER),
    "ThrottlePosition":   ("THROTTLE_POS", BaseType.NUMBER),
    "EngineLoad":         ("ENGINE_LOAD",  BaseType.NUMBER),
}


# ---------------------------------------------------------------------------
# Data sources -- a real OBD-II reader, or a simulator fallback
# ---------------------------------------------------------------------------
class Obd2Source:
    """Read live OBD-II PIDs through an ELM327 dongle via the `obd` library."""

    def __init__(self, port=None):
        import obd  # imported lazily so the simulator path needs no install
        self._obd = obd
        self.conn = obd.OBD(port) if port else obd.OBD()
        if not self.conn.is_connected():
            raise ConnectionError("No OBD-II adapter / vehicle connection")

    def read(self):
        values = {}
        for prop, (cmd_name, _bt) in SIGNALS.items():
            cmd = getattr(self._obd.commands, cmd_name)
            resp = self.conn.query(cmd)
            if not resp.is_null():
                # .magnitude strips the pint unit (e.g. 2300 from "2300 rpm")
                values[prop] = float(getattr(resp.value, "magnitude", resp.value))
        return values


class CanRawSource:
    """Read raw CAN frames via python-can (decode IDs for your own DBC)."""

    def __init__(self, channel="can0", bustype="socketcan"):
        import can  # python-can
        self.bus = can.interface.Bus(channel=channel, bustype=bustype)

    def read(self):
        # Real code decodes arbitration IDs against a DBC (see cantools).
        # Shown here only to make the python-can entry point concrete.
        msg = self.bus.recv(timeout=0.5)
        if msg is None:
            return {}
        return {"EngineRPM": (msg.data[0] << 8 | msg.data[1]) / 4.0}


class SimulatedSource:
    """No hardware? Generate plausible vehicle telemetry so the demo runs."""

    def __init__(self):
        self._rpm = 800.0
        self._speed = 0.0

    def read(self):
        self._rpm = max(700, min(6000, self._rpm + random.uniform(-200, 300)))
        self._speed = max(0, min(180, self._speed + random.uniform(-5, 6)))
        return {
            "EngineRPM": round(self._rpm),
            "VehicleSpeed": round(self._speed, 1),
            "CoolantTemp": round(85 + random.uniform(-3, 3), 1),
            "ThrottlePosition": round(min(100, self._rpm / 60), 1),
            "EngineLoad": round(random.uniform(20, 80), 1),
        }


def make_source():
    """Prefer a real OBD-II adapter, then raw CAN, then the simulator."""
    try:
        src = Obd2Source(OBD_PORT)
        print("Source: live OBD-II (ELM327)")
        return src
    except Exception as e:
        print(f"OBD-II unavailable ({e}); trying raw CAN...")
    try:
        src = CanRawSource(CAN_CHANNEL)
        print(f"Source: raw CAN on {CAN_CHANNEL}")
        return src
    except Exception as e:
        print(f"CAN unavailable ({e}); using simulator.")
        return SimulatedSource()


# ---------------------------------------------------------------------------
# Main: pipe decoded signals into ThingWorx properties
# ---------------------------------------------------------------------------
def main():
    source = make_source()
    use_encryption = (PLATFORM_PORT != 8016)

    with ThingWorxClient(
        host=PLATFORM_HOST,
        port=PLATFORM_PORT,
        app_key=APP_KEY,
        gateway_name="VehicleGateway",
        encryption=use_encryption,
        # self_signed_ok only matters when TLS is on (it was inverted here).
        self_signed_ok=use_encryption,
        ca_cert=CA_CERT,               # trust anchor; see CA_CERT above
    ) as client:
        client.set_log_level(LogLevel.WARN)
        thing = Thing(client, THING_NAME)

        # Register each decoded signal as a subscribed (pushed) property.
        for prop, (_cmd, base_type) in SIGNALS.items():
            thing.register_property(prop, base_type, push_type="ALWAYS")

        print(f"Connecting to {PLATFORM_HOST}:{PLATFORM_PORT}...")
        client.connect(timeout=10000, retries=3)
        thing.bind()
        print("Connected & bound. Streaming vehicle telemetry (Ctrl+C to stop)\n")

        try:
            while True:
                values = source.read()
                for prop, value in values.items():
                    thing.set_subscribed_property(prop, value)
                try:
                    thing.push_subscribed_properties()
                    print("  pushed: " + "  ".join(
                        f"{k}={v}" for k, v in values.items()))
                except ThingWorxError as e:
                    print(f"  push failed: {e}")
                time.sleep(PUSH_INTERVAL_S)
        except KeyboardInterrupt:
            print("\nShutting down...")

        thing.unbind()
        thing.unregister()
        print("Done.")


if __name__ == "__main__":
    main()
