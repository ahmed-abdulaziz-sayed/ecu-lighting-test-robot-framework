*** Settings ***
Documentation     Diagnostic services on the simulated lighting ECU:
...               0x22 read, 0x2E write, 0x2F IO control, 0x31 routine control, and negative responses.
Library           ../libraries/EcuLibrary.py
Test Teardown     Switch To Default Session
Test Tags         diagnostics    regression

*** Test Cases ***
Read Software Version (0x22)
    [Tags]    smoke
    ${version}=    Software Version
    Should Be Equal    ${version}    SIM-1.0.0

Read Unknown Identifier Is Rejected
    Send Request    22    99    99
    Last Response Should Be Negative With Code    31

Write DRL Level And Read It Back (0x2E)
    [Tags]    smoke
    Switch To Extended Session
    Write Drl Level    80
    ${level}=    Drl Level
    Should Be Equal As Integers    ${level}    80

Write Out Of Range Value Is Rejected
    Switch To Extended Session
    Send Request    2E    22    00    65
    Last Response Should Be Negative With Code    31

Write In Default Session Is Rejected
    Send Request    2E    22    00    10
    Last Response Should Be Negative With Code    7F

IO Control In Default Session Is Rejected (0x2F)
    Send Request    2F    30    01    03    01
    Last Response Should Be Negative With Code    7F

IO Control Positive Response Format
    Switch To Extended Session
    Send Request    2F    30    01    03    01
    Last Response Should Be    6F    30    01    03    01

IO Control With Invalid State Is Rejected
    Switch To Extended Session
    Send Request    2F    30    01    03    05
    Last Response Should Be Negative With Code    31

Lamp Self Test Passes (0x31)
    [Tags]    smoke
    Switch To Extended Session
    ${status}=    Start Lamp Self Test
    Should Be Equal As Integers    ${status}    0
    ${result}=    Lamp Self Test Result
    Should Be Equal As Integers    ${result}    0

Self Test Results Without A Run Are Rejected
    Switch To Extended Session
    Send Request    31    03    FF    00
    Last Response Should Be Negative With Code    22

Self Test Is Refused While A Lamp Is Forced
    Switch To Extended Session
    Force Lamp LB On
    Send Request    31    01    FF    00
    Last Response Should Be Negative With Code    22

Routine In Default Session Is Rejected
    Send Request    31    01    FF    00
    Last Response Should Be Negative With Code    7F

Unknown Service Is Rejected
    Send Request    85    01
    Last Response Should Be Negative With Code    11

Tester Present Is Acknowledged
    Send Tester Present
