param([string]$Game,[switch]$Restore,[switch]$Check)
$ErrorActionPreference="Stop"
trap { Write-Host $_.Exception.Message -ForegroundColor Red; exit 1 }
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
if(!(Test-Path "$Game\Hypnagogia Boundless Dreams.exe")){throw '请选择包含 Hypnagogia Boundless Dreams.exe 的游戏根目录。'}
if(!$Check -and (Get-Process -Name 'Hypnagogia Boundless Dreams' -ErrorAction Ignore)){throw '请先退出游戏。'}
$expected=@{'Assembly-CSharp.dll'='BDBEBB27DC1A4E1DBC7BF083B05FB26E1CB68CF03E85D06EEF14AB6B6B451BCD';'Unity.TextMeshPro.dll'='B8B6D9857FD2A7DF30796594ED36F20104493E4A77ED187B4BDB3D92556C0747'}
$backup=Join-Path $root DreamCN-backup
if(!(Test-Path .\Mono.Cecil.dll) -or (Get-FileHash .\Mono.Cecil.dll).Hash -ne 'C41BDB9FFD3C5F6E17D2382C1012D73703E035E3F1100245FDD4E08C8DC6EB5B'){throw '请完整解压官方补丁，Mono.Cecil.dll 缺失或损坏。'}
Write-Host "游戏目录  $Game"
$report=@()
$original=$true
$valid=$true
foreach($file in $expected.Keys){
 $live=Join-Path $managed $file
 if(!(Test-Path -LiteralPath $live -PathType Leaf)){throw "缺少 $file。请检查所选目录，或在 Steam 验证游戏文件完整性。"}
 $hash=(Get-FileHash -LiteralPath $live).Hash
 $report+="$file SHA256 $hash"
 if($hash -ne $expected[$file]){$original=$false}
 if(!(Test-Path -LiteralPath "$backup\$file") -or !(Test-Path -LiteralPath "$backup\$file.sha") -or
    (Get-FileHash -LiteralPath "$backup\$file").Hash -ne $expected[$file] -or
    $hash -ne ([IO.File]::ReadAllText("$backup\$file.sha")).Trim()){$valid=$false}
}
$report | ForEach-Object {Write-Host $_}
$hasFiles=(Test-Path -LiteralPath "$managed\DreamCN.dll") -and (Test-Path -LiteralPath "$root\DreamCN" -PathType Container)
$anyFiles=(Test-Path -LiteralPath $backup) -or (Test-Path -LiteralPath "$managed\DreamCN.dll") -or (Test-Path -LiteralPath "$root\DreamCN")
if($Restore -and $Check){throw '请单独运行检查或还原。'}
if($Restore){
 if($original -and !$anyFiles){Write-Host '游戏 DLL 已是原版，无需还原。';return}
 if(!$valid -or !$hasFiles){throw '安装记录、备份或当前文件不一致。已停止还原，请保留备份并核对游戏目录。'}
 foreach($file in $expected.Keys){Copy-Item -LiteralPath "$backup\$file" -Destination "$managed\$file" -Force}
 $suffix=Get-Date -Format yyyyMMddHHmmssfff
 Rename-Item -LiteralPath "$managed\DreamCN.dll" -NewName "DreamCN.dll.$suffix.disabled"
 Rename-Item -LiteralPath "$root\DreamCN" -NewName "DreamCN.$suffix.disabled"
 Rename-Item -LiteralPath $backup -NewName "DreamCN-backup.$suffix"
 Write-Host 'Restored. 已还原。';return
}
$upgrade=$false
if($valid -and $hasFiles -and !$original){
 [void][Reflection.Assembly]::LoadFrom("$PWD\Mono.Cecil.dll")
 $helper=[Mono.Cecil.ModuleDefinition]::ReadModule("$managed\DreamCN.dll")
 try{
  $hooks=$helper.GetType('DreamCN').Methods.Name
  if($hooks -notcontains 'Setup' -or $hooks -notcontains 'Read'){throw '无法识别旧汉化，请保留备份。'}
  $upgrade=$hooks -notcontains 'LocalizeHUD'
 }finally{$helper.Dispose()}
 if($upgrade){
  Write-Host '检测到旧版汉化。原版备份与安装记录校验通过，可直接升级。'
  if($Check){return}
 }else{
 $payload=@(Get-ChildItem .\TextAsset\*.txt)+@(Get-Item .\Interface.tsv,.\Xiaolai-Regular.ttf)
 if($payload.Count -ne 28){throw '补丁包不完整，请重新解压。'}
 foreach($asset in $payload){
  $installed=Join-Path "$root\DreamCN" $asset.Name
  if(!(Test-Path -LiteralPath $installed) -or (Get-FileHash -LiteralPath $installed).Hash -ne (Get-FileHash -LiteralPath $asset.FullName).Hash){
   throw "检测到旧版汉化或资源差异（$($asset.Name)）。请备份自改译文，先运行 Restore.bat 还原，再运行 DreamCN.bat。"
  }
 }
 if((Test-Path "$backup\DreamCN.dll.sha") -and (Get-FileHash "$managed\DreamCN.dll").Hash -ne ([IO.File]::ReadAllText("$backup\DreamCN.dll.sha")).Trim()){throw '汉化 DLL 已发生变化，请先用 Restore.bat 还原。'}
 Write-Host 'Already installed. 已安装冲刺提示与存档动画汉化，无需重复安装。请直接从 Steam 启动游戏。'
 return
}
}elseif($anyFiles){throw '发现汉化残留或备份与当前 DLL 不一致。已停止写入，请保留 DreamCN-backup，核对目录并提供上方两个 SHA256。'}
if(!$original -and !$upgrade){throw '游戏 DLL 与支持的版本不同，未写入任何文件。请检查其他模组或游戏更新，并提供上方两个 SHA256。'}
if($Check){Write-Host '支持此版本，尚未安装。';return}

