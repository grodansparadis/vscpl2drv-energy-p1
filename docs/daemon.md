# Add the driver to a daemon

Both VSCP daemons load Level II drivers from the `level2` list of `drivers` in their JSON configuration file: `/etc/vscp/vscpd.json` for vscp-tcpip-daemon and `/etc/vscp/mqttvscpd.json` for vscp-mqtt-daemon. Restart the daemon after a change.

## vscp-tcpip-daemon

```json
"drivers": {
  "level2": [
    {
      "enable": true,
      "name": "energy-p1",
      "path-driver": "/var/lib/vscp/drivers/level2/libvscpl2drv-energy-p1.so",
      "path-config": "/etc/vscp/energyp1.json",
      "guid": "FF:FF:FF:FF:FF:FF:FF:F5:E1:00:00:00:00:00:00:00"
    }
  ]
}
```

The events go to the clients of the daemon, for example over its TCP/IP interface or to VSCP Works.

## vscp-mqtt-daemon

The entry is the same, plus an `mqtt` block for the driver's connection to the broker, in the same format as the daemon's own `mqtt` block. Here the events are published as JSON on `vscp/{{guid}}/{{class}}/{{type}}`:

```json
"drivers": {
  "level2": [
    {
      "enable": true,
      "name": "energy-p1",
      "path-driver": "/var/lib/vscp/drivers/level2/libvscpl2drv-energy-p1.so",
      "path-config": "/etc/vscp/energyp1.json",
      "guid": "FF:FF:FF:FF:FF:FF:FF:F5:E1:00:00:00:00:00:00:00",
      "mqtt": {
        "host": "localhost",
        "port": 1883,
        "user": "",
        "password": "",
        "clientid": "",
        "publish-format": "json",
        "bjsonmeasurementblock": true,
        "subscribe": [],
        "publish": [
          { "topic": "vscp/{{guid}}/{{class}}/{{type}}", "qos": 0, "retain": false, "format": "json" }
        ]
      }
    }
  ]
}
```

With `bjsonmeasurementblock` the JSON of each event has a `measurement` block with the value, unit, sensor index, zone and subzone, so a client does not need to decode the data bytes.

## The settings

| Setting | |
| --- | --- |
| `enable` | `true` to load the driver. |
| `name` | The name of the driver in the daemon's log and interfaces. |
| `path-driver` | The driver library. On Windows the `.dll`, on macOS the `.dylib`. |
| `path-config` | The driver's [configuration file](./configure.md). |
| `guid` | The GUID of the driver. Every driver needs its own. Leave the least significant byte zero: the driver puts the [`guid-lsb`](./items.md) of each measurement there, so each value can have its own GUID. Read more about [GUIDs](https://grodansparadis.github.io/vscp-doc-spec/#/./vscp_globally_unique_identifiers). |

## More than one meter

Add the driver once for each meter, each with its own `name`, `guid` and configuration file. All instances of the driver in one daemon share one log, with the `logging` settings of the instance opened last.

## One driver for both daemons

The driver exports only the VSCP Level II driver API (`VSCPOpen`, `VSCPClose`, `VSCPWrite`, `VSCPRead`, `VSCPGetVersion` and `VSCPGetVendorString`). Its logging (spdlog), JSON and VSCP helper code is its own and never mixed with the daemon's. So:

* the driver's `logging` settings never change the daemon's logging, and the daemon's never change the driver's;
* the same build of the driver works in either daemon;
* errors in the driver are logged and reported to the daemon as a failed open, read or write; they do not stop the daemon.

[filename](./bottom-copyright.md ':include')
