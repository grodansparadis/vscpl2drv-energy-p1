# Alarms

**Warning:** alarms do not work as described in the design below in the current driver (26.12). See [How alarms work now](#how-alarms-work-now) before you use them.

An alarm watches the last value of a [measurement item](./items.md), by the item's `store` name, and sends an alarm event when the value passes a limit:

* an **on** alarm sends [CLASS1.ALARM, Alarm occurred](https://grodansparadis.github.io/vscp-doc-spec/#/./class1.alarm?id=type2) (type 2) when its condition is true;
* an **off** alarm sends [CLASS1.ALARM, Alarm reset](https://grodansparadis.github.io/vscp-doc-spec/#/./class1.alarm?id=type13) (type 13) when its condition is true.

The event has the GUID of the item (the driver's GUID with the item's `guid-lsb`) and three data bytes: the alarm byte, the zone and the subzone.

```json
"alarms": [
  {
    "type": "on",
    "variable": "current_l1",
    "op": ">",
    "value": 16.0,
    "one-shot": true,
    "alarm-byte": 1,
    "zone": 1,
    "subzone": 0
  }
]
```

| Setting | Default | |
| --- | --- | --- |
| `type` | | `on` or `off`. |
| `variable` | | The `store` name of an item. |
| `op` | `>` | `>` or `<`. Other operators are not read and leave `>`. |
| `value` | | The limit. Compared with the value after the item's `factor`. |
| `one-shot` | `false` | `true` sends the alarm once; `false` sends it for every telegram while the condition holds. |
| `alarm-byte` | 0 | Data byte 0 of the alarm event. |
| `zone`, `subzone` | 0 | Data bytes 1 and 2 of the alarm event. |

Each variable can have one on alarm and one off alarm. The configuration must have one `alarms` list; if the key is there twice, only the last list is used.

## How alarms work now

The current driver has these problems:

* **The comparison is the wrong way round.** An alarm with `">"` fires when the value is *below* the limit, and one with `"<"` when it is *above*. The example above sends its alarm while the current on L1 is below 16 A.
* **An off alarm is dropped when the same variable has an on alarm.** The driver logs "Doublet of OFF alarms detected" and keeps only the on alarm, so an on/off pair for one variable does not work.
* **An off alarm with `"<"` sends Alarm occurred** (type 2), not Alarm reset.
* **`one-shot` only works with `">"`**, and a one-shot alarm is never re-armed: after it is sent once, it is not sent again until the daemon restarts.

Until these are fixed, an alarm can be used like this: one on alarm per variable, with the operator swapped. To get an alarm while the current on L1 is above 16 A:

```json
{ "type": "on", "variable": "current_l1", "op": "<", "value": 16.0, "alarm-byte": 1, "zone": 1, "subzone": 0 }
```

It is sent for every telegram while the current is above the limit (`one-shot` has no effect with `"<"`).

[filename](./bottom-copyright.md ':include')
