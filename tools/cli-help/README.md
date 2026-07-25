# tools/cli-help

Raw `datasphere … --help` dumps (@sap/datasphere-cli 2026.14.0) and generator for Appendix A.

| File | Purpose |
|---|---|
| `*.txt` / `leaf__*.txt` | Raw help text |
| `Generate-AnhangA-Befehlsreferenz.ps1` | Writes `.cursor/skills/datasphere-cli/appendices/A-command-reference.md` |

```powershell
cd tools\cli-help
.\Generate-AnhangA-Befehlsreferenz.ps1
# Then set an English title/intro on the generated appendix if the script emits German headers.
```

CLI handbook: [`.cursor/skills/datasphere-cli/`](../../.cursor/skills/datasphere-cli/)
