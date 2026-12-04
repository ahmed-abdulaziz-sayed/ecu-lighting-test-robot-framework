*** Settings ***
Documentation     Switch each lamp load on and off through IO control and check it by reading the status back.
Library           ../libraries/EcuLibrary.py
Test Setup        Switch To Extended Session
Test Teardown     Switch To Default Session
Test Tags         lamps    regression

*** Variables ***
@{LAMPS}          HB    LB    DRL    PL    TI    SRP    CL

*** Test Cases ***
All Lamps Start Off
    FOR    ${lamp}    IN    @{LAMPS}
        Lamp ${lamp} Should Be Off
    END

Each Lamp Can Be Switched On And Off
    [Tags]    smoke
    FOR    ${lamp}    IN    @{LAMPS}
        Force Lamp ${lamp} On
        Lamp ${lamp} Should Be On
        Force Lamp ${lamp} Off
        Lamp ${lamp} Should Be Off
    END

Forcing One Lamp Does Not Affect The Others
    Force Lamp HB On
    Lamp HB Should Be On
    FOR    ${lamp}    IN    LB    DRL    PL    TI    SRP    CL
        Lamp ${lamp} Should Be Off
    END

Returning Control Releases The Lamp
    Force Lamp DRL On
    Release Lamp DRL
    Lamp DRL Should Be Off

All Lamps On Together Then Released
    FOR    ${lamp}    IN    @{LAMPS}
        Force Lamp ${lamp} On
    END
    FOR    ${lamp}    IN    @{LAMPS}
        Lamp ${lamp} Should Be On
        Release Lamp ${lamp}
    END
    FOR    ${lamp}    IN    @{LAMPS}
        Lamp ${lamp} Should Be Off
    END

Leaving Extended Session Releases Forced Lamps
    Force Lamp TI On
    Switch To Default Session
    Lamp TI Should Be Off

Forcing A Lamp Off Overrides A Forced On
    Force Lamp HB On
    Lamp HB Should Be On
    Force Lamp HB Off
    Lamp HB Should Be Off

Forcing The Same State Twice Keeps The Lamp Stable
    Force Lamp SRP On
    Force Lamp SRP On
    Lamp SRP Should Be On

Releasing A Lamp That Was Never Forced Leaves It Off
    Release Lamp CL
    Lamp CL Should Be Off

A Lamp Keeps Its Forced State While Another Is Changed
    Force Lamp PL On
    Force Lamp TI On
    Lamp PL Should Be On
    Release Lamp TI
    Lamp PL Should Be On
