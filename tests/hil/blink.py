"""The LED toggles once a second: flash, boot, then time toggles on the console.

Timed by when each line reached the bench host (``console.matched_at``), not when ``expect()``
returned on the coordinator, so network delay between them doesn't count. The first toggle
after boot is skipped: right after a flash the probe's serial port may deliver the boot banner
and the first lines late, in one batch."""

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
    con = t.dut.console
    con.expect(r"LED state: (ON|OFF)", timeout="5s")  # the first toggle after boot
    con.expect(r"LED state: (ON|OFF)", timeout="5s")
    t0 = con.matched_at
    for _ in range(3):
        con.expect(r"LED state: (ON|OFF)", timeout="5s")
    t.measure("toggle_period", (con.matched_at - t0) / 3)


@phase(kind="teardown")
def power_off(t):
    t.dut.power.off()


test = test("blink", phases=[flash_and_boot, blinks, power_off])
