<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<!--
  Mac mini LaunchAgent template for unattended read-and-digest runs.
  1. Replace {{LABEL}}, {{WORKSPACE_DIR}}, {{CODEX_BIN}}, {{PYTHON_BIN}}, {{HOUR}}, {{MINUTE}}.
  2. Copy to: ~/Library/LaunchAgents/{{LABEL}}.plist
  3. Load only after human confirmation:
       launchctl load -w ~/Library/LaunchAgents/{{LABEL}}.plist
     Stop / remove:
       launchctl unload -w ~/Library/LaunchAgents/{{LABEL}}.plist
-->
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>{{LABEL}}</string>

  <key>WorkingDirectory</key>
  <string>{{WORKSPACE_DIR}}</string>

  <key>ProgramArguments</key>
  <array>
    <string>/bin/zsh</string>
    <string>-lc</string>
    <string>cd "{{WORKSPACE_DIR}}" &amp;&amp; "{{CODEX_BIN}}" exec --full-auto "按 规范/定时运行.md 执行每日整理，只读整理写本地，严禁对外发送，并在 资料索引/运行记录.md 追加一行" &amp;&amp; "{{PYTHON_BIN}}" scripts/build_dashboard.py --format both</string>
  </array>

  <key>StartCalendarInterval</key>
  <dict>
    <key>Hour</key>
    <integer>{{HOUR}}</integer>
    <key>Minute</key>
    <integer>{{MINUTE}}</integer>
  </dict>

  <key>StandardOutPath</key>
  <string>{{WORKSPACE_DIR}}/资料索引/launchd.out.log</string>
  <key>StandardErrorPath</key>
  <string>{{WORKSPACE_DIR}}/资料索引/launchd.err.log</string>

  <key>RunAtLoad</key>
  <false/>
</dict>
</plist>
