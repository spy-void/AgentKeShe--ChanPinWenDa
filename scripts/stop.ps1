$ErrorActionPreference='Stop'
$env:PSModulePath="$PSHOME\Modules;$env:PSModulePath"
Set-Location (Split-Path -Parent $PSScriptRoot)
foreach($name in 'api','model'){
    if(Test-Path "var/$name.pid"){
        $p=Get-Process -Id (Get-Content "var/$name.pid") -ErrorAction SilentlyContinue
        $exe=if($name -eq 'api'){'runtime/python.exe'}else{'vulkan/llama-server.exe'}
        if($p -and ($p.Path -eq (Resolve-Path $exe).Path)){Stop-Process -Id $p.Id; $p.WaitForExit(10000) | Out-Null}
    }
}
