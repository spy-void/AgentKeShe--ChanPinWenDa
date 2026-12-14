# Windows PowerShell 5.1+. Only writes inside the checkout.
$ErrorActionPreference='Stop'
$env:PSModulePath="$PSHOME\Modules;$env:PSModulePath"
Set-Location (Split-Path -Parent $PSScriptRoot)
New-Item -ItemType Directory -Force .build,models | Out-Null
function Get-AtlasFile($url, $file, $sha) {
    if ((Test-Path -LiteralPath $file) -and (Get-FileHash -LiteralPath $file).Hash -eq $sha) {return}
    Write-Host "Downloading $file ..."
    $tmp = "$file.part"
    curl.exe -fL --retry 3 --connect-timeout 25 -C - $url -o $tmp
    if ($LASTEXITCODE -ne 0) {throw "Download failed: $url. Run import.cmd again to resume."}
    if ((Get-FileHash -LiteralPath $tmp).Hash -ne $sha) {throw "Checksum mismatch: $tmp. Check the file and its source."}
    Move-Item -LiteralPath $tmp -Destination $file -Force
}
function Expand-AtlasZip($file,$dir) {
    New-Item -ItemType Directory -Force $dir | Out-Null
    tar.exe -xf $file -C $dir
    if ($LASTEXITCODE) {throw "Extraction failed: $file"}
}
if (!(Test-Path runtime/python.exe)) {
    Get-AtlasFile 'https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip' '.build/py.zip' '009D6BF7E3B2DDCA3D784FA09F90FE54336D5B60F0E0F305C37F400BF83CFD3B'
    Expand-AtlasZip .build/py.zip runtime
    @('python311.zip','.','../','import site') | Set-Content runtime/python311._pth -Encoding ASCII
}
$hash=(Get-FileHash requirements.txt).Hash
if (!(Test-Path runtime/atlas-deps.txt) -or (Get-Content runtime/atlas-deps.txt) -ne $hash) {
    if (!(Test-Path runtime/Lib/site-packages/pip)) {
        Get-AtlasFile 'https://files.pythonhosted.org/packages/29/a2/d40fb2460e883eca5199c62cfc2463fd261f760556ae6290f88488c362c0/pip-25.1.1-py3-none-any.whl' '.build/pip.whl' '2913a38a2abf4ea6b64ab507bd9e967f3b53dc1ede74b01b0931e1ce548751af'
        Expand-AtlasZip .build/pip.whl runtime/Lib/site-packages
    }
    & .\runtime\python.exe -m pip install --disable-pip-version-check --no-warn-script-location --only-binary=:all: -r requirements.txt
    if ($LASTEXITCODE) {throw 'Python dependency installation failed.'}
    Set-Content runtime/atlas-deps.txt $hash
}
if (!(Test-Path vulkan/llama-server.exe)) {
    Get-AtlasFile 'https://github.com/ggml-org/llama.cpp/releases/download/b6000/llama-b6000-bin-win-vulkan-x64.zip' '.build/vulkan.zip' 'EC23ABE97F35C2C2A6F59BF1C2202B447809412EDBE0369B75958A786F113DEF'
    Expand-AtlasZip .build/vulkan.zip vulkan
}
$base='https://www.modelscope.cn/models'
Get-AtlasFile "$base/Xenova/bge-small-zh-v1.5/resolve/main/tokenizer.json" models/tokenizer.json '48cea5d44424912a6fd1ea647bf4fe50b55ab8b1e5879c3275f80e339e8fae26'
Get-AtlasFile "$base/Xenova/bge-small-zh-v1.5/resolve/main/onnx/model_quantized.onnx" models/bge.onnx '15b717c382bcb518ba457b93ea6850ede7f4f1cd8937454aa06972366cd19bcc'
if (!(Test-Path models/qwen.gguf)) {
    Get-AtlasFile "$base/Qwen/Qwen3-4B-GGUF/resolve/master/Qwen3-4B-Q4_K_M.gguf" models/qwen.gguf '7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5'
}
