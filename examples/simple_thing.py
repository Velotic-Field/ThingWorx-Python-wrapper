"""
Example: Simple ThingWorx Edge Thing

Demonstrates connecting to a ThingWorx platform, registering properties,
services, and events, then pushing property updates.

Platform Setup:
    1. In ThingWorx Composer, create a Thing called "PythonTestThing"
    2. Use a basic "RemoteThing", define the properties/services
       in Composer first, then the SDK just binds and pushes values.

Prerequisites:
    1. Build the C SDK: twCSdk.dll (Windows) or libtwCSdk.so (Linux)
    2. Set TWCSDK_LIB_PATH to the directory containing the library
    3. Have a ThingWorx platform instance running with an Application Key
"""

import time
import random

from thingworx import (
    ThingWorxClient, Thing, DataShape, InfoTable,
    BaseType, MsgCode, LogLevel, ThingWorxError,
)

# ============================================================================
# Configuration -- update these for your environment
# ============================================================================
PLATFORM_HOST = "localhost"
PLATFORM_PORT = 443           # 8016 = HTTP/WS (non-secure), 443 = HTTPS/WSS
APP_KEY = "*****"
THING_NAME = "PyDemo"

# TLS anchor (only relevant when PLATFORM_PORT is a TLS port). REQUIRED if the
# platform's certificate is self-signed or issued by an internal CA: the C SDK
# turns on SSL_VERIFY_PEER during the handshake and loads no trust anchors (it
# ignores the OS trust store), so self_signed_ok alone cannot make it verify.
# Export the cert with:
#   openssl s_client -connect <host>:443 -showcerts </dev/null \
#     | openssl x509 -out platform_ca.pem
CA_CERT = None                 # e.g. "platform_ca.pem"

# Simulated sensor value
current_temperature = 72.0


def main():
    # Declared global so the loop below can do `current_temperature += ...`.
    # Without this, the augmented assignment makes it a local and raises
    # UnboundLocalError on the first iteration -- before any data is sent.
    global current_temperature

    # For non-secure connections (port 8016), disable encryption
    use_encryption = (PLATFORM_PORT != 8016)

    with ThingWorxClient(
        host=PLATFORM_HOST,
        port=PLATFORM_PORT,
        app_key=APP_KEY,
        gateway_name="PythonGateway",
        encryption=use_encryption,
        # self_signed_ok only matters when TLS is on (it was inverted here).
        self_signed_ok=use_encryption,
        ca_cert=CA_CERT,                                # trust anchor; see CA_CERT above
        offline_msg_store_dir="<OFFLINE-STORE-DIR>",   # where to store buffered msgs
        offline_msg_queue_size=1048576,
    ) as client:

        client.set_log_level(LogLevel.WARN)

        # Create a Thing
        thing = Thing(client, THING_NAME)

        # ================================================================
        # Register a property with a handler
        # This tells the SDK about the property so it can:
        #   - Respond to read/write requests from the platform
        # ================================================================
        @thing.property_handler("Temperature", BaseType.NUMBER,
                                description="Current temperature",
                                push_type="ALWAYS")
        def handle_temperature(entity, prop_name, value, is_write):
            global current_temperature
            if is_write:
                current_temperature = value
                print(f"  [Property Write] Temperature set to: {value}")
            return MsgCode.SUCCESS

        # ================================================================
        # Bind event callback (fires when bind/unbind completes)
        # ================================================================
        @thing.on_bind
        def on_bind(entity_name, is_bound):
            print(f"  [Bind Event] '{entity_name}' {'bound' if is_bound else 'unbound'}")

        # Connect and bind
        print(f"Connecting to {PLATFORM_HOST}:{PLATFORM_PORT}...")
        client.connect(timeout=10000, retries=5)
        print(f"Connected: {client.is_connected}")

        print(f"Binding thing '{THING_NAME}'...")
        thing.bind()

        # Main loop -- push property updates
        print("Running... (Ctrl+C to stop)\n")
        try:
            while True:
                if not client.is_connected:
                    print("  Waiting for reconnect...")
                    time.sleep(1)
                    continue

                # Simulate temperature changes
                current_temperature += random.uniform(-1.5, 1.5)

                # Write the value to the platform.
                # NOTE: write_property() reliably updates the platform value.
                try:
                    thing.write_property("Temperature", current_temperature)
                    print(f"  Temperature: {current_temperature:.1f} (written)")
                except ThingWorxError as e:
                    print(f"  Write failed: {e}")

                time.sleep(1)

        except KeyboardInterrupt:
            print("\nShutting down...")

        # Cleanup
        thing.unbind()
        thing.unregister()
        print("Done.")


if __name__ == "__main__":
    main()
