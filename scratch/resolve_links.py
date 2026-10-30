import subprocess

ps_script = """
$sh = New-Object -ComObject WScript.Shell
Get-ChildItem "$env:APPDATA\\Microsoft\\Windows\\Recent\\*.lnk" | ForEach-Object {
    try {
        $target = $sh.CreateShortcut($_.FullName).TargetPath
        if ($_.Name -like "*verif*" -or $_.Name -like "*Saim*") {
            Write-Output "$($_.Name) -> $target"
        }
    } catch {}
}
"""

res = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True)
print(res.stdout)
