from logger import Logger
from logutil import logger
import subprocess
from lib_ui import set_toggle
import time
from pathlib import Path
from platform import system

PROJECT_PATH = Path.cwd()

"""
 This method is called to start a battery drain for specific DSN.
 Assumption: Device DSN is available via adb.
"""
def start_battery_drain(dsn):
    cmds = [["adb", "-s", dsn, "shell", "am", "start", "-n",
                "com.stdev293.batterywasterdemo/com.stdev293.batterywasterdemo.activities.BatteryWasterActivity"],
            ["adb", "-s", dsn, "shell", "am", "start", "-a",
                "android.media.action.VIDEO_CAMERA"],
            ["adb", "-s", dsn, "shell", "am", "start", "-a",
                "android.media.action.VIDEO_CAPTURE"]]

    cmds = [["adb", "-s", dsn, "shell", "am", "start", "-n",
             "com.stdev293.batterywasterdemo/com.stdev293.batterywasterdemo.activities.BatteryWasterActivity"]]

    for cmd in cmds:
        logger.info(cmd)
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )
            logger.debug(result.stdout)
            logger.debug(result.stderr)
        except subprocess.CalledProcessError as e:
            logger.debug(f"Command failed with return code {e.returncode}")
            logger.debug(f"stderr: {e.stderr}")

        except FileNotFoundError:
            logger.debug(f"Command not found: {cmd}")

        except Exception as e:
            logger.debug(f"Unexpected error: {e}")
        # test enabling UI to ON
        time.sleep(5)
        set_toggle(dsn, "Waste some energy", True)
        time.sleep(1)

def stop_battery_drain(dsn):
    set_toggle(dsn, "Waste some energy", False)
    cmds = [["adb", "-s", dsn, "shell", "am", "force-stop",
             "com.stdev293.batterywasterdemo"]]
    for cmd in cmds:
        logger.info(cmd)
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )
            logger.debug(result.stdout)
            logger.debug(result.stderr)
        except subprocess.CalledProcessError as e:
            logger.debug(f"Command failed with return code {e.returncode}")
            logger.debug(f"stderr: {e.stderr}")

        except FileNotFoundError:
            logger.debug(f"Command not found: {cmd}")

        except Exception as e:
            logger.debug(f"Unexpected error: {e}")


def pull_log_from_device(dsn, target_path, destination_path):
    pass