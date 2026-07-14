import time
import json
import re
from hubmanager import *
from device_interface import Device, power_cycle_all, unlock_all_devices
from dotenv import load_dotenv
#from logger import Logger
from logutil import logger
from lib_common import start_battery_drain, stop_battery_drain, pull_log_from_device, PROJECT_PATH

from lib_ui import set_toggle
#Logger.initialize()
#logger = Logger.get_logger()
#test_complete = False
load_dotenv()
import uiautomator2 as u2

DEFAULT_HUB_PORT = os.getenv("DEFAULT_HUB_PORT", "").upper()
DEVICE_LOG_PATH = os.getenv("DEVICE_LOG_PATH", "")
DEST_LOG_PATH = os.getenv("DEST_LOG_PATH", "")
BUILD_FILE = os.getenv("BUILD_FILE", "")

def run_loop(hub, port):
    logger.debug("\n Run loop started")
    #global test_complete
    d = Device()
    devices = load_device_map(port)
    battery_drain_started = False
    test_complete = False
    charge_level_100 = False
    # Till charge level 100% for all devices
    while not charge_level_100:
        charge_level_100= True
        for current_device in devices:
            logger.debug(f"\n Current device in run_loop: {current_device}")
            status = d.get_device_status(current_device)
            if not status:
                charge_level_100 = False
            else:
                battery_status = d.get_battery_level(current_device)
                if battery_status != 100:
                    charge_level_100 = False
                else:
                    logger.debug(f"Battery level for {current_device} is {battery_status}")
            time.sleep(5)
            # wait for a minute for next check.
        time.sleep(60)

    # flash each device
    for current_device in devices:
        # get build details
        build_path = os.path.join(PROJECT_PATH, BUILD_FILE)
        logger.debug(f"\n Build path: {build_path}")
        if os.path.exists(build_path):
            # flash build
            d.flash_build(current_device, build_path)


    for current_device in devices:
        logger.debug(f"\n Current device in run_loop: {current_device}")
        status = d.get_device_status(current_device)
        if status:
            start_battery_drain(current_device)
            logger.info(f"Battery drain started for : {current_device}")
            battery_drain_started = True
        else:
            battery_drain_started = False
            logger.info(f"Battery drain not started for : {current_device}")
    # turn off all devices
    turn_off_all_charging(ch)
    # sleep for 2 minute
    time.sleep(120)
    if battery_drain_started:
        while not test_complete:
            test_complete = True
            # check battery status
            for current_device in devices:
                status = d.get_device_status(current_device)
                if not status:
                    # turn on device
                    turn_on_charging(hub=hub, dsn=current_device)
                    time.sleep(5)
                status = d.get_device_status(current_device)
                if not status:
                    logger.debug(f"Device {current_device} is not up after power on")
                    continue
                battery_status = d.get_battery_level(current_device)
                if battery_status is not None and battery_status < 100:
                    logger.debug(f"Battery level for {current_device} is {battery_status}, test_complete")
                    stop_battery_drain(current_device)
                else:
                    test_complete = False
                turn_off_charging(hub=hub, dsn=current_device)
            # wait for a minute for next check
            time.sleep(60)

                    # turn off device
    turn_on_all_charging(ch)
    # pull logs
    for current_device in devices:
        pull_log_from_device(current_device, DEVICE_LOG_PATH, DEST_LOG_PATH)



if __name__ == '__main__':
    #enable_ui_option("N2FM120178", "Waste some energy")
    #enable_ui_option("N2FM120269", "Waste some energy")
    #set_toggle("N2FM120178", "Waste some energy", False)
    #set_toggle("N2FM120269", "Waste some energy", False)

    enable = True
    if enable:
        # read json file
        # Using default hub. If you need, you can pass a different hub port which is provided in devices.json
        device_data = load_device_map(DEFAULT_HUB_PORT)
        logger.debug(f"device_data: {device_data}")
        # create hub manager
        ch = HubManager(DEFAULT_HUB_PORT)

        # Turn on all port in the beginning
        turn_off_all_charging(ch)
        time.sleep(5)
        turn_on_all_charging(ch)
        time.sleep(5)
        power_cycle_all(DEFAULT_HUB_PORT)
        time.sleep(10)
        unlock_all_devices(DEFAULT_HUB_PORT)
        time.sleep(2)
        run_loop(ch, DEFAULT_HUB_PORT)
