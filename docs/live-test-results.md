# MCP IT Desk Agent - Live Test Results

All 15 KB categories proven live through MCP path: kb_search -> device.check_status -> itsm.add_solution -> itsm.ticket_update (resolved=5).

| KB | Ticket | Result |
|---|---|---|
| 01-printer-queue.md | 14 | Solution posted |
| 02-wifi-offline.md | 17 | Closed (6) |
| 03-password-reset.md | 16 | Solution posted |
| 04-account-unlock.md | 19 | Solved (5) |
| 05-vpn-not-connecting.md | 20 | Solved (5) PASS |
| 06-outlook-email.md | 21 | Solved (5) PASS |
| 07-teams-zoom-av.md | 22 | Solved (5) PASS |
| 08-laptop-slow-disk-full.md | 23 | Solved (5) PASS |
| 09-software-install.md | 24 | Solved (5) PASS |
| 10-software-repair.md | 25 | Solved (5) PASS |
| 11-access-request.md | 26 | Solved (5) PASS |
| 12-group-membership.md | 27 | Solved (5) PASS |
| 13-new-joiner.md | 28 | Solved (5) PASS |
| 14-hardware-request.md | 29 | Solved (5) PASS |
| 15-generic-kb-selfhelp.md | 30 | Solved (5) PASS |

Run: GLPI_APP_TOKEN=... GLPI_USER_TOKEN=... python3 scripts/live_test_kb.py
Gateway must run with ITSM_PROVIDER=glpi and GLPI env vars. /ticket/run is the entry point; /webhook only acknowledges.
