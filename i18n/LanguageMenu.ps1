param([string]$Game,[string]$Locale,[switch]$Check,[switch]$List)
$ErrorActionPreference='Stop'
trap { Write-Host $_.Exception.Message -ForegroundColor Red; exit 1 }
[Console]::OutputEncoding=New-Object Text.UTF8Encoding($false)
$package=$PSScriptRoot
$menu=Get-Content -LiteralPath (Join-Path $package 'Manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$items=@($menu.locales)
function Show-Menu {
    Write-Host 'Hypnagogia: Boundless Dreams / 无限之梦'
    Write-Host '[0] English / 还原原版 DLL（旧版替换资源需用 Steam 校验）'
    Write-Host '[1] 简体中文（原 v0.4.4）'
    for($i=0;$i -lt $items.Count;$i++){
        Write-Host ("[{0}] {1} (test translation / 测试翻译)" -f ($i+2), $items[$i].label)
    }
    Write-Host '[Q] 退出 / Exit'
}
if($List){Show-Menu;return}
if(!$Locale){
    Show-Menu
    while(!$Locale){
        $answer=(Read-Host '输入数字 / Select a number').Trim()
        if($answer -eq 'q' -or $answer -eq ''){return}
        $index=0
        if(![int]::TryParse($answer,[ref]$index) -or $index -lt 0 -or $index -gt ($items.Count+1)){
            Write-Host '无此选项 / Invalid choice';continue
        }
        if($index -eq 0){$Locale='en'}
        elseif($index -eq 1){$Locale='zh-CN'}
        else{$Locale=$items[$index-2].id}
    }
}
$selected=@($items | Where-Object { $_.id -ceq $Locale })
if($Locale -cne 'en' -and $Locale -cne 'zh-CN' -and $selected.Count -ne 1){throw 'Invalid or unbuilt locale.'}
if($Check -and $Locale -ceq 'en'){throw 'Use -Check with an installable locale.'}
if(!$Game){
    Add-Type -AssemblyName System.Windows.Forms
    $dlg=New-Object System.Windows.Forms.FolderBrowserDialog
    try{
        $dlg.Description='选择含游戏 EXE 的文件夹 / Select the folder containing the game EXE'
        if($dlg.ShowDialog() -ne 'OK'){return}
        $Game=$dlg.SelectedPath
    }finally{$dlg.Dispose()}
}
$Game=(Resolve-Path -LiteralPath $Game).Path
$base=Join-Path $package 'Base'
function Assert-Entries([string]$Dir,$rows){
    foreach($row in $rows.PSObject.Properties){
        if($row.Name -notmatch '^(?:(?:Base|Runtime)/)?(?:TextAsset/)?[A-Za-z0-9_.-]+$'){throw "Invalid package path: $($row.Name)"}
        $f=Join-Path $Dir $row.Name
        if(!(Test-Path -LiteralPath $f -PathType Leaf) -or (Get-FileHash -LiteralPath $f).Hash -ne $row.Value){
            throw "Incomplete or damaged package: $($row.Name)"
        }
    }
}
Assert-Entries $package $menu.files
if($selected.Count -eq 1){Assert-Entries (Join-Path $package ('Locales/'+$Locale)) $selected[0].files}
$originalLocation=(Get-Location).Path
$work=Join-Path ([IO.Path]::GetTempPath()) ('DreamLanguages-'+[Guid]::NewGuid().ToString('N'))
$sha=[Security.Cryptography.SHA256]::Create()
try{$lockId=[BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($Game.ToUpperInvariant()))).Replace('-','')}
finally{$sha.Dispose()}
$mutex=New-Object Threading.Mutex($false,('DreamLanguages-'+$lockId))
$locked=$false
try{
    try{$locked=$mutex.WaitOne(0)}catch [Threading.AbandonedMutexException]{$locked=$true}
    if(!$locked){throw '另一个补丁安装窗口正在处理此目录。请先关闭它。'}
    [void][IO.Directory]::CreateDirectory($work)

    Get-ChildItem -LiteralPath $base | ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $work -Recurse }
    Copy-Item -LiteralPath (Join-Path $package 'Runtime/Install.ps1') -Destination $work -Force
    if($Locale -ceq 'en'){
        $global:LASTEXITCODE=0
        & (Join-Path $work 'Install.ps1') -Game $Game -Restore
        if($LASTEXITCODE){exit $LASTEXITCODE}
        return
    }
    if($selected.Count -eq 1){
        $folder=Join-Path $package ('Locales/'+$Locale)
        foreach($file in 'DreamCN.cs','DreamOverlay.cs','build.ps1'){
            Copy-Item -LiteralPath (Join-Path $package ('Runtime/'+$file)) -Destination $work -Force
        }
        foreach($asset in 'Interface.tsv','Overlay.tsv'){
            Copy-Item -LiteralPath (Join-Path $folder $asset) -Destination $work -Force
        }
        Get-ChildItem -LiteralPath (Join-Path $folder 'TextAsset') -Filter '*.txt' -File | ForEach-Object {
            Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $work 'TextAsset') -Force
        }
        if($selected[0].font -eq 'custom'){
            Copy-Item -LiteralPath (Join-Path $folder 'Locale.ttf') -Destination $work -Force
        }
    }
    $global:LASTEXITCODE=0
    & (Join-Path $work 'Install.ps1') -Game $Game -Check:$Check
    if($LASTEXITCODE){exit $LASTEXITCODE}
}finally{
    Set-Location -LiteralPath $originalLocation
    if(Test-Path -LiteralPath $work){Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue}
    if($locked){$mutex.ReleaseMutex()}
    $mutex.Dispose()
}
