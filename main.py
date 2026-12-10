import asyncio
import re

# The decky module is provided by Decky Loader at runtime.
import decky

BATTERY = "/org/freedesktop/UPower/devices/battery_BAT1"
_NUMBER = r"(\d+(?:\.\d+)?)"


def parse_upower(output: str) -> dict:
    """Pull the current and design full-charge energy (Wh) out of `upower -i`."""
    full = re.search(r"energy-full:\s+" + _NUMBER, output)
    design = re.search(r"energy-full-design:\s+" + _NUMBER, output)
    if not full or not design or float(design.group(1)) == 0:
        return {"error": "upower didn't report the battery's capacity"}
    return {
        "fullCharge": float(full.group(1)),
        "batterySize": float(design.group(1)),
    }


class Plugin:
    async def get_battery_info(self) -> dict:
        try:
            proc = await asyncio.create_subprocess_exec(
                "upower", "-i", BATTERY,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=10)
        except FileNotFoundError:
            decky.logger.error("upower is not installed")
            return {"error": "upower is not installed"}
        except asyncio.TimeoutError:
            decky.logger.error("upower timed out")
            return {"error": "upower timed out"}
        except Exception as e:
            decky.logger.error(f"Failed to run upower: {e}")
            return {"error": "couldn't run upower"}

        if proc.returncode != 0:
            decky.logger.error(f"upower failed: {stderr.decode(errors='replace').strip()}")
            return {"error": "upower failed"}

        return parse_upower(stdout.decode(errors="replace"))

    async def _main(self):
        decky.logger.info("DeckyBatteryHealth loaded")

    async def _unload(self):
        pass

    async def _uninstall(self):
        pass
