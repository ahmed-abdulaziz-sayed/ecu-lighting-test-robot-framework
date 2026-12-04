*** Settings ***
Documentation     Malformed requests and unsupported parameters on the simulated ECU.
...               Every case sends raw bytes and checks the negative response code (NRC).
Library           ../libraries/EcuLibrary.py
Test Teardown     Switch To Default Session
Test Tags         diagnostics    regression    negative

*** Test Cases ***
Empty Request Is Rejected
    Send Request
    Last Response Should Be    7F    00    13

Read Did Without An Identifier
    Send Request    22    00
    Last Response Should Be Negative With Code    13

Read Did With A Trailing Byte
    Send Request    22    21    00    00
    Last Response Should Be Negative With Code    13

Session Control With Unknown Subfunction
    Send Request    10    05
    Last Response Should Be Negative With Code    12

Session Control With Extra Byte
    Send Request    10    03    00
    Last Response Should Be Negative With Code    13

Tester Present With Unknown Subfunction
    Send Request    3E    01
    Last Response Should Be Negative With Code    12

Write To A Read Only Identifier
    Switch To Extended Session
    Send Request    2E    21    00    05
    Last Response Should Be Negative With Code    31

Write Without A Value
    Switch To Extended Session
    Send Request    2E    22    00
    Last Response Should Be Negative With Code    13

Write With A Trailing Byte
    Switch To Extended Session
    Send Request    2E    22    00    10    00
    Last Response Should Be Negative With Code    13

IO Control On An Unknown Identifier
    Switch To Extended Session
    Send Request    2F    40    00    03    01
    Last Response Should Be Negative With Code    31

IO Control With An Unsupported Option
    Switch To Extended Session
    Send Request    2F    30    01    01
    Last Response Should Be Negative With Code    31

IO Control Without A Control Option
    Switch To Extended Session
    Send Request    2F    30    01
    Last Response Should Be Negative With Code    13

IO Control Short Term Adjustment Without A State
    Switch To Extended Session
    Send Request    2F    30    01    03
    Last Response Should Be Negative With Code    13

Routine Control With An Unknown Subfunction
    Switch To Extended Session
    Send Request    31    04    FF    00
    Last Response Should Be Negative With Code    12

Routine Control With An Unknown Identifier
    Switch To Extended Session
    Send Request    31    01    12    34
    Last Response Should Be Negative With Code    31
