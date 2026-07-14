import subprocess
import json
import time
from lib_ui import launcher_loaded
from logger import Logger
Logger.initialize()
logger = Logger.get_logger()


class Device:
    def __init__(self):
        self.status = 0

    @staticmethod
    def get_adb_devices():
        result = subprocess.run(
            ["adb", "devices"],
            capture_output=True,
            text=True
        )

        lines = result.stdout.splitlines()
        #print(lines)

        devices = []
        for line in lines[1:]:  # skip "List of devices attached"
            if "\tdevice" in line:
                serial = line.split("\t")[0]
                devices.append(serial)
        #print(devices)
        return devices

    @staticmethod
    def get_device_status(dsn):
        if dsn in Device.get_adb_devices():
            logger.debug(f"Device: {dsn} status on")
            return True
        logger.debug(f"Device: {dsn} status off")
        return False

    @staticmethod
    def get_battery_level(dsn):
        result = subprocess.run(
            ["adb", "-s", dsn, "shell", "dumpsys", "battery"],
            capture_output=True,
            text=True
        )
        level = None
        for line in result.stdout.splitlines():
            line = line.strip()
            if line.startswith("level:"):
                level = int(line.split(":", 1)[1].strip())
                break

        logger.debug(f"get_battery_level: Battery Level for {dsn}: {level}")
        return level

    @staticmethod
    def power_cycle(dsn):
        result = subprocess.run(
            ["adb", "-s", dsn, "reboot"],
            capture_output=True,
            text=True
        )
        logger.debug(result.stdout)
        logger.debug(result.stderr)



    @staticmethod
    def unlock_device(dsn):
        logger.debug(f"\n Unlock device : {dsn}")
        cmd = ["adb", "-s", dsn, "shell", "dumpsys", "window"]

        result = subprocess.run(cmd, capture_output=True, text=True)
        output = result.stdout

        if "mDreamingLockscreen" in output:
            logger.debug("Lockscreen detected")
            # unlock
            time.sleep(1)
            cmd = ["adb", "-s", dsn, "shell", "svc", "power", "stay", "on", "true"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            time.sleep(1)
            cmd = ["adb", "-s", dsn, "shell", "input", "swipe", "500", "1500", "500", "300"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            time.sleep(1)

    @staticmethod
    def flash_build(dsn, build):
        logger.debug(f"\n Flash build started for {dsn} with {build}")
        time.sleep(10)
        cmd = ["adb", "-s", dsn, "reboot", "bootloader"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        time.sleep(5)
        
        cmd = flashall.bat /eu
        logger.debug("\n Flash build ended")

def get_devices_by_hub(data, hub_port):
    for hub in data["hub_interface"]:
        if hub["hub_port"] == hub_port:
            return hub["devices"]
    return []

def load_device_map(hub_port=None, filename=None):
    if not hub_port:
        logger.debug("\n load_device_map: Hub port not provided")
        return None
    if not filename:
        filename = "devices.json"
    device_map = {}
    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)
        device_data = get_devices_by_hub(data, hub_port)
    for item in device_data:
        device_map[item["device_id"]] = item["port"]
    return device_map

def power_cycle_all(hub_port):
    logger.debug(f"power_cycle_all: power cycling all devices for hub : {hub_port}")
    failed_to_power_cycle = False
    devices = load_device_map(hub_port, "devices.json")
    for dsn, port in devices.items():
        Device.power_cycle(dsn)
    time.sleep(60)
    launcher_up = False
    while not launcher_up:
        for dsn, port in devices.items():
            launcher_up = True
            if not launcher_loaded(dsn):
                launcher_up = False
    for i in range(1):
        for dsn, port in devices.items():
            if not Device.get_device_status(dsn):
                failed_to_power_cycle = True
        if failed_to_power_cycle:
            time.sleep(5)
        else:
            break

    if failed_to_power_cycle:
        raise Exception("Power cycle failed")
    else:
        logger.debug("\n All devices powered on")

def power_cycle(dsn):
    cmd = ["adb", "-s", dsn, "shell", "reboot"]
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True
    )
    logger.debug(result.stdout)
    logger.debug(result.stderr)
    time.sleep(10)

def unlock_all_devices(hub_port):
    logger.debug(f"unlock_all_devices: unlock all devices for hub : {hub_port}")
    failed_to_unlock = False
    devices = load_device_map(hub_port, "devices.json")
    for dsn, port in devices.items():
        Device.unlock_device(dsn)
        time.sleep(2)

if __name__ == '__main__':
    d = Device()
    status = d.get_device_status("N2FM120269")
    logger.debug(status)




