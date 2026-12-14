param([string]$Folder)
$ErrorActionPreference='Stop'
$env:PSModulePath="$PSHOME\Modules;$env:PSModulePath"
Set-Location (Split-Path -Parent $PSScriptRoot)
if (!$Folder) {
    Add-Type -AssemblyName System.Windows.Forms
    $dialog=New-Object System.Windows.Forms.FolderBrowserDialog
    $dialog.Description='Select the folder containing your PDF manuals'
    $dialog.ShowNewFolderButton=$false
    if($dialog.ShowDialog() -ne 'OK'){exit 0}
    $Folder=$dialog.SelectedPath
}
$Folder=(Resolve-Path -LiteralPath $Folder).Path
if (!(Get-ChildItem -LiteralPath $Folder -Filter '*.pdf' -File)) {throw 'Please select the folder directly containing PDF files.'}
& .\scripts\setup.ps1
& .\scripts\stop.ps1
& .\runtime\python.exe -X utf8 -m scripts.import_books $Folder
if ($LASTEXITCODE) {throw 'Import failed. Check the messages above.'}
& .\scripts\start.ps1
