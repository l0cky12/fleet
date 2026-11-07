# CompTIA Security+ Port Study Reference

## Scope

High-yield study aid for CompTIA Security+ SY0-701/V7 topics. This is not an official exhaustive CompTIA port table. Verify the current exam version before testing.

## Core ports

| Port(s) | Full name | Transport | Study cue |
|---:|---|---|---|
| 20/21 | File Transfer Protocol (FTP) | TCP | 20 data, 21 control; cleartext |
| 22 | Secure Shell (SSH); Secure File Transfer Protocol (SFTP); Secure Copy Protocol (SCP) | TCP | Secure remote access/file transfer through SSH |
| 23 | Telnet | TCP | Cleartext remote terminal |
| 25 | Simple Mail Transfer Protocol (SMTP) | TCP | Server-to-server mail relay |
| 49 | Terminal Access Controller Access-Control System Plus (TACACS+) | TCP | AAA for network access |
| 53 | Domain Name System (DNS) | UDP/TCP | UDP queries; TCP zone transfers/large responses |
| 67/68 | Dynamic Host Configuration Protocol (DHCP) | UDP | 67 server, 68 client |
| 69 | Trivial File Transfer Protocol (TFTP) | UDP | No authentication or encryption |
| 80 | Hypertext Transfer Protocol (HTTP) | TCP | Cleartext web traffic |
| 88 | Kerberos | TCP/UDP | Authentication and ticketing |
| 110/995 | Post Office Protocol version 3 (POP3) / POP3 Secure (POP3S) | TCP | 110 cleartext, 995 TLS |
| 123 | Network Time Protocol (NTP) | UDP | Time synchronization |
| 143/993 | Internet Message Access Protocol (IMAP) / IMAP Secure (IMAPS) | TCP | 143 cleartext, 993 TLS |
| 161/162 | Simple Network Management Protocol (SNMP) / SNMP traps | UDP | 161 polling, 162 notifications |
| 389/636 | Lightweight Directory Access Protocol (LDAP) / LDAP over Secure Sockets Layer (LDAPS) | TCP | 389 cleartext, 636 TLS |
| 443 | Hypertext Transfer Protocol Secure (HTTPS) | TCP; UDP for QUIC/HTTP/3 | Secure web traffic |
| 445 | Server Message Block (SMB) | TCP | Modern Windows file/printer sharing |
| 514/6514 | Syslog / Syslog over TLS | UDP commonly / TCP | Traditional logging / encrypted logging |
| 587/465 | SMTP message submission / SMTP over implicit TLS | TCP | Authenticated client mail submission |
| 1433 | Microsoft SQL Server | TCP | Default database port |
| 1812/1813 | Remote Authentication Dial-In User Service (RADIUS) | UDP | 1812 authentication, 1813 accounting |
| 2049 | Network File System (NFS) | TCP/UDP | Network file sharing |
| 3306 | MySQL database | TCP | Default MySQL port |
| 3389 | Remote Desktop Protocol (RDP) | TCP/UDP | Windows remote desktop |
| 5432 | PostgreSQL database | TCP | Default PostgreSQL port |

## VPN, tunneling, and IPsec

| Number | Full name | Type | Study cue |
|---:|---|---|---|
| 500/UDP | Internet Key Exchange (IKE) / Internet Security Association and Key Management Protocol (ISAKMP) | UDP port | IPsec key exchange |
| 4500/UDP | IPsec Network Address Translation Traversal (NAT-T) | UDP port | IPsec through NAT |
| 1701/UDP | Layer 2 Tunneling Protocol (L2TP) | UDP port | Tunneling; pair with IPsec for encryption |
| 1723/TCP | Point-to-Point Tunneling Protocol (PPTP) | TCP port | Legacy, insecure VPN; also uses Generic Routing Encapsulation (GRE) protocol 47 |
| 47 | Generic Routing Encapsulation (GRE) | IP protocol number | Not TCP/UDP port 47 |
| 50 | Encapsulating Security Payload (ESP) | IP protocol number | Not TCP/UDP port 50 |
| 51 | Authentication Header (AH) | IP protocol number | Not TCP/UDP port 51 |
| 853/TCP | DNS over Transport Layer Security (DoT) | TCP port | Encrypted DNS |

## Additional useful ports

| Port(s) | Full name | Transport | Study cue |
|---:|---|---|---|
| 135 | Microsoft Remote Procedure Call (RPC) Endpoint Mapper | TCP/UDP | RPC service discovery |
| 137 | NetBIOS Name Service (NBNS) | UDP/TCP | Older name resolution |
| 138 | NetBIOS Datagram Service (NBDS) | UDP | Older datagram service |
| 139 | NetBIOS Session Service (NBSS) | TCP | Older SMB transport |
| 1434 | Microsoft SQL Server Browser | UDP | Locates named SQL Server instances |
| 1521 | Oracle Database listener | TCP | Common Oracle listener port |
| 3268/3269 | Active Directory Global Catalog / Global Catalog over TLS | TCP | 3268 standard, 3269 encrypted |
| 5060/5061 | Session Initiation Protocol (SIP) / SIP over TLS | TCP/UDP / TCP | Voice-over-IP signaling |
| 5900 | Virtual Network Computing (VNC) | TCP | Remote graphical administration |
| 6000 | X Window System display 0 | TCP | X11; later displays often 6001+ |

## Verification and use

- Cross-check registered assignments with the IANA Service Name and Port Number Registry: https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml
- Check current Security+ exam status at CompTIA: https://www.comptia.org/en-us/certifications/security/
- Expand abbreviations on first use in learner-facing answers.
- Separate transport ports from IP protocol numbers.
- State that services can be configured on nondefault ports; a port convention alone does not prove encryption or application identity.
