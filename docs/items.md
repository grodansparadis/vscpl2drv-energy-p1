# Measurement items

`items` is a list. Each item says which telegram line to look for and which event to send for it. A telegram line looks like this:

```
1-0:21.7.0(0000.424*kW)
```

* `1-0:21.7.0` is the OBIS code of the value, here active power taken from the grid on phase L1;
* `0000.424` is the value;
* `kW` is its unit.

For every line of a telegram (with a correct CRC) that starts with the `token` of an item, the driver multiplies the value by `factor`, looks up the unit in `units`, and sends an event.

```json
{
  "token": "1-0:21.7.0",
  "description": "Active power out L1",
  "vscp-class": 1040,
  "vscp-type": 14,
  "sensorindex": 8,
  "guid-lsb": 8,
  "zone": 0,
  "subzone": 0,
  "factor": 1000,
  "units": { "kW": 0 },
  "store": "active_effect_out_l1"
}
```

| Setting | Default | |
| --- | --- | --- |
| `token` | | The OBIS code at the start of the line, for example `1-0:1.8.0`. |
| `description` | `Undefined` | For you; the driver only logs it. |
| `vscp-class` | 1040 | The class of the event: 1040, CLASS2.MEASUREMENT_STR. See [the classes](#the-classes). |
| `vscp-type` | 0 | The type of the event, the kind of measurement: 13 energy, 14 power, 16 voltage, 5 current, 64 reactive power, 65 reactive energy. All types are in [CLASS1.MEASUREMENT](https://grodansparadis.github.io/vscp-doc-spec/#/./class1.measurement). |
| `sensorindex` | 0 | The sensor index in the event. |
| `zone`, `subzone` | 0 | The zone and subzone in the event. |
| `guid-lsb` | 0 | The least significant byte of the event's GUID; the other 15 bytes are the driver's `guid`. Gives each value a GUID of its own. |
| `factor` | 1 | The value from the meter is multiplied by this. For example 1000 to send kW as W. |
| `units` | | The units of the meter, each with the VSCP unit code to send. See [Units](#units). |
| `store` | | A name for the last value, used by [alarms](./alarms.md). |

## The classes

Use class **1040**, CLASS2.MEASUREMENT_STR. The value is sent as text, as the meter gives it (after `factor`), with the sensor index, zone and subzone in the event.

Other classes do not work in the current driver:

* **1060**, CLASS2.MEASUREMENT_FLOAT, sends no event: the driver logs "Failed to build level II string measurement event" for each value instead. A test in the code is the wrong way round.
* **10**, CLASS1.MEASUREMENT, and the other Level I measurement classes: the event is built but not sent.

## Units

`units` maps the unit text of the meter (between `*` and `)` in the line) to a VSCP unit code. The code depends on the type; the unit codes of each type are in [CLASS1.MEASUREMENT](https://grodansparadis.github.io/vscp-doc-spec/#/./class1.measurement).

| Meter unit | Type | VSCP unit | `factor` |
| --- | --- | --- | --- |
| `kWh` | 13, energy | 1, kWh | 1 |
| `kW` | 14, power | 0, W | 1000 |
| `kvarh` | 65, reactive energy | 0, kvarh | 1 |
| `kvar` | 64, reactive power | 0, var | 1000 |
| `V` | 16, voltage | 0, V | 1 |
| `A` | 5, current | 0, A | 1 |

A unit that is not in `units` gives unit code -1, which is not a valid unit. List every unit your meter uses.

## The OBIS codes of a DSMR meter

The codes used by electricity meters, as in the sample configuration:

| Token | Value |
| --- | --- |
| `1-0:1.8.0` | Active energy taken from the grid (kWh) |
| `1-0:2.8.0` | Active energy delivered to the grid (kWh) |
| `1-0:3.8.0` / `1-0:4.8.0` | Reactive energy out / in (kvarh) |
| `1-0:1.7.0` / `1-0:2.7.0` | Active power out / in (kW) |
| `1-0:3.7.0` / `1-0:4.7.0` | Reactive power out / in (kvar) |
| `1-0:21.7.0`, `41.7.0`, `61.7.0` | Active power out, L1, L2, L3 (kW) |
| `1-0:22.7.0`, `42.7.0`, `62.7.0` | Active power in, L1, L2, L3 (kW) |
| `1-0:23.7.0`, `43.7.0`, `63.7.0` | Reactive power out, L1, L2, L3 (kvar) |
| `1-0:24.7.0`, `44.7.0`, `64.7.0` | Reactive power in, L1, L2, L3 (kvar) |
| `1-0:32.7.0`, `52.7.0`, `72.7.0` | Voltage, L1, L2, L3 (V) |
| `1-0:31.7.0`, `51.7.0`, `71.7.0` | Current, L1, L2, L3 (A) |

Some meters send `1-0:1.8.1` and `1-0:1.8.2` (tariff 1 and 2) instead of `1-0:1.8.0`. Check what your meter sends with the [test program](./debug.md) or a terminal program.

## Limits

* The value is read from a fixed place in the line, the 12th character. That fits the electricity lines above, whose values are padded with zeros. Lines that start with a time stamp, such as the gas meter's `0-1:24.2.1(101209112500W)(12785.123*m3)`, are not read correctly.
* A token matches every line that starts with it. Write the whole code, `1-0:1.8.0` and not `1-0:1.8`.

[filename](./bottom-copyright.md ':include')
