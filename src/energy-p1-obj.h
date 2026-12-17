// energy-p1-obj.h: 
//
// This program is free software; you can redistribute it and/or
// modify it under the terms of the GNU General Public License
// as published by the Free Software Foundation; either version
// 2 of the License, or (at your option) any later version.
//
// This file is part of the VSCP (http://www.vscp.org)
//
// Copyright (C) 2000-2026 Ake Hedman and contributors,
// the VSCP Project, <akhe@vscp.org>
//
// This file is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
// GNU General Public License for more details.
//
// You should have received a copy of the GNU General Public License
// along with this file see the file COPYING.  If not, write to
// the Free Software Foundation, 59 Temple Place - Suite 330,
// Boston, MA 02111-1307, USA.
//

#if !defined(VSCPENERGYP1_H__202105112227__INCLUDED_)
#define VSCPENERGYP1_H__202105112227__INCLUDED_

#define _POSIX

#ifdef WIN32
#include "StdAfx.h"
#endif

#include <atomic>
#include <list>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include <pthread.h>
#include <semaphore.h>
#include <stdio.h>
#include <string.h>
#if WIN32
#else
#include <syslog.h>
#include <unistd.h>
#endif
#include <time.h>

#include <canal.h>
#include <canal-macro.h>
#include <dllist.h>
#include <guid.h>
#include <vscp.h>

#include "alarm.h"
#include "p1item.h"

#include <nlohmann/json.hpp>  // Needs C++11  -std=c++11

#include "spdlog/spdlog.h"
#include "spdlog/sinks/rotating_file_sink.h"

// https://github.com/nlohmann/json
using json = nlohmann::json;

const uint16_t MAX_ITEMS_IN_QUEUE = 32000;

#define DRIVER_COPYRIGHT "Copyright © 2000-2024 Ake Hedman, the VSCP Project, https://www.vscp.org"

// Seconds before trying to reconnect to a broken connection
#define VSCP_ENERGYP1_DEFAULT_RECONNECT_TIME 30

#define VSCP_ENERGYP1_SYSLOG_DRIVER_ID "[vscpl2drv-energyp1] "
#define VSCP_LEVEL2_DLL_LOGGER_OBJ_MUTEX                                       \
    "___VSCP__DLL_L2TCPIPLINK_OBJ_MUTEX____"
#define VSCP_ENERGYP1_LIST_MAX_MSG 2048

// Module Local HLO op's
#define HLO_OP_LOCAL_CONNECT      HLO_OP_USER_DEFINED + 0
#define HLO_OP_LOCAL_DISCONNECT   HLO_OP_USER_DEFINED + 1

// Forward declarations
class CHLO;


typedef enum class eSerialState : uint8_t {
    SERIAL_STATE_IDLE = 0,
    SERIAL_STATE_START_MARKER,  // Wait for start marker
  SERIAL_STATE_DATA,          // Wait for data until end marker
  SERIAL_STATE_CRC,           // Wait for CRC characters after end marker
    SERIAL_STATE_END_MARKER,    // Wait for end marker
    SERIAL_STATE_FRAME_COMPLETE // crc has been received and frame is complete
} eSerialState;
class CEnergyP1
{
  public:
    struct WorkerMeasurement {
      size_t frame;
      std::string name;
      double value;
    };

    /// Constructor
    CEnergyP1();

    /// Destructor
    virtual ~CEnergyP1();

    /*!
        Open
        @return True on success.
     */
    bool open(std::string& path, const uint8_t* pguid);

    /*!
        Flush and close the log file
     */
    void close(void);

    /*!
      Parse HLO object
    */
    bool parseHLO(uint16_t size, uint8_t* inbuf, CHLO* phlo);

    /*!
      Handle high level object
    */
    bool handleHLO(vscpEvent* pEvent);

    /*!
      Load configuration if allowed to do so
      @param path Oath to configuration file
      @return True on success, false on failure.
    */
    bool doLoadConfig(std::string& path, bool configureLogging = true);

    /*!
      Save configuration if allowed to do so
    */
    bool doSaveConfig(void);

    bool readVariable(vscpEventEx& ex, const json& json_req);

    bool writeVariable(vscpEventEx& ex, const json& json_req);

    bool deleteVariable(vscpEventEx& ex, const json& json_req);

    bool stop(void);

    bool start(void);

    bool restart(void);  

    bool startWorkerThread(const std::string &inputPath = std::string());

    bool waitWorkerThread(void);

    bool stopWorkerThread(void);

    /*!
        Put event on receive queue and signal
        that a new event is available

        @param ex Event to send
        @return true on success, false on failure
    */
    bool eventExToReceiveQueue(vscpEventEx& ex);

    /*!
      Put an event in the receive queue (to the daemon)
      @param ex Event to send
      @return true on success
    */
    bool queueEventEx(vscpEventEx &ex);

    /*!
      Build and send the measurement event of an item
      @param pItem The item
      @param value The value (factor applied)
      @param unit VSCP unit code
      @return true on success
    */
    bool sendMeasurement(CP1Item *pItem, double value, uint8_t unit);

    /*!
      Send a CLASS1.ALARM event for an alarm
      @param pItem The item the alarm watches (gives the GUID)
      @param pAlarm The alarm (alarm byte, zone, subzone)
      @param vscp_type VSCP_TYPE_ALARM_ALARM or VSCP_TYPE_ALARM_RESET
      @return true on success
    */
    bool sendAlarm(CP1Item *pItem, CAlarm *pAlarm, uint16_t vscp_type);

