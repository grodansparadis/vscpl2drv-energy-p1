# Alarms

An alarm watches the last value of a [measurement item](./items.md), by the item's `store` name, and sends an alarm event when a condition on the value is true:

* an **on** alarm sends [CLASS1.ALARM, Alarm occurred](https://grodansparadis.github.io/vscp-doc-spec/#/./class1.alarm?id=type2) (type 2);
* an **off** alarm sends [CLASS1.ALARM, Alarm reset](https://grodansparadis.github.io/vscp-doc-spec/#/./class1.alarm?id=type13) (type 13).

The event has the GUID of the item (the driver's GUID with the item's `guid-lsb`) and three data bytes: the alarm byte, the zone and the subzone of the alarm.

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
  },
  {
    "type": "off",
    "variable": "current_l1",
    "op": "<",
    "value": 15.0,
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
| `op` | | `>`, `<`, `>=`, `<=`, `==` or `!=`. The condition is *value op limit*: `">"` is true when the value is above the limit. An alarm with another operator is ignored, and the driver logs an error. |
| `value` | | The limit. Compared with the value after the item's `factor`. |
| `one-shot` | `false` | See below. |
| `alarm-byte` | 0 | Data byte 0 of the alarm event. |
| `zone`, `subzone` | 0 | Data bytes 1 and 2 of the alarm event. |

Each variable can have one on alarm and one off alarm; a second one of the same type is ignored with a warning.

## An on and an off alarm for the same variable

They work as a pair, with the off condition as the end of the alarm. Above, the alarm starts when the current on L1 goes above 16 A, and is reset when it goes below 15 A; the gap between the limits keeps a value that hovers around one limit from switching the alarm on and off.

* While the on condition is true, Alarm occurred is sent for every telegram, or with `one-shot` only once.
* When the off condition becomes true after an alarm, Alarm reset is sent once, and the alarm can start again.

## An alarm alone

* **on** alone: Alarm occurred is sent while the condition is true, for every telegram. With `one-shot` it is sent once, and again only after the condition has been false.
* **off** alone: the same, with Alarm reset.

## Example

The values on L1 in six telegrams, with the pair above:

| Telegram | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Current L1 (A) | 10 | 17 | 18 | 16.5 | 14 | 17 |
| Sent | | Alarm occurred | | | Alarm reset | Alarm occurred |

[filename](./bottom-copyright.md ':include')
