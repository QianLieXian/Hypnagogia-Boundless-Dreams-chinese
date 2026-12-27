using UnityEngine;
using TMPro;
using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine.TextCore.LowLevel;

public static class DreamCN {
 static readonly string[] files={"msyh.ttc","simhei.ttf","simkai.ttf"};
 static readonly string[] names={"Microsoft YaHei","SimHei","KaiTi"};
 static readonly TMP_FontAsset[] faces=new TMP_FontAsset[3];
 static readonly Font[] sources=new Font[3];
 static readonly string fontDir=Environment.GetFolderPath(Environment.SpecialFolder.Fonts);
 static bool busy;
 static readonly Dictionary<string,string> lines=new Dictionary<string,string>();

 public static FontEngineError Load(Font f,int size){
  for(int k=0;k<sources.Length;k++)
   if(sources[k] && f==sources[k])return FontEngine.LoadFontFace(Path.Combine(fontDir,files[k]),size);
  return FontEngine.LoadFontFace(f,size);
 }
 public static string Read(TextAsset asset){
  if(!asset)return "";
  string name=asset.name;
  if(Path.GetFileName(name)!=name)return asset.text;
  string value;
  if(lines.TryGetValue(name,out value))return value;
  string path=Path.Combine(Application.dataPath,"DreamCN/"+name+".txt");
  try{
   if(File.Exists(path)){value=File.ReadAllText(path);lines.Add(name,value);return value;}
  }catch(IOException e){Debug.LogWarning("[DreamCN] "+e.Message);}
  return asset.text;
 }
 // Keep the old serialized atlases readable, but never let the legacy engine write into them.
 public static bool Allow(TMP_FontAsset f){
  if(!f)return false;
  foreach(var a in faces)if(object.ReferenceEquals(f,a))return true;
  return false;
 }
 static TMP_FontAsset Create(int k){
  if(faces[k])return faces[k];
  if(k!=0 && !File.Exists(Path.Combine(fontDir,files[k])))return Create(0);
  int size=k==1?20:48;
  Font source=Font.CreateDynamicFontFromOSFont(names[k],size);
  if(!source)return k==0?null:Create(0);
  sources[k]=source;
  source.hideFlags=HideFlags.HideAndDontSave;
  TMP_FontAsset cn=TMP_FontAsset.CreateFontAsset(source,size,k==1?2:5,GlyphRenderMode.SDFAA,2048,2048,AtlasPopulationMode.Dynamic,true);
  if(!cn)return k==0?null:Create(0);
  faces[k]=cn;
  if(k==1)cn.atlasTexture.filterMode=FilterMode.Point;
  cn.name="DreamCN-"+names[k];
  cn.hideFlags=HideFlags.HideAndDontSave;
  cn.material.hideFlags=HideFlags.HideAndDontSave;
  cn.atlasTexture.hideFlags=HideFlags.HideAndDontSave;
  if(k!=0)cn.fallbackFontAssetTable=new List<TMP_FontAsset>{Create(0)};
  Debug.Log("[DreamCN] Created "+source.name);
  return cn;
 }
 public static void Setup(TMP_Text x){
  if(busy||string.IsNullOrEmpty(x.text))return;
  busy=true;
  try{
   DreamOverlay.StartOnce();
   string s=DreamOverlay.Translate(x.text);
   if(s!=x.text)x.text=s;
   bool zh=false;
   foreach(char c in s)if((c>=0x3000 && c<=0x9fff)||c>=0xff01){zh=true;break;}
   if(!zh||Allow(x.font))return;
   string n=x.font?x.font.name.ToLowerInvariant():"";
   int k=(n.Contains("pixel")||n.Contains("gameboy")||n.Contains("visitor")||n.Contains("pressstart"))?1:
    (n.Contains("sanafon")||n.Contains("rune")||n.Contains("umeboshi"))?2:0;
   var cn=Create(k);
   if(!cn)return;
   x.font=cn;
   if(s.StartsWith("© 2022 RAPTORSOFT",StringComparison.Ordinal)){
    x.enableWordWrapping=false;
    x.fontSizeMax=Mathf.Max(1,x.fontSize*0.85f);x.fontSizeMin=x.fontSizeMax*0.35f;
    x.enableAutoSizing=true;
   }else if(x.fontSize>0 && !x.enableAutoSizing){
    x.fontSizeMax=x.fontSize;x.fontSizeMin=x.fontSize*0.67f;x.enableAutoSizing=true;
   }
  }finally{busy=false;}
 }
}





