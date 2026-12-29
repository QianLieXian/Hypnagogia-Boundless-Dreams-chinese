"""Build the multilingual runtime from the untouched Chinese-v0.4.4 source."""
from pathlib import Path
import re

def replace(src, before, after):
    if src.count(before) != 1:
        raise ValueError(f'Baseline source changed: {before[:110]}')
    return src.replace(before, after)

def runtime(base: Path):
    """Reconfiguration uses original backed up DLLs, never writes over invalid installs."""
    inst=(base/'Install.ps1').read_text('utf-8-sig')
    inst=replace(inst, "$upgrade=$hooks -notcontains 'LocalizeHUD'", """$expectedPayload=@(Get-ChildItem .\\TextAsset\\*.txt)+@(Get-Item .\\Interface.tsv,.\\Xiaolai-Regular.ttf)
  foreach($extra in @('Overlay.tsv','Locale.ttf')){
   if(Test-Path -LiteralPath $extra){$expectedPayload+=Get-Item -LiteralPath $extra}
  }
  if((Test-Path "$backup\\DreamCN.dll.sha") -and
     (Get-FileHash -LiteralPath "$managed\\DreamCN.dll").Hash -ne ([IO.File]::ReadAllText("$backup\\DreamCN.dll.sha")).Trim()){
    throw '已安装补丁 DLL 已发生变化。停止写入；请保留备份，先核对已有模组。'
  }
  $match=@(Get-ChildItem -LiteralPath "$root\\DreamCN" -File).Count -eq $expectedPayload.Count
  foreach($asset in $expectedPayload){
   $installed=Join-Path "$root\\DreamCN" $asset.Name
   if(!(Test-Path -LiteralPath $installed -PathType Leaf) -or
     (Get-FileHash -LiteralPath $installed).Hash -ne (Get-FileHash -LiteralPath $asset.FullName).Hash){$match=$false}
  }
  $upgrade=($hooks -notcontains 'LocalizeHUD') -or !$match""")
    inst=replace(inst,"Write-Host '检测到旧版汉化。原版备份与安装记录校验通过，可直接升级。'","Write-Host '原版备份与安装记录校验通过；可以安全切换或更新补丁。'")
    start=inst.index(" $payload=@")
    end=inst.index('\n return\n',start)
    inst=inst[:start]+" Write-Host 'Already installed. 已安装所选补丁，请从 Steam 启动。'"+inst[end:]
    inst=inst.replace('[IO.File]::ReadAllText("$backup\\$file.sha")','[IO.File]::ReadAllText((Join-Path $backup "$file.sha"))')
    inst=inst.replace('[IO.File]::ReadAllText("$backup\\DreamCN.dll.sha")','[IO.File]::ReadAllText((Join-Path $backup "DreamCN.dll.sha"))')
    inst=inst.replace('[Reflection.Assembly]::LoadFrom("$PWD\\Mono.Cecil.dll")','[Reflection.Assembly]::LoadFrom((Join-Path $PSScriptRoot "Mono.Cecil.dll"))')
    inst=inst.replace('[Mono.Cecil.ModuleDefinition]::ReadModule("$managed\\DreamCN.dll")','[Mono.Cecil.ModuleDefinition]::ReadModule((Join-Path $managed "DreamCN.dll"))')
    for root, part in (('d','Managed'),('stage','DreamCN-backup'),('stage','Managed'),('old','Managed')):
        inst=inst.replace(f'[IO.Directory]::CreateDirectory("${root}\\{part}")',f'[IO.Directory]::CreateDirectory((Join-Path ${root} "{part}"))')
    inst=inst.replace('$d=Join-Path $env:TEMP', '$d=Join-Path ([IO.Path]::GetTempPath())')
    inst=replace(inst, 'if($upgrade){Write-Host "升级成功。旧汉化已保留在 $old"}','if($upgrade){Write-Host "切换完成。旧补丁已保留在 $old"}\nelse {Remove-Item -LiteralPath $old -Recurse -Force -ErrorAction SilentlyContinue}\nRemove-Item -LiteralPath $stage,$d -Recurse -Force -ErrorAction SilentlyContinue')
    # File replacement rollback even on restore failure; directory retains originals.
    start=inst.index(' foreach($file in $expected.Keys){Copy-Item')
    end=inst.index(" Write-Host 'Restored.",start)
    inst=inst[:start]+""" $suffix=Get-Date -Format yyyyMMddHHmmssfff
 $saved=Join-Path $root ("DreamCN-restore-"+[Guid]::NewGuid().ToString("N"))
 [void][IO.Directory]::CreateDirectory($saved)
 $moved=@()
 try {
  foreach($file in $expected.Keys){
   Move-Item -LiteralPath "$managed\\$file" -Destination "$saved\\$file"
   $moved+=$file
   Copy-Item -LiteralPath "$backup\\$file" -Destination "$managed\\$file"
   if((Get-FileHash -LiteralPath "$managed\\$file").Hash -ne $expected[$file]){throw '原版 DLL 写入校验失败。'}
  }
  Rename-Item -LiteralPath "$managed\\DreamCN.dll" -NewName "DreamCN.dll.$suffix.disabled"
  Rename-Item -LiteralPath "$root\\DreamCN" -NewName "DreamCN.$suffix.disabled"
  Rename-Item -LiteralPath $backup -NewName "DreamCN-backup.$suffix"
 } catch {
  $problem=$_.Exception.Message
  if(Test-Path -LiteralPath "$managed\\DreamCN.dll.$suffix.disabled"){Rename-Item -LiteralPath "$managed\\DreamCN.dll.$suffix.disabled" -NewName 'DreamCN.dll'}
  if(Test-Path -LiteralPath "$root\\DreamCN.$suffix.disabled"){Rename-Item -LiteralPath "$root\\DreamCN.$suffix.disabled" -NewName 'DreamCN'}
  if(Test-Path -LiteralPath "$root\\DreamCN-backup.$suffix"){Rename-Item -LiteralPath "$root\\DreamCN-backup.$suffix" -NewName 'DreamCN-backup'}
  foreach($file in $moved){
   if(Test-Path -LiteralPath "$managed\\$file"){Remove-Item -LiteralPath "$managed\\$file" -Force}
   Move-Item -LiteralPath "$saved\\$file" -Destination "$managed\\$file"
  }
  throw "还原未完成，已尝试回退：$problem"
 }
 Remove-Item -LiteralPath $saved -Recurse -Force -ErrorAction SilentlyContinue
"""+inst[end:]
    inst=replace(inst,"Write-Host 'Restored. 已还原。';return","Write-Host 'Restored original DLLs. 已还原原版 DLL。旧资源包请在 Steam 校验游戏完整性。';return")

    build=(base/'build.ps1').read_text('utf-8-sig')
    build=build.rstrip()+"""
foreach($extra in @('Overlay.tsv','Locale.ttf')){
 if(Test-Path -LiteralPath $extra){Copy-Item -LiteralPath $extra -Destination "$d\\DreamCN" -Force}
}
"""
    core=(base/'DreamCN.cs').read_text('utf-8-sig')
    core=replace(core,'return Path.Combine(Application.dataPath,"DreamCN/Xiaolai-Regular.ttf");','var custom=Path.Combine(Application.dataPath,"DreamCN/Locale.ttf");return File.Exists(custom)?custom:Path.Combine(Application.dataPath,"DreamCN/Xiaolai-Regular.ttf");')
    core=replace(core,'source,48,5,GlyphRenderMode','source,40,4,GlyphRenderMode')
    core=replace(core,'Cannot load Xiaolai-Regular.ttf','Cannot load localization font')
    core=replace(core,'DreamCN-Xiaolai','DreamCN-Locale')
    core=replace(core,'   foreach(char c in File.ReadAllText(path))if(c>=128&&(c<0x334||c>0x338))chars.Add(c);',"""   bool table=path.EndsWith(".tsv",StringComparison.OrdinalIgnoreCase);
   foreach(string line in File.ReadLines(path)){
    string visible=DreamOverlay.VisibleForFont(line,table);
    foreach(char c in visible)if(c>=128&&(c<0x334||c>0x338))chars.Add(c);
   }""")

    core=replace(core,'  if(x.transform.parent && x.transform.parent.name=="SaveLettersCanvas"){\n   switch(x.name){\n    case "s":return "存";\n    case "v":return "档";\n    case "n":return "中";\n    case "a":case "i":case "g":return " ";\n   }\n  }',"""  if(x.transform.parent && x.transform.parent.name=="SaveLettersCanvas" && x.name.Length==1){
   int index="saving".IndexOf(x.name,StringComparison.Ordinal);
   if(index>=0){
    string word=DreamOverlay.Local("save.word","存档中");
    if(word.Length==3){return index%2==0?word.Substring(index/2,1):" ";}
    return index<word.Length?word.Substring(index,1):" ";
   }
  }""")
    core=replace(core,'if(s.StartsWith("<pos=80>按"))','if(s.StartsWith("<pos=80>",StringComparison.Ordinal))')
    core=replace(core,'  if(s!=x.text)x.text=s;\n   bool zh=s=="???" || s.StartsWith("©");\n   foreach(char c in s)if(c>=0x3000){zh=true;break;}\n   if(!zh && !Allow(x.font))return;',"""  bool localized=s!=x.text || DreamOverlay.IsLocalized(s);
   if(s!=x.text)x.text=s;
   bool useFace=localized || s=="???" || s.StartsWith("©");
   foreach(char c in s)if(c>=0x00a0){useFace=true;break;}
   if(!useFace && !Allow(x.font))return;""")
    core=replace(core,'x.fontSizeMin=x.fontSize*0.67f','x.fontSizeMin=x.fontSize*0.57f')

    overlay=(base/'DreamOverlay.cs').read_text('utf-8-sig')
    overlay=replace(overlay,' static Font face;',""" static Font face;
 static readonly Dictionary<string,string> local=new Dictionary<string,string>(StringComparer.Ordinal);
 static readonly HashSet<string> localized=new HashSet<string>(StringComparer.Ordinal);
 public static string Local(string key,string fallback){string value;return local.TryGetValue(key,out value)?value:fallback;}
 public static bool IsLocalized(string text){return localized.Contains(text);}
 static readonly Regex actorPrefix=new Regex(@"^([^\\[<:：\\r\\n]{1,60})[:：][ ]*");
 public static string VisibleForFont(string line,bool table){
  if(table){int tab=line.IndexOf('\\t'); return tab>=0?line.Substring(tab+1):line;}
  Match prefix=actorPrefix.Match(line);
  if(prefix.Success){
   string token=spaces.Replace(overlays.Replace(prefix.Groups[1].Value,"").Trim()," ").ToLowerInvariant();
   if(local.ContainsKey("name."+token)||map.ContainsKey(token)) return line.Substring(prefix.Length);
  }
  return line;
 }

 static void ReadTable(string file,Dictionary<string,string> target){
  foreach(var line in File.ReadAllLines(Path.Combine(Application.dataPath,"DreamCN/"+file))){
   int t=line.IndexOf('\\t');if(t>0)target[line.Substring(0,t)]=line.Substring(t+1).Replace("\\\\n","\\n");
  }
 }""")
    overlay=replace(overlay,'  return map.TryGetValue(key,out value)?value:s;','  return map.TryGetValue(key,out value)?value:Local("name."+key,s);')
    start=overlay.index('   foreach(var line in File.ReadAllLines')
    end=overlay.index('   var obj=',start)
    overlay=overlay[:start]+"""   ReadTable("Interface.tsv",map);
   ReadTable("Overlay.tsv",local);
   foreach(string value in map.Values)localized.Add(value);
   foreach(string value in local.Values)localized.Add(value);
"""+overlay[end:]
    overlay=replace(overlay,'caption=enabledCaptions?"声音提示已开启":"声音提示已关闭";','caption=enabledCaptions?Local("caption.on","声音提示已开启"):Local("caption.off","声音提示已关闭");')
    overlay=replace(overlay,'caption=label;until=','caption=Local(a.clip.name,label);until=')
    for k,b in (('sprint','冲刺'),('zoom','按住\\n放大'),('crouch','蹲下'),('interact','互动'),('jump','跳跃'),('move','移动／选择'),('pause','暂停'),('look','转动视角')):
        overlay=replace(overlay,',"'+b+'");',',Local("control.'+k+'","'+b+'"));')
    overlay=replace(overlay,'style.alignment=TextAnchor.MiddleCenter;style.font=face;','style.alignment=TextAnchor.MiddleCenter;style.wordWrap=true;style.font=face;')
    overlay=replace(overlay,'var rect=new Rect(0,Screen.height*0.07f,Screen.width,style.fontSize*1.7f);','float captionHeight=Mathf.Clamp(style.CalcHeight(new GUIContent(caption),Screen.width*0.94f)+8,style.fontSize*1.7f,Screen.height*0.17f);\n  var rect=new Rect(Screen.width*0.03f,Screen.height*0.07f,Screen.width*0.94f,captionHeight);')
    overlay=replace(overlay,'label.resizeTextMinSize=5;','label.horizontalOverflow=HorizontalWrapMode.Wrap;label.resizeTextMinSize=5;')
    return {'Install.ps1':inst,'DreamCN.cs':core,'DreamOverlay.cs':overlay,'build.ps1':build}