if((Get-FileHash .\Xiaolai-Regular.ttf).Hash -ne "E2F68DAF0E72777A8CF58BC83DE1B98634B251E537DDBFCA24B0AE50D1802DA2"){throw "Xiaolai font missing or damaged"}
if(!(Test-Path .\Interface.tsv) -or @(Get-ChildItem .\TextAsset\*.txt).Count -ne 26){throw "Incomplete ZIP. Extract all files first."}
$d=Join-Path $env:TEMP ([guid]::NewGuid().ToString())
[void][IO.Directory]::CreateDirectory("$d\Managed")
foreach($lib in (Get-ChildItem -LiteralPath $managed -Filter *.dll)){Copy-Item -LiteralPath $lib.FullName "$d\Managed"}
$stage=Join-Path $root ("DreamCN-stage-"+[guid]::NewGuid().ToString("N"))
$old=Join-Path $root ("DreamCN-previous-"+[guid]::NewGuid().ToString("N"))
$sourceDir=$managed
if($upgrade){
 $sourceDir=$backup
 foreach($file in $expected.Keys){Copy-Item -LiteralPath "$backup\$file" -Destination "$d\Managed\$file" -Force}
}
$csc="$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
. .\build.ps1
[void][IO.Directory]::CreateDirectory("$stage\DreamCN-backup")
[void][IO.Directory]::CreateDirectory("$stage\Managed")
Copy-Item -LiteralPath "$d\DreamCN" -Destination $stage -Recurse
foreach($file in $expected.Keys){
 Copy-Item -LiteralPath "$sourceDir\$file" -Destination "$stage\DreamCN-backup"
 if((Get-FileHash -LiteralPath "$stage\DreamCN-backup\$file").Hash -ne $expected[$file]){throw '原版文件已改变，停止安装。'}
}
foreach($file in @('DreamCN.dll','Assembly-CSharp.dll','Unity.TextMeshPro.dll')){
 Copy-Item -LiteralPath "$d\Managed\$file" -Destination "$stage\Managed"
 $hash=(Get-FileHash -LiteralPath "$d\Managed\$file").Hash
 if((Get-FileHash -LiteralPath "$stage\Managed\$file").Hash -ne $hash){throw '写入校验失败。'}
 $hash | Set-Content -LiteralPath "$stage\DreamCN-backup\$file.sha"
}
[void][IO.Directory]::CreateDirectory("$old\Managed")
$items=@('DreamCN','DreamCN-backup','Managed\DreamCN.dll','Managed\Unity.TextMeshPro.dll','Managed\Assembly-CSharp.dll')
$saved=@()
$written=@()
try{
 foreach($part in $items){
  if(Test-Path -LiteralPath "$root\$part"){
   Move-Item -LiteralPath "$root\$part" -Destination "$old\$part"
   $saved+=$part
  }
  Move-Item -LiteralPath "$stage\$part" -Destination "$root\$part"
  $written+=$part
 }
}catch{
 $problem=$_.Exception.Message
 foreach($part in $written){Move-Item -LiteralPath "$root\$part" -Destination "$stage\$part"}
 foreach($part in $saved){Move-Item -LiteralPath "$old\$part" -Destination "$root\$part"}
 throw "写入失败，已回退。$problem"
}
if($upgrade){Write-Host "升级成功。旧汉化已保留在 $old"}
Write-Host 'DreamCN installed.'

