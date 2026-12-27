using UnityEngine;
using TMPro;
using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine.TextCore.LowLevel;

public static class DreamCN {
 static TMP_FontAsset cn;
 static Font source;
 public static string FontPath { get {return Path.Combine(Application.dataPath,"DreamCN/Xiaolai-Regular.ttf");} }
 static bool busy;
 static readonly List<TextMeshProUGUI> active=new List<TextMeshProUGUI>();
 static bool subscribed;
 static void BindCanvas(){
  if(!cn)return;
  for(int i=active.Count-1;i>=0;i--){
   var ui=active[i];
   if(!ui){active.RemoveAt(i);continue;}
   if(!ui.isActiveAndEnabled||ui.font!=cn)continue;
   var cr=ui.canvasRenderer;
   if(!cr||cr.materialCount<1)continue;
   var mat=cr.GetMaterial(0);
   if(!mat||mat.mainTexture!=cn.atlasTexture){
    var correct=ui.materialForRendering;
    cr.SetMaterial(correct && correct.mainTexture==cn.atlasTexture?correct:cn.material,0);
   }
   cr.SetTexture(cn.atlasTexture);
  }
 }
 static readonly Dictionary<string,string> lines=new Dictionary<string,string>();

 public static FontEngineError Load(Font f,int size){
  if(source && f==source)return FontEngine.LoadFontFace(FontPath,size);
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
  return cn && f==cn;
 }
 static TMP_FontAsset Create(){
  if(cn)return cn;
  source=new Font(FontPath);
  source.hideFlags=HideFlags.HideAndDontSave;
  cn=TMP_FontAsset.CreateFontAsset(source,48,5,GlyphRenderMode.SDFAA,4096,4096,AtlasPopulationMode.Dynamic,true);
  if(!cn)throw new InvalidOperationException("Cannot load Xiaolai-Regular.ttf");
  cn.name="DreamCN-Xiaolai";
  cn.hideFlags=cn.material.hideFlags=cn.atlasTexture.hideFlags=HideFlags.HideAndDontSave;
  var chars=new HashSet<char>();
  for(int i=32;i<127;i++)chars.Add((char)i);
  foreach(string path in Directory.GetFiles(Path.Combine(Application.dataPath,"DreamCN"))){
   if(!path.EndsWith(".txt")&&!path.EndsWith(".tsv"))continue;
   foreach(char c in File.ReadAllText(path))if(c>=128&&(c<0x334||c>0x338))chars.Add(c);
  }
  var arr=new char[chars.Count];chars.CopyTo(arr);
  string missing;
  cn.TryAddCharacters(new string(arr),out missing,false);
  Debug.Log("[DreamCN] "+cn.faceInfo.familyName+" glyphs="+chars.Count+" missing="+missing);
  return cn;
 }
 public static string LocalizeHUD(TMP_Text x,string s){
  if(x.transform.parent && x.transform.parent.name=="SaveLettersCanvas"){
   switch(x.name){
    case "s":return "存";
    case "v":return "档";
    case "n":return "中";
    case "a":case "i":case "g":return " ";
   }
  }
  return s;
 }
 public static void Setup(TMP_Text x){
  if(busy||string.IsNullOrEmpty(x.text))return;
  busy=true;
  try{
   DreamOverlay.StartOnce();
   string s=LocalizeHUD(x,DreamOverlay.Translate(x.text));
   if(s.StartsWith("<pos=80>按")){x.richText=true;x.alignment=TextAlignmentOptions.MidlineLeft;x.enableWordWrapping=false;}
   if(s!=x.text)x.text=s;
   bool zh=s=="???" || s.StartsWith("©");
   foreach(char c in s)if(c>=0x3000){zh=true;break;}
   if(!zh && !Allow(x.font))return;
   var face=Create();
   bool change=x.font!=face;
   if(change)x.font=face;
   if(!x.fontSharedMaterial || x.fontSharedMaterial.mainTexture!=face.atlasTexture){
    x.fontSharedMaterial=face.material;
    x.UpdateMeshPadding();
   }
   var ui=x as TextMeshProUGUI;
   if(ui){
    if(!subscribed){Canvas.willRenderCanvases+=BindCanvas;subscribed=true;}
    if(!active.Contains(ui))active.Add(ui);
    if(change)ui.SetMaterialDirty();
   }
   if(!change)return;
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





