param([string]$Game,[switch]$Restore)
$ErrorActionPreference="Stop"
Set-Location -LiteralPath $PSScriptRoot
if(!$Game){
 Add-Type -AssemblyName System.Windows.Forms
 $dlg=New-Object System.Windows.Forms.FolderBrowserDialog
 $dlg.Description="Choose Hypnagogia Boundless Dreams"
 if($dlg.ShowDialog() -ne "OK"){exit}
 $Game=$dlg.SelectedPath
}
$Game=(Resolve-Path -LiteralPath $Game).Path
$root=Join-Path $Game 'Hypnagogia Boundless Dreams_Data'
$managed=Join-Path $root Managed
if(!(Test-Path "$Game\Hypnagogia Boundless Dreams.exe")){throw 'Wrong folder'}
if(Get-Process -Name 'Hypnagogia Boundless Dreams' -ErrorAction Ignore){throw 'Close the game first'}
$expected=@{'Assembly-CSharp.dll'='BDBEBB27DC1A4E1DBC7BF083B05FB26E1CB68CF03E85D06EEF14AB6B6B451BCD';'Unity.TextMeshPro.dll'='B8B6D9857FD2A7DF30796594ED36F20104493E4A77ED187B4BDB3D92556C0747'}
$backup=Join-Path $root DreamCN-backup
if($Restore){
 foreach($file in $expected.Keys){
 if((Get-FileHash "$backup\$file").Hash -ne $expected[$file]){throw 'Invalid backup'}
 if((Get-FileHash "$managed\$file").Hash -ne (Get-Content "$backup\$file.sha")){throw 'Game files changed since install'}
 }
 foreach($file in $expected.Keys){Copy-Item "$backup\$file" "$managed\$file" -Force}
 $suffix=Get-Date -Format yyyyMMddHHmmss
 Rename-Item "$managed\DreamCN.dll" "DreamCN.dll.$suffix.disabled"
 Rename-Item "$root\DreamCN" "DreamCN.$suffix.disabled"
 Rename-Item $backup "DreamCN-backup.$suffix"
 Write-Host 'Restored.';return
}
foreach($file in $expected.Keys){if((Get-FileHash "$managed\$file").Hash -ne $expected[$file]){throw 'Unsupported build or already patched'}}
foreach($path in @($backup,"$root\DreamCN","$managed\DreamCN.dll")){if(Test-Path $path){throw "Already exists: $path"}}
if((Get-FileHash .\Xiaolai-Regular.ttf).Hash -ne "E2F68DAF0E72777A8CF58BC83DE1B98634B251E537DDBFCA24B0AE50D1802DA2"){throw "Xiaolai font missing or damaged"}
if(!(Test-Path .\Interface.tsv) -or @(Get-ChildItem .\TextAsset\*.txt).Count -ne 26){throw "Incomplete ZIP. Extract all files first."}
if(!(Test-Path .\Mono.Cecil.dll)){
 [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12
 Add-Type -AssemblyName System.IO.Compression.FileSystem
 $pkg=[IO.Path]::GetTempFileName()
 Invoke-WebRequest 'https://api.nuget.org/v3-flatcontainer/mono.cecil/0.11.6/mono.cecil.0.11.6.nupkg' -OutFile $pkg -UseBasicParsing
 $zip=[IO.Compression.ZipFile]::OpenRead($pkg)
 try{[IO.Compression.ZipFileExtensions]::ExtractToFile($zip.GetEntry('lib/net40/Mono.Cecil.dll'),"$PWD\Mono.Cecil.dll")}finally{$zip.Dispose()}
}
if((Get-FileHash .\Mono.Cecil.dll).Hash -ne 'C41BDB9FFD3C5F6E17D2382C1012D73703E035E3F1100245FDD4E08C8DC6EB5B'){throw 'Cecil checksum mismatch'}
$d=Join-Path $env:TEMP ([guid]::NewGuid().ToString())
[void][IO.Directory]::CreateDirectory("$d\Managed")
foreach($lib in (Get-ChildItem -LiteralPath $managed -Filter *.dll)){Copy-Item -LiteralPath $lib.FullName "$d\Managed"}
$csc="$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
. .\build.ps1
[void][IO.Directory]::CreateDirectory($backup)
foreach($file in $expected.Keys){
 Copy-Item "$managed\$file" $backup
 (Get-FileHash "$d\Managed\$file").Hash | Set-Content "$backup\$file.sha"
}
try{
 Copy-Item "$d\DreamCN" $root -Recurse
 Copy-Item "$d\Managed\DreamCN.dll" $managed
 foreach($file in $expected.Keys){
  Copy-Item "$d\Managed\$file" "$managed\$file" -Force
  if((Get-FileHash "$managed\$file").Hash -ne (Get-Content "$backup\$file.sha")){throw "Write verification failed"}
 }
}catch{foreach($file in $expected.Keys){Copy-Item "$backup\$file" "$managed\$file" -Force};throw}
Write-Host 'DreamCN installed.'

