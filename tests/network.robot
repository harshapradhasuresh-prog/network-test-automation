*** Settings ***
Library        NetworkLib.py
Suite Setup    Wait Until Keyword Succeeds    3 min    5 s    Protocols Should Be Up

*** Variables ***
${MAX_OUTAGE}    2

*** Test Cases ***
Protocols Are Up
    Protocols Should Be Up

Routed Hosts Communicate
    Wait Until Keyword Succeeds    60 s    5 s    Ping Should Succeed    h1    10.3.3.10

Same VLAN Communicates
    Wait Until Keyword Succeeds    60 s    5 s    Ping Should Succeed    h3    10.20.0.4

Different VLAN Is Isolated
    Ping Should Fail    h3    10.20.0.5

Traffic Recovers After Link Failure
    ${outage}=    Measure Failover    r1    ethernet-1/3    h1    10.3.3.10
    Log To Console    Outage seconds: ${outage}
    Should Be True    ${outage} < ${MAX_OUTAGE}
    Wait Until Keyword Succeeds    60 s    5 s    Ping Should Succeed    h1    10.3.3.10
    [Teardown]    Set Interface    r1    ethernet-1/3    enable

*** Keywords ***
Protocols Should Be Up
    FOR    ${node}    IN    r1    r2    r3
        ${ospf}=    Ospf Full Neighbors    ${node}
        Should Be Equal As Integers    ${ospf}    2
        ${bgp}=    Bgp Established Peers    ${node}
        Should Be Equal As Integers    ${bgp}    2
    END
