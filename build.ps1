$ErrorActionPreference='Stop'
$m=Join-Path $d Managed
$refs=@('mscorlib','System','System.Core','netstandard','UnityEngine.CoreModule','UnityEngine.ScreenCaptureModule','UnityEngine.ImageConversionModule','UnityEngine.AudioModule','UnityEngine.IMGUIModule','UnityEngine.InputLegacyModule','UnityEngine.UI','UnityEngine.UIModule','UnityEngine.TextRenderingModule','UnityEngine.TextCoreModule','Unity.TextMeshPro') | ForEach-Object {"/reference:$m\$_.dll"}
& $csc /nologo /codepage:65001 /target:library /nostdlib /noconfig $refs "/out:$m\DreamCN.dll" DreamCN.cs DreamOverlay.cs
if($LASTEXITCODE){throw 'Compilation failed'}
[void][Reflection.Assembly]::LoadFrom("$PWD\Mono.Cecil.dll")
$helper=[Mono.Cecil.ModuleDefinition]::ReadModule("$m\DreamCN.dll")
function Get-Hook($name){$module.ImportReference(($helper.GetType('DreamCN').Methods | Where-Object Name -eq $name))}
$op=[Mono.Cecil.Cil.OpCodes]
foreach($name in 'Unity.TextMeshPro','Assembly-CSharp'){
$path="$m\$name.dll"
if(!(Test-Path "$path.original")){Copy-Item $path "$path.original"}
$resolver=[Mono.Cecil.DefaultAssemblyResolver]::new()
$resolver.AddSearchDirectory($m)
$params=[Mono.Cecil.ReaderParameters]::new()
$params.AssemblyResolver=$resolver
$module=[Mono.Cecil.ModuleDefinition]::ReadModule("$path.original",$params)
if($name -eq 'Unity.TextMeshPro'){
foreach($method in $module.GetType("TMPro.TMP_FontAsset").Methods){
foreach($ins in $method.Body.Instructions){
if($ins.Operand -is [Mono.Cecil.MethodReference] -and $ins.Operand.FullName -like "*FontEngine::LoadFontFace(UnityEngine.Font,System.Int32)"){
$ins.Operand=Get-Hook Load
}
}
}
foreach($pair in @('TMP_Text ParseInputText Setup','TMP_FontAsset TryAddCharacterInternal Allow')){
$type,$method,$hook=$pair.Split(' ')
$f=$module.GetType("TMPro.$type").Methods | Where-Object Name -eq $method
$il=$f.Body.GetILProcessor()
$i=$f.Body.Instructions[0]
$il.InsertBefore($i,$il.Create($op::Ldarg_0))
$il.InsertBefore($i,$il.Create($op::Call,(Get-Hook $hook)))
if($hook -eq 'Allow'){
$il.InsertBefore($i,$il.Create($op::Brtrue,$i))
$il.InsertBefore($i,$il.Create($op::Ldarg_2))
$il.InsertBefore($i,$il.Create($op::Ldnull))
$il.InsertBefore($i,$il.Create($op::Stind_Ref))
$il.InsertBefore($i,$il.Create($op::Ldc_I4_0))
$il.InsertBefore($i,$il.Create($op::Ret))
}
}
}else{
$count=0
foreach($type in $module.Types){foreach($f in $type.Methods){if(!$f.HasBody){continue}
foreach($i in $f.Body.Instructions){if($i.Operand -is [Mono.Cecil.MethodReference] -and $i.Operand.FullName -eq 'System.String UnityEngine.TextAsset::get_text()'){
$i.OpCode=$op::Call
$i.Operand=Get-Hook Read
$count++
}}}}
if($count -lt 2){throw 'Cannot find dialogue reader'}
}
$module.Write($path)
$module.Dispose()
}
$helper.Dispose()
[void][IO.Directory]::CreateDirectory("$d\DreamCN")
Copy-Item .\Xiaolai-Regular.ttf,.\Interface.tsv,.\TextAsset\*.txt "$d\DreamCN" -Force




