# C: protected apps (user order, 2026-12-18)

Rule: these apps and their data MUST stay on C: in every case. Do not move
them to D:/cloud/USB, do not replace them with junctions, do not delete them.

Verified on 2026-12-18: every path below exists on C: as a real directory
(no junction/reparse point). Sizes are from this check.

| App | C: path(s) | Size |
|---|---|---|
| DeepSeek Harness | `AppData\Local\Programs\DeepSeek Harness`, `AppData\Roaming\@deepseek-ai` | 1,077 MB + 19 MB |
| Xiaomi MiMo AI | `AppData\Local\Programs\Xiaomi MiMo AI`, `AppData\Roaming\Xiaomi MiMo AI`, `.mimocode` | 599 + 1,611 + 130 MB |
| ZCode | `AppData\Local\Programs\ZCode`, `AppData\Roaming\ZCode` | 901 + 39 MB |
| WorkBuddy AI | `AppData\Local\Programs\WorkBuddyAI`, `AppData\Roaming\WorkBuddy AI` | 1,363 MB |
| Antigravity | `AppData\Local\Programs\antigravity`, `AppData\Roaming\Antigravity` | 586 + 34 MB |
| Kimi Code | `AppData\Local\Programs\Kimi Code`, `AppData\Roaming\kimi-code-app` | 484 + 20 MB |
| CloudStoreX | `AppData\Local\Programs\CloudStoreX`, `AppData\Local\CloudStoreX` | 315 MB |
| OpenCode | `AppData\Local\Programs\ai.opencode.desktop`, `AppData\Roaming\ai.opencode.desktop` | 872 + 285 MB |
| Freebuff | `AppData\Local\Programs\@codebufffreebuff-desktop`, `AppData\Roaming\Freebuff` | 1,033 + 92 MB |
| Qoder | `AppData\Local\Programs\Qoder`, `AppData\Roaming\com.qoder.app.stable`, `.qoder` | 1,644 + 248 + 1,513 MB |
| Visual Studio Code | `AppData\Local\Programs\Microsoft VS Code` | 1,111 MB |
| Chrome | `C:\Program Files\Google\Chrome`, `AppData\Local\Google\Chrome` | 531 + 4,205 MB |
| YouTube (Chrome app, Profile 15) | Chrome path + Chrome Apps `YouTube.lnk` | uses Chrome on C: |

Machine-readable list: `brain/data/c_apps_protected.json`.

## Guards added
- `scripts/move_fc_oktimas_zip_to_cloud_2026-12-16.py`: skips any item/file
  under a protected path (`_is_protected`). ITEMS already had only OKTIMAS
  data dirs.
- `scripts/move_cold_to_usb_2026-12-10.py`: removed `qoder`, `mimocode`
  and `miomo` (Xiaomi MiMo AI Roaming) from ITEMS so they are never moved
  to USB with a junction.
- Mover `RUN_TAG` changed `r2` -> `r4` (a short r3 attempt was stopped) so a
  restarted run never overwrites the already verified `r2` cloud zips.
- Mover stages zips on D: (more free space), so C: is not filled by zips.