    /*!
      Check the alarms of an item's variable against a new value
      @param pItem The item
      @param value The new value
    */
    void checkAlarms(CP1Item *pItem, double value);

    /*!
      Add event to send queue
     */
    bool addEvent2SendQueue(const vscpEvent* pEvent);

    /*!
      Add event to receive queue
    */
    bool addEvent2ReceiveQueue(const vscpEvent* pEvent);

    // Send event to host
    bool sendEvent(vscpEvent *pEvent);

    /*!
      Read encryption key
      @param path Path to file holding encryption key.
      @return True if read OK.
    */
    bool readEncryptionKey(const std::string& path);

    /*!
      Parse and send measurement events
      @param strbuf String row to handel
      @return true on success, false on frailure
    */
    bool doWork(std::string& strbuf);

  public:

    /// Parsed Config file
    json m_j_config;

    // ------------------------------------------------------------------------

    // * * * Configuration    

    /// Path to configuration file
    std::string m_path;

    /*! 
      True if config is remote writable
    */
    bool m_bWriteEnable;

    /*!
      True to enable debug mode
    */
    bool m_bDebug;
    
    /*! 
      Serial device
    */
    std::string m_serialDevice;

    /*! 
      Serial baudrate
    */
    std::string m_serialBaudrate;

    /*! 
      Serial parity
    */
    std::string m_serialParity;

    /*! 
      Serial number of data bits
    */
    std::string m_serialCountDataBits;

    /*! 
      Serial number of stopbits
    */
    uint8_t m_serialCountStopbits;

    /*! 
      Enable hardware flow control
    */
    bool m_bSerialHwFlowCtrl;

    /*! 
      Enable software flow control
    */
    bool m_bSerialSwFlowCtrl;

    /*!
      Enable DTR on start, disable on close.
    */
    bool m_bDtrOnStart;


    /////////////////////////////////////////////////////////
    //                      Logging
    /////////////////////////////////////////////////////////
    
    bool m_bConsoleLogEnable;                     // True to enable logging
    spdlog::level::level_enum m_consoleLogLevel;  // log level
    std::string m_consoleLogPattern;              // log file pattern

    bool m_bFileLogEnable;                        // True to enable logging
    spdlog::level::level_enum m_fileLogLevel;     // log level
    std::string m_fileLogPattern;                 // log file pattern
    std::string m_path_to_log_file;               // Path to logfile      
    uint32_t m_max_log_size;                      // Max size for logfile before rotating occurs 
    uint16_t m_max_log_files;                     // Max log files to keep

    // ------------------------------------------------------------------------

    /// Run flag (set by close() and read by the worker thread)
    std::atomic<bool> m_bQuit;

    /// True while the serial worker thread can be joined
    bool m_bWorkerThreadRunning;

    /// Optional captured telegram file used instead of the serial port
    std::string m_workerInputPath;

    /// Measurements parsed by the worker from a captured input file
    std::vector<WorkerMeasurement> m_workerMeasurements;

    /// Number of complete telegrams seen by the worker
    size_t m_workerFrameCount;

    /// Number of telegrams rejected because of a CRC error
    size_t m_workerCrcErrorCount;

    /// Details for each CRC failure encountered in captured input
    std::vector<std::string> m_workerCrcFailures;

    /// Our GUID
    cguid m_guid;

    /// Filter for receive
    vscpEventFilter m_rxfilter;

    /// Filter for transmitt
    vscpEventFilter m_txfilter;

    // The default random encryption key
    uint8_t m_vscp_key[32] = {
        0x2d, 0xbb, 0x07, 0x9a, 0x38, 0x98, 0x5a, 0xf0, 0x0e, 0xbe, 0xef, 0xe2, 0x2f, 0x9f, 0xfa, 0x0e,
        0x7f, 0x72, 0xdf, 0x06, 0xeb, 0xe4, 0x45, 0x63, 0xed, 0xf4, 0xa1, 0x07, 0x3c, 0xab, 0xc7, 0xd4
    };

    /*!
      List with P1 measurement item defines
    */
    std::deque<CP1Item *> m_listItems;

    /*!
      Map with last measurement value
    */
   std::map<std::string, double> m_lastValue;

   /*!
     Items whose unit was not found in "units" (warned once each)
   */
   std::set<std::string> m_unitWarned;

   /*!
      Map with set alarm definitions
    */
   std::map<std::string, CAlarm *> m_mapAlarmOn;

   /*!
      Map with reset alarm definitions
    */
   std::map<std::string, CAlarm *> m_mapAlarmOff;
 
    // ------------------------------------------------------------------------

    /// Send queue (Send to device)
    std::list<vscpEvent*> m_sendList;

    /// Receive queue (Send event to host)
    std::list<vscpEvent*> m_receiveList;

    // Maximum number of events in the outgoing queue
    uint16_t m_maxItemsInClientReceiveQueue;

    /*!
        Event object to indicate that there is an event in the output queue
     */
  #ifdef WIN32
    HANDLE m_semSendQueue;
  #else
    sem_t m_semSendQueue;
  #endif

    /*!
      Event object to indicate that there is an event in the input queue
    */
  #ifdef WIN32
    HANDLE m_semReceiveQueue;
  #else
    sem_t m_semReceiveQueue;
  #endif

    /// Mutex to protect the output queue
    pthread_mutex_t m_mutexSendQueue;

    /// Mutex to protet the input queue
    pthread_mutex_t m_mutexReceiveQueue;

    /*!
      Serial worker thread
    */
    pthread_t m_workerThread;
};

#endif  // !defined(VSCPENERGYP1_H__202105112227__INCLUDED_)
