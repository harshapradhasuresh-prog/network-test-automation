# Network Test Automation Lab

A virtual network lab with automated behavior tests.

## Topology
Three Nokia SR Linux routers in a triangle (Containerlab).
OSPF provides router reachability; iBGP advertises host subnets.
h1 sits behind r1, h2 behind r3; h3-h5 connect to r2 in VLANs 10 and 20.

## Tests (Python + Robot Framework)
- OSPF neighbors and BGP sessions are up
- Routed hosts can communicate
- Same-VLAN hosts communicate; different VLANs are isolated
- Traffic recovers after the r1-r3 link fails

## Run
    sudo containerlab deploy -t lab.clab.yml
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    robot -d results tests/network.robot

## Results
- 10 baseline runs: 50/50 test executions passed
- Failover estimate: 0.9-1.0 s (0.1 s ping interval)
- Disabling h4's switch port failed the VLAN connectivity test; all 5 passed after restoring it

## CI
A Jenkins pipeline deploys the lab, runs the tests, archives the results and destroys the lab.

## Limitations
Virtual lab only; timings do not represent physical hardware.

## Credits
Built from a guided template with AI assistance; deployed and verified by me.
