using UnityEngine;
using TMPro;
using System;
using System.IO;
using System.Collections.Generic;
public static class DreamCN {

 public static UnityEngine.TextCore.LowLevel.FontEngineError Load(Font f,int size){
 if(source && f==source)return UnityEngine.TextCore.LowLevel.FontEngine.LoadFontFace(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Fonts),"msyh.ttc"),size);
 return UnityEngine.TextCore.LowLevel.FontEngine.LoadFontFace(f,size);
 }
 static TMP_FontAsset cn;
 static Font source;
 static bool busy;
 static Dictionary<string,string> lines=new Dictionary<string,string>();
 public static string Read(TextAsset asset){
 string path=Path.Combine(Application.dataPath,"DreamCN/"+asset.name+".txt");
 if(Path.GetFileName(asset.name)==asset.name && File.Exists(path)){
 if(!lines.ContainsKey(path)) lines[path]=File.ReadAllText(path);
 return lines[path];}
 return asset.text;
 }
 public static bool Allow(TMP_FontAsset f){return object.ReferenceEquals(f,cn);}
 public static void Setup(TMP_Text x){
 if(busy||string.IsNullOrEmpty(x.text))return;
 busy=true;
 try{
 string s=x.text;
 // Strip unsupported overlays only after the dialogue parser has resolved the speaker.
 if(System.Text.RegularExpressions.Regex.IsMatch(s,@"[\u0334-\u0338]")){
 s=System.Text.RegularExpressions.Regex.Replace(s,@"[\u0334-\u0338]","");
 x.text=s;
 }
 bool zh=false;foreach(char c in s)if(c>=0x3000 && c<=0x9fff){zh=true;break;}
 if(!zh)return;
 if(!cn){
 source=Font.CreateDynamicFontFromOSFont(new string[]{"Microsoft YaHei","SimHei","SimSun"},48);
 source.hideFlags=HideFlags.HideAndDontSave;
 cn=TMP_FontAsset.CreateFontAsset(source,48,5,UnityEngine.TextCore.LowLevel.GlyphRenderMode.SDFAA,2048,2048,AtlasPopulationMode.Dynamic,true);
 if(!cn){Debug.LogError("[DreamCN] Font unavailable");return;}cn.hideFlags=HideFlags.HideAndDontSave;
 cn.material.hideFlags=HideFlags.HideAndDontSave;
 cn.atlasTexture.hideFlags=HideFlags.HideAndDontSave;
 Debug.Log("[DreamCN] Created "+source.name);
 }
 if(x.font!=cn){
 x.font=cn;
 if(x.fontSize>0 && !x.enableAutoSizing){x.fontSizeMax=x.fontSize;x.fontSizeMin=x.fontSize*0.67f;x.enableAutoSizing=true;}
 }
 }finally{busy=false;}
 }
}


