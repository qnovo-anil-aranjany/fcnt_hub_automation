import uiautomator2 as u2
from logutil import logger
import time


def find_switch(d, label_text):
    # 1. try right-side relation
    sw = d(text=label_text).right(classNameMatches=".*Switch.*")
    if sw is not None and sw.exists:
        return sw

    # 2. fallback: any switch (safer search)
    sw = d(classNameMatches=".*Switch.*")
    if sw is not None and sw.exists:
        return sw

    return None

def set_toggle(dsn, label_text, turn_on=True):
    d = u2.connect(dsn)
    time.sleep(2)

    label = d(text=label_text)
    if not label.exists:
        logger.debug(f"Label not found: {label_text} for {dsn}")
        return

    switch = find_switch(d, label_text)

    if switch is None or not switch.exists:
        logger.debug(f"Toggle option not found for: {label_text} for {dsn}")
        return

    current = switch.info.get("checked", False)

    logger.debug(f"{label_text}: current={current}, target={turn_on}")

    if current != turn_on:
        switch.click()
        logger.debug(f"Toggled: to {turn_on} for  {dsn}")
    else:
        logger.debug(f"Already {turn_on} for {dsn}")

def launcher_loaded(dsn):
    d = u2.connect(dsn)

    current_pkg = d.app_current()["package"]
    print(current_pkg)
    launcher_packages = {
        "com.fcnt.mobile_phone.arrowshome",
        "com.fujitsu.mobile_phone.fjhome_simple"
    }

    is_launcher = current_pkg in launcher_packages
    return is_launcher
