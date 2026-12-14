$ErrorActionPreference='Stop'
$env:PSModulePath="$PSHOME\Modules;$env:PSModulePath"
Set-Location (Split-Path -Parent $PSScriptRoot)
New-Item -ItemType Directory -Force var | Out-Null
$config=Get-Content -Raw -Encoding UTF8 config/settings.json | ConvertFrom-Json
foreach($file in @('runtime/python.exe','vulkan/llama-server.exe',$config.model_file,'models/bge.onnx','models/tokenizer.json','data/manual.faiss','data/chunks.json','data/books')){
    if(!(Test-Path -LiteralPath $file)){throw "Missing $file. Run import.cmd first."}
}
function Test-AtlasEndpoint($url) {
    try {return (Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 3).StatusCode -eq 200} catch {return $false}
}
function Wait-AtlasEndpoint($url,$process) {
    for($i=0;$i -lt 90;$i++){
        if(Test-AtlasEndpoint $url){return}
        if($process.HasExited){throw "Startup failed. Check var/inference.log or var/api.log"}
        Start-Sleep -Seconds 1
    }
    throw "Timeout: $url"
}
$health="http://127.0.0.1:$($config.model_port)/health"
$app="http://127.0.0.1:$($config.api_port)/"
# Refuse to attach to a different installation on the same ports.
function Assert-AtlasOwner($url,$name,$exe) {
    if(Test-AtlasEndpoint $url){
        $owner=$null
        if(Test-Path "var/$name.pid"){
            $owner=Get-Process -Id (Get-Content "var/$name.pid") -ErrorAction SilentlyContinue
        }
        if(!$owner -or $owner.Path -ne (Resolve-Path $exe).Path){
            throw "Port in use by another installation: $url. Stop it or change config/settings.json."
        }
    }
}
if($config.api_port -eq $config.model_port){throw 'Use different API and model ports.'}
Assert-AtlasOwner $health 'model' 'vulkan/llama-server.exe'
Assert-AtlasOwner ($app+'api/status') 'api' 'runtime/python.exe'
if(!(Test-AtlasEndpoint $health)){
    $p=Start-Process -PassThru -WindowStyle Hidden -FilePath .\vulkan\llama-server.exe -ArgumentList ('-m "{0}" -ngl {1} -c {2} --port {3} --host 127.0.0.1 -np 1' -f $config.model_file,$config.gpu_layers,$config.context_size,$config.model_port) -RedirectStandardError var/inference.log -RedirectStandardOutput var/out.log
    $p.Id | Set-Content var/model.pid
    Wait-AtlasEndpoint $health $p
}
if(!(Test-AtlasEndpoint ($app+'api/status'))){
    $p=Start-Process -PassThru -WindowStyle Hidden -FilePath .\runtime\python.exe -ArgumentList '-X utf8 -m atlas.api' -RedirectStandardError var/api.log
    $p.Id | Set-Content var/api.pid
    Wait-AtlasEndpoint ($app+'api/status') $p
}
Write-Host $app
if(!$env:ATLAS_NO_BROWSER){Start-Process $app}
