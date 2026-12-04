*** Settings ***
Documentation     Data-driven cases. Each table row is one test, built from a template keyword.
Library           String
Library           ../libraries/EcuLibrary.py
Test Teardown     Switch To Default Session

*** Test Cases ***
Lamp Can Be Forced On And Off    [Template]    Lamp Round Trip
    [Tags]    lamps    regression
    HB
    LB
    DRL
    PL
    TI
    SRP
    CL

DRL Level Accepts Valid Value    [Template]    DRL Level Round Trip
    [Tags]    diagnostics    regression    positive
    0
    50
    100

DRL Level Rejects Invalid Value    [Template]    DRL Write Is Rejected
    [Tags]    diagnostics    regression    negative
    65    # 101
    C8    # 200
    FF    # 255

Service Is Refused In Default Session    [Template]    Request Is Refused In Default Session
    [Tags]    diagnostics    regression    negative
    2E 22 00 0A      # write data by identifier
    2F 30 01 03 01   # IO control
    31 01 FF 00      # routine control

DRL Level Boundary Values Are Accepted    [Template]    DRL Level Round Trip
    [Tags]    diagnostics    regression    positive
    1
    99

Lamp Status Identifier Reports The Forced State    [Template]    Forced Lamp Reports On Via Status Did
    [Tags]    lamps    diagnostics    regression    positive
    HB     0x2001
    LB     0x2002
    DRL    0x2003
    PL     0x2004
    TI     0x2005
    SRP    0x2006
    CL     0x2007

*** Keywords ***
Forced Lamp Reports On Via Status Did
    [Arguments]    ${lamp}    ${status_did}
    Switch To Extended Session
    Force Lamp ${lamp} On
    ${data}=    Read Did    ${status_did}
    Should Be Equal As Integers    ${data}[0]    1

Lamp Round Trip
    [Arguments]    ${lamp}
    Switch To Extended Session
    Force Lamp ${lamp} On
    Lamp ${lamp} Should Be On
    Force Lamp ${lamp} Off
    Lamp ${lamp} Should Be Off

DRL Level Round Trip
    [Arguments]    ${level}
    Switch To Extended Session
    Write Drl Level    ${level}
    ${read}=    Drl Level
    Should Be Equal As Integers    ${read}    ${level}

DRL Write Is Rejected
    [Arguments]    ${value_hex}
    Switch To Extended Session
    Send Request    2E    22    00    ${value_hex}
    Last Response Should Be Negative With Code    31

Request Is Refused In Default Session
    [Arguments]    ${request}
    @{bytes}=    Split String    ${request}
    Send Request    @{bytes}
    Last Response Should Be Negative With Code    7F
