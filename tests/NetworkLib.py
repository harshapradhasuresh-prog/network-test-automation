import re
import subprocess
import time

LAB = "clab-netlab"


def _exec(node, args, stdin=None):
    cmd = ["docker", "exec", "-i", f"{LAB}-{node}"] + args
    return subprocess.run(cmd, input=stdin, text=True, capture_output=True, timeout=90)


def count_rows(text, state):
    return sum(1 for line in text.splitlines()
               if line.startswith("|") and re.search(rf"\b{state}\b", line, re.I))


def ospf_full_neighbors(node):
    out = _exec(node, ["sr_cli", "show network-instance default protocols ospf neighbor"])
    return count_rows(out.stdout, "full")


def bgp_established_peers(node):
    out = _exec(node, ["sr_cli", "show network-instance default protocols bgp neighbor"])
    return count_rows(out.stdout, "established")


def ping_should_succeed(host, ip):
    result = _exec(host, ["ping", "-c", "3", "-W", "1", ip])
    if result.returncode != 0:
        raise AssertionError(f"{host} cannot reach {ip}")


def ping_should_fail(host, ip):
    result = _exec(host, ["ping", "-c", "3", "-W", "1", ip])
    if result.returncode != 1:
        raise AssertionError(f"Expected no reply from {ip}, exit code {result.returncode}")


def set_interface(node, interface, state):
    commands = f"enter candidate\nset / interface {interface} admin-state {state}\ncommit now\n"
    result = _exec(node, ["sr_cli"], stdin=commands)
    if result.returncode != 0:
        raise AssertionError(result.stderr)


def measure_failover(node, interface, host, ip):
    ping = subprocess.Popen(
        ["docker", "exec", f"{LAB}-{host}", "ping", "-i", "0.1", "-c", "600", ip],
        stdout=subprocess.PIPE, text=True)
    time.sleep(5)
    set_interface(node, interface, "disable")
    out, _ = ping.communicate(timeout=120)
    match = re.search(r"(\d+) packets transmitted, (\d+) (?:packets )?received", out)
    sent, received = int(match.group(1)), int(match.group(2))
    return round((sent - received) * 0.1, 1)
