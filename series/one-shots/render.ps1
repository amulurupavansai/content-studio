# Waits until no other Blender render has run for 10 minutes, renders one story, then finishes it. Running it again carries on where it stopped.
param([string]$Story, [int]$Last, [string]$Out)
Add-Type -Namespace W -Name P -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[W.P]::SetThreadExecutionState(2147483649) | Out-Null
$root = 'D:\Claude\one-shots'; $src = "$root\series\one-shots"; $fr = "$root\frames-$Story"; $state = "$root\$Story.state"
New-Item -ItemType Directory -Force $fr | Out-Null
$quiet = 0; while ($quiet -lt 10) { Set-Content $state "waiting $(Get-Date -Format s)"; if (Get-Process blender -ErrorAction SilentlyContinue) { $quiet = 0 } else { $quiet++ }; Start-Sleep 60 }
Set-Content $state "rendering $(Get-Date -Format s)"
$env:PATH = 'D:\Claude\tools\ffmpeg\ffmpeg-master-latest-win64-gpl\bin;' + $env:PATH
for ($try = 1; $try -le 5; $try++) {
    if ((Get-ChildItem $fr -Filter *.jpg | Where-Object { $_.Length -gt 20000 }).Count -ge $Last + 1) { break }
    Set-Content $state "rendering, try $try, $(Get-Date -Format s)"
    $p = Start-Process 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -ArgumentList '-b','--factory-startup','--python',"$src\$Story\$Story.py",'--',$fr,'0',"$Last",'1','20','100' -RedirectStandardOutput "$root\$Story.log" -RedirectStandardError "$root\$Story.err" -WindowStyle Hidden -PassThru
    $p.WaitForExit()
}
Set-Content $state "finishing $(Get-Date -Format s)"
& 'D:\Claude\tools\venv\Scripts\python.exe' "$src\finish.py" $Story $fr $Out *> "$root\$Story-finish.log"
Set-Content $state "exit $LASTEXITCODE $(Get-Date -Format s)"
