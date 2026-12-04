*** Settings ***
Documentation     Session handling: default vs extended, tester present, and what a session change releases.
Library           ../libraries/EcuLibrary.py
Test Teardown     Switch To Default Session
Test Tags         diagnostics    regression

*** Test Cases ***
Entering Extended Session Is Confirmed
    Send Request    10    03
    Last Response Should Be    50    03    00    32    01    F4

Returning To The Default Session Is Confirmed
    Send Request    10    01
    Last Response Should Be    50    01    00    32    01    F4

Tester Present Is Accepted In The Default Session
    Send Tester Present
    Last Response Should Be    7E    00

Tester Present Is Accepted In The Extended Session
    Switch To Extended Session
    Send Tester Present
    Last Response Should Be    7E    00

Reading Works In Both Sessions
    ${version}=    Software Version
    Should Be Equal    ${version}    SIM-1.0.0
    Switch To Extended Session
    ${again}=    Software Version
    Should Be Equal    ${again}    SIM-1.0.0

DRL Level Keeps Its Value Across A Session Change
    Switch To Extended Session
    Write Drl Level    70
    Switch To Default Session
    ${level}=    Drl Level
    Should Be Equal As Integers    ${level}    70

Switching Session Releases Every Forced Lamp
    Switch To Extended Session
    FOR    ${lamp}    IN    HB    LB    DRL    PL    TI    SRP    CL
        Force Lamp ${lamp} On
    END
    Switch To Default Session
    FOR    ${lamp}    IN    HB    LB    DRL    PL    TI    SRP    CL
        Lamp ${lamp} Should Be Off
    END
