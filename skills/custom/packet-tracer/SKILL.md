---
description: "Packet Tracer: power, L3 routing, naming, VLAN shapes."
name: packet-tracer
version: 1.0
author: hermes
license: MIT
metadata:
  hermes:
    tags: [packet-tracer, ccna, cisco, networking, lab]
    related_skills: [visual-study-guide, teach]
---

# Packet Tracer labs

## When to Use

Use when the user is building, operating, or troubleshooting Cisco Packet Tracer labs. Triggers: questions about device power, physical view, CLI setup, L2/L3 switching, switch naming conventions, VLAN diagram annotations, shape drawing, cable selection, or any "how do I X in Packet Tracer" form.

## Power and physical view

- Devices in Packet Tracer start powered on by default. Before hunting for the power button, check the CLI tab.
- If the device is off: open the **Physical** tab, click the power supply module's small circle (left edge of the AC-POWER-SUPPLY module). A green-filled circle means it's on.
- Clicking elsewhere on the module body just selects the module (blue square highlight). Click precisely on the circle.

## Layer 3 switching

- Enable routing on a switch: `configure terminal` then `ip routing`.
- Create SVIs: `interface vlan <id>`, `ip address <addr> <mask>`, `no shutdown`.
- For a routed port to a router: `no switchport` on the interface, then assign an IP.

## Router-on-a-stick (ROAS)

- Subinterfaces require `encapsulation dot1Q <vlan-id>` before `ip address`. Configuring the IP first produces "% Configuring IP routing on a LAN subinterface is only allowed if that subinterface is already configured as part of an IEEE 802.10, IEEE 802.1Q, or ISL VLAN."
- Subinterface numbers are arbitrary but should match the VLAN ID by convention (g0/0.50 = VLAN 50).
- The physical interface must be `no shutdown` -- subinterfaces inherit its state.
- Do not assign an IP to the physical interface when using subinterfaces.

## DHCP relay across VLANs

When a DHCP server is on one VLAN and clients on another:

- Add `ip helper-address <server-ip>` on each subinterface that faces client VLANs. The server's own VLAN subinterface needs no helper.
- The router picks a DHCP pool by matching the client's (relayed) subnet to the pool's `network` statement. A pool network mismatch causes silent discard.
- If the relay targets a server with a static IP that is unreachable, DHCP fails with "DHCP request failed" regardless of how the pools are set up.

### Troubleshooting DHCP failures

1. **Ping the server from the router** -- if it fails, trace the path before debugging DHCP pools or relay.
2. **Check VLANs exist on the switch** -- `show vlan brief` on the switch, not the router. Routers show only default VLANs.
3. **Check trunk VLAN active status** -- `show interfaces trunk`. A VLAN listed "allowed" but not "active in management domain" means it doesn't exist on the switch yet.
4. **Check the server's access port** -- must be in the correct VLAN (access mode).
5. **Verify helper-address** -- `show running-config interface g0/0.X` (or full `show run` since PT may reject the subinterface form). Each client-facing subinterface must have `ip helper-address <server-ip>`.
6. **PT ordering bug** -- if everything checks out, toggle the PC's IP config from DHCP to Static and back to DHCP, or delete/replace the PC. PT sometimes caches a failed DHCP state.

## Naming conventions

- Layer 2 access switches: `SW1`, `SW2`, etc.
- Layer 3/distribution switches: continue the numbering (`SW3`, `SW4`) or use a tier prefix (`DS1`, `DS2`). Pick one and stay consistent.
- Rename in **Config** tab (Display Name + Hostname) or CLI: `hostname <name>`.

## Diagram annotations

- **Draw shapes**: top toolbar > Draw shapes > Rectangle. Drag around a group of devices.
- **Fill/transparent**: In the color dialog that appears after drawing, two radio buttons control fill. **No Fill** = transparent (outline only). **Fill Color** = solid opaque fill. Pick a color per VLAN (yellow for Sales, green for Engineering, etc.) to distinguish groups.
- **Text labels**: Use the **Note** tool ("a" icon in toolbar). Click above a box, type the label (e.g. `VLAN30: Sales / 10.0.0.128/26`).
- Double-click an existing shape or note to edit it.

## General workflow

- When the user asks "how do I X in Packet Tracer", answer with the concrete toolbar path (icon description + toolbar location) and any dialog options they'll need. PT dialogs are not intuitive -- assume they will see color dialogs, radio buttons, and sliders and may not know which option does what.
- The Note tool creates text boxes. Shape tool creates rectangles/ellipses. These are separate toolbar icons.
- For VLAN segmentation diagrams, one box per VLAN in a distinct fill color, with a note above each naming the VLAN and subnet.

## Coaching approach

- When the user asks "why is this command wrong" or similar CLI troubleshooting, use Socratic questions to guide them to the answer. They want to figure it out themselves, not be told the answer.
- Keep the questions plain and direct, not jargon-heavy. If the questions require too much technical vocabulary to decode, simplify them. The user will ask for complexity when they need it, not before.
- Sequence questions from concrete (binary math, mask boundaries) toward the abstract rule (subnet-zero, network-vs-host address). Don't skip steps.

## Pitfalls

- The power button and module body look similar in the Physical tab. A blue highlight on the module means it was selected, not powered on. Click the tiny circle specifically.
- The "No Fill" / "Fill Color" radio buttons in the shape color dialog are the only transparency option. There is no alpha slider. Users who want a faint fill may need to pick a very light color instead.
- Devices added from the end-devices category (PC/Server) auto-assign IPs via DHCP in simulation mode, which can confuse static-addressing labs. Set static IPs manually from the **Desktop > IP Configuration** tab.
- When connecting devices, Packet Tracer defaults to the wrong cable type. Always use **Connections** and pick the specific cable (Copper Straight-Through, Cross-Over, Serial DCE/DTE, Fiber).
- Packet Tracer's 3560 (and some other switch images) default to `no ip subnet-zero`. Configuring an SVI address on the zero subnet with a non-octet-boundary mask (e.g. `ip address 10.1.0.0 255.255.254.0`) rejects with 'Bad mask' because PT's IOS image forbids subnet-zero. Fix: `ip subnet-zero` in global config before configuring the SVI.
- `show vlan brief` on a **router** shows only the default VLANs (1, 1002-1005). Always run VLAN-related show commands on the switch, not the router.
- A trunk can carry a VLAN only if it exists on the switch. `show interfaces trunk` shows which VLANs are "allowed on trunk" vs "active in management domain" -- if a VLAN is allowed but not active, create it with `vlan <id>` in global config on the switch first.
- On L3 switches, the VLAN database is shared between switch and SVI. If an SVI goes down (down/down), it usually means the VLAN does not exist in the switch's database or the trunk is not carrying it.
