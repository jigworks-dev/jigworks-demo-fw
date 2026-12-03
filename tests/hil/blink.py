"""The LED toggles once a second: flash, boot, then time two toggles on the console."""

from jigworks import Measurement, measures, phase, test, units


@phase(kind="setup")
def flash_and_boot(t):
    t.dut.power.cycle()
    t.dut.flash(t.artifact)
    t.dut.console.expect(r"\*\*\* Booting Zephyr", timeout="10s")


@phase
@measures(
    Measurement("toggle_period")
    .with_unit(units.SECOND)
    .in_range(minimum="0.9s", maximum="1.1s")
)
def blinks(t):
    t.dut.console.expect(r"LED state: (ON|OFF)", timeout="5s")
    t0 = t.clock()
    t.dut.console.expect(r"LED state: (ON|OFF)", timeout="5s")
    t.measure("toggle_period", t.clock() - t0)


@phase(kind="teardown")
def power_off(t):
    t.dut.power.off()


test = test("blink", phases=[flash_and_boot, blinks, power_off])
