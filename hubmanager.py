import subprocess
import time
import os
import logging
from device_interface import Device, load_device_map
from logger import Logger
from dotenv import load_dotenv



# Hub manager
CUSBC = r"CUSBC.exe"
# Hub manager com port
COM_PORT = r"COM3"

Logger.initialize()
logger = Logger.get_logger()
load_dotenv()
DEFAULT_HUB_PORT = os.getenv("DEFAULT_HUB_PORT", "").upper()
# map of device dsn : port
device_map = load_device_map(DEFAULT_HUB_PORT, "devices.json")


class HubManager:
    def __init__(self, com_port=None):
        self.exe = CUSBC
        self.com_port = DEFAULT_HUB_PORT
        if com_port:
            self.com_port = com_port
        if not com_port:
            logger.debug("\n Hub manager not initiated (port error)")
            raise ValueError(f"Invalid port: {com_port}")

    def port_on(self, port):
        return subprocess.run(
            [self.exe, f"/S:{self.com_port}", f"1:{port}"],
            capture_output=True,
            text=True
        )

    def port_off(self, port):
        return subprocess.run(
            [self.exe, f"/S:{self.com_port}", f"0:{port}"],
            capture_output=True,
            text=True
        )

    def reset_port(self, port):
        self.port_off(port)
        time.sleep(5)
        self.port_on(port)


def turn_off_charging(hub, dsn=None, port=None):
    if not hub:
        logger.debug("\nturn_off_device: Hub manager not initiated")
    # get device port
    if port:
        hub.port_off(port)
    elif dsn:
        port = device_map[dsn]
        hub.port_off(port)
    else:
        logger.error("turn_off_device: No dsn or port provided")


def turn_on_charging(hub, dsn=None, port=None):
    if not hub:
        logger.debug("\nturn_on_device: Hub manager not initiated")
    # get device port
    if port:
        hub.port_on(port)
    elif dsn:
        port = device_map[dsn]
        hub.port_on(port)
    else:
        logger.error("turn_on_device: No dsn or port provided")


def turn_on_all_charging(hub=None, devices=None):
    logger.debug("turn_on_all: Turning on all devices")
    failed_to_power_on = False
    if not hub:
        logger.debug("\nturn_on_all: Hub manager not initiated")
    else:
        if not devices:
            devices = device_map
        for dsn, port in devices.items():
            hub.port_on(port)
        time.sleep(5)
        for dsn, port in devices.items():
            if not Device.get_device_status(dsn):
                logger.debug(f"turn_on_all: Device DSN: {dsn} did not power up")
                failed_to_power_on = True
        if failed_to_power_on:
            logger.debug("turn_on_all: Not all devices powered on")
        else:
            logger.debug("turn_on_all: All devices powered on")


def turn_off_all_charging(hub=None, devices=None):
    logger.debug(f"turn_off_all: Turing off all devices for hub : {hub}")
    failed_to_power_off = False
    if not hub:
        logger.debug("\nturn_off_all: Hub manager not initiated")
        return 0
    if not devices:
        devices = device_map
    for dsn, port in devices.items():
        hub.port_off(port)

    for dsn, port in devices.items():
        if Device.get_device_status(dsn):
            logger.debug(f"turn_off_all: Device DSN: {dsn} did not power off")
            failed_to_power_off = True

    if failed_to_power_off:
        logger.debug(": turn_off_allNot all devices powered on")
    else:
        logger.debug("turn_off_all: All devices powered off")


if __name__ == '__main__':
    cHub = HubManager(COM_PORT)
    cHub.port_off(4)
    time.sleep(2)
    cHub.port_on(4)
    time.sleep(5)
    cHub.reset_port(2)

