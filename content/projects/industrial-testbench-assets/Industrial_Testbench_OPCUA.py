# ==========================================
# PROJECT: Industrial Testbench V1.0
# MODULE: Modbus TCP to OPC UA Gateway
# REVISION: 0.2 (bidirectional gateway)
# AUTHOR: Kunal Bhai Patel
# ==========================================

import asyncio
import os
from asyncua import Server, ua
from pymodbus.client import AsyncModbusTcpClient

# MODBUS CONFIGURATION
ESP32_IP = os.environ.get("ESP32_IP")
if not ESP32_IP:
    raise SystemExit("Set ESP32_IP to the address shown on your ESP32 OLED.")
MODBUS_PORT = 502
SCALE = 10.0

# OPC UA CONFIGURATION
OPCUA_ENDPOINT = (
    "opc.tcp://127.0.0.1:4840/IndustrialTestbench"
)

NAMESPACE = "urn:industrial:testbench:v1"

POLL_INTERVAL = 1.0


async def main():

    # Initialize OPC UA server
    server = Server()
    await server.init()

    server.set_endpoint(OPCUA_ENDPOINT)
    server.set_server_name("Industrial Testbench V1.0")

    server.set_security_policy([
        ua.SecurityPolicyType.NoSecurity
    ])

    idx = await server.register_namespace(NAMESPACE)

    # Create industrial information model
    station = await server.nodes.objects.add_object(
        idx, "IndustrialTestbench"
    )

    process = await station.add_object(
        idx, "ThermalProcess"
    )

    diagnostics = await station.add_object(
        idx, "Diagnostics"
    )

    # OPC UA process variables
    sp_node = await process.add_variable(
        ua.NodeId("Setpoint", idx),
        "Setpoint", 0.0
    )

    pv_node = await process.add_variable(
        ua.NodeId("Temperature", idx),
        "Temperature", 0.0
    )

    error_node = await process.add_variable(
        ua.NodeId("ControlError", idx),
        "ControlError", 0.0
    )

    status_node = await diagnostics.add_variable(
        ua.NodeId("ModbusConnected", idx),
        "ModbusConnected", False
    )
    # Remote setpoint command
    command_node = await process.add_variable(
        ua.NodeId("RequestedSetpoint", idx),
        "RequestedSetpoint", -1.0
    )

    await command_node.set_writable()

    # Command execution status
    command_status = await diagnostics.add_variable(
        ua.NodeId("CommandStatus", idx),
        "CommandStatus", "Ready"
    )
    
    # Create Modbus TCP client
    client = AsyncModbusTcpClient(
        ESP32_IP,
        port=MODBUS_PORT,
        timeout=3,
        retries=1
    )

    print("====================================")
    print("INDUSTRIAL TESTBENCH V1.0")
    print("OPC UA Gateway")
    print("Endpoint:", OPCUA_ENDPOINT)
    print("Namespace index:", idx)
    print("====================================")

    try:

        async with server:

            while True:

                try:

                    if not client.connected:

                        if not await client.connect():
                            raise ConnectionError(
                                "ESP32 connection failed"
                            )

                    # Receive OPC UA setpoint command
                    requested = await command_node.read_value()

                    if requested != -1.0:

                        # Consume the command
                        await command_node.write_value(-1.0)

                        # Validate requested temperature
                        if 22.0 <= requested <= 75.0:

                            raw_value = int(round(
                                requested * SCALE
                            ))

                            await command_status.write_value(
                                "Pending"
                            )

                            try:

                                response = await client.write_register(
                                    0, raw_value, device_id=1
                                )

                                if response.isError():
                                    raise RuntimeError(
                                        "Modbus write failed"
                                    )

                                # Verify register readback
                                check = await client.read_holding_registers(
                                    0, count=1, device_id=1
                                )

                                if (check.isError() or
                                    check.registers[0] != raw_value):

                                    raise RuntimeError(
                                        "Readback verification failed"
                                    )

                                await command_status.write_value(
                                    "Accepted"
                                )

                                print(
                                    f"OPC UA COMMAND: "
                                    f"{raw_value / SCALE:.1f} C"
                                )

                            except Exception:

                                await command_status.write_value(
                                    "Failed - check connection"
                                )

                                raise

                        else:

                            await command_status.write_value(
                                "Rejected - range 22 to 75 C"
                            )


                    # Read Modbus holding register
                    sp_response = (
                        await client.read_holding_registers(
                            0, count=1, device_id=1
                        )
                    )

                    # Read Modbus input register
                    pv_response = (
                        await client.read_input_registers(
                            0, count=1, device_id=1
                        )
                    )

                    if (sp_response.isError()
                            or pv_response.isError()):
                        raise RuntimeError(
                            "Modbus register read failed"
                        )

                    # Decode register values
                    sp = sp_response.registers[0] / SCALE
                    pv = pv_response.registers[0] / SCALE
                    error = sp - pv

                    # Publish values through OPC UA
                    await sp_node.write_value(float(sp))
                    await pv_node.write_value(float(pv))
                    await error_node.write_value(float(error))
                    await status_node.write_value(True)

                    print(
                        f"SP: {sp:.1f} C | "
                        f"PV: {pv:.1f} C | "
                        f"ERR: {error:.1f} C | "
                        "Modbus: ONLINE"
                    )

                except Exception as exc:

                    await status_node.write_value(False)

                    client.close()

                    print("Communication fault:", exc)

                await asyncio.sleep(POLL_INTERVAL)

    finally:

        client.close()


if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("Gateway stopped.")
