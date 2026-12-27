using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.UI;
using TMPro;

public sealed class DreamOverlay : MonoBehaviour {
 static DreamOverlay live;
 static readonly Dictionary<string,string> map=new Dictionary<string,string>();
 static readonly Regex spaces=new Regex(@"\s+");
 static readonly Regex overlays=new Regex(@"[\u0334-\u0338]");
 static Font face;
 static bool started;
 public static void StartOnce(){
  if(started)return;
  started=true;
  try{
   foreach(var line in File.ReadAllLines(Path.Combine(Application.dataPath,"DreamCN/Interface.tsv"))){
    int t=line.IndexOf('\t');if(t>0)map[line.Substring(0,t)]=line.Substring(t+1).Replace("\\n","\n");
   }
   var obj=new GameObject("DreamCN captions");
   DontDestroyOnLoad(obj);
   live=obj.AddComponent<DreamOverlay>();
   face=new Font(DreamCN.FontPath);
   face.hideFlags=HideFlags.HideAndDontSave;
   Debug.Log("[DreamCN] UI entries: "+map.Count);
  }catch(Exception e){Debug.LogWarning("[DreamCN] "+e.Message);}
 }
 public static string Translate(string s){
  if(String.IsNullOrEmpty(s))return s;
  if(overlays.IsMatch(s))s=overlays.Replace(s,"");
  if(s.Length>10000)return s;
  string key=spaces.Replace(s.Trim()," ").ToLowerInvariant(),value;
  if(key.Length>=65){
    using(var sha=System.Security.Cryptography.SHA256.Create()){
     key="#"+BitConverter.ToString(sha.ComputeHash(Encoding.UTF8.GetBytes(key))).Replace("-","").ToLowerInvariant();
    }
  }
  return map.TryGetValue(key,out value)?value:s;
 }
 static readonly Dictionary<string,string> sounds=new Dictionary<string,string>(StringComparer.OrdinalIgnoreCase){
  {"sfx_creepy_voices","[隐约传来诡异的人声]"},{"sfx_demons_whispering","[恶魔在耳边低语]"},
  {"sfx_ghost_whispers","[幽灵窃窃私语]"},{"sfx_crying_child","[孩子的哭声]"},
  {"sfx_statueWhispers","[石像传出低语]"},{"sfx_alien_radiochatter","[无线电里传来听不懂的交谈声]"},
  {"sfx_monster_laugh","[怪物大笑]"},{"sfx_monster_laugh_short","[怪物短促地笑了一声]"},
  {"sfx_laugh_evil3_long","[阴森的笑声]"},{"sfx_laugh_evil3_spedup","[尖厉的笑声]"},
  {"sfx_laugh_evil3_spedup norm","[尖厉的笑声]"},{"sfx_monster_crying","[怪物呜咽]"},
  {"sfx_dog_whine","[小狗呜呜叫]"},{"sfx_uw_creature_cry","[水下传来一声哀鸣]"},
  {"sneeze","[打喷嚏声]"},{"sfx_breathing_creepy","[沉重的呼吸声]"},{"sfx_demon_breathing_fast","[急促的喘息声]"}
 };
 AudioSource[] emitters=new AudioSource[0];
 readonly HashSet<int> heard=new HashSet<int>();
 readonly HashSet<int> now=new HashSet<int>();
 float refresh,scan,until;
 bool enabledCaptions=true;
 string caption="";
 GUIStyle style;
 void Update(){
  if(Input.GetKeyDown(KeyCode.F8)){enabledCaptions=!enabledCaptions;caption=enabledCaptions?"声音提示已开启":"声音提示已关闭";until=Time.unscaledTime+1.5f;}
  if(Time.unscaledTime>=refresh){
   refresh=Time.unscaledTime+1.25f;
   emitters=FindObjectsOfType<AudioSource>();
   foreach(var tmp in FindObjectsOfType<TMP_Text>()){
    if(tmp && !String.IsNullOrEmpty(tmp.text) && tmp.text.Length<64){
     string tr=Translate(tmp.text);
     if(tr!=tmp.text)tmp.text=tr;
    }
   }
   foreach(var widget in FindObjectsOfType<Text>()){
    if(!widget||String.IsNullOrEmpty(widget.text)||widget.name=="DreamCN label")continue;
    string tr=Translate(widget.text);
    if(tr!=widget.text){widget.font=face;widget.resizeTextMaxSize=Math.Max(10,widget.fontSize);widget.resizeTextMinSize=Math.Max(7,widget.fontSize*2/3);widget.resizeTextForBestFit=true;widget.text=tr;}
   }
   foreach(var img in FindObjectsOfType<Image>()){
    if(img&&img.sprite)Controls(img,img.sprite.texture,img.sprite.rect.width);
   }
   foreach(var img in FindObjectsOfType<RawImage>()){
    if(img&&img.texture)Controls(img,img.texture,img.texture.width*img.uvRect.width);
   }
  }
  if(!enabledCaptions||Time.unscaledTime<scan)return;
  scan=Time.unscaledTime+0.12f;
  now.Clear();
  foreach(var a in emitters){
   if(!a||!a.isPlaying||a.mute||a.volume<0.01f||!a.clip)continue;
   string label;
   if(!sounds.TryGetValue(a.clip.name,out label))continue;
   if(a.spatialBlend>0.5f&&Camera.main&&Vector3.Distance(a.transform.position,Camera.main.transform.position)>a.maxDistance)continue;
   int id=a.GetInstanceID()^a.clip.GetInstanceID();
   now.Add(id);if(heard.Contains(id))continue;
   caption=label;until=Time.unscaledTime+Mathf.Clamp(a.clip.length,2f,5f);
  }
  heard.Clear();heard.UnionWith(now);
 }
 void OnGUI(){
  if(!face||Time.unscaledTime>=until)return;
  if(style==null){style=new GUIStyle(GUI.skin.label);style.alignment=TextAnchor.MiddleCenter;style.font=face;style.normal.textColor=Color.white;}
  style.fontSize=Mathf.Clamp(Screen.height/34,15,44);
  var rect=new Rect(0,Screen.height*0.07f,Screen.width,style.fontSize*1.7f);
  GUI.depth=-200;
  Color old=GUI.color;GUI.color=new Color(0,0,0,0.72f);GUI.DrawTexture(rect,Texture2D.whiteTexture);GUI.color=Color.white;GUI.Label(rect,caption,style);GUI.color=old;
 }
 static void Controls(Graphic g,Texture tex,float w){
  if(!tex||(tex.name!="controls_image_sheet"&&tex.name!="controls_image")||g.transform.Find("DreamCN keys"))return;
  RectTransform root=Child(g.rectTransform,"DreamCN keys",0,0,1,1);
  if(g is Image && ((Image)g).preserveAspect && g.rectTransform.rect.height>0){
   float scale=(w/tex.height)/(g.rectTransform.rect.width/g.rectTransform.rect.height);
   if(scale<1){root.anchorMin=new Vector2((1-scale)/2,0);root.anchorMax=new Vector2((1+scale)/2,1);}
   else{root.anchorMin=new Vector2(0,(1-1/scale)/2);root.anchorMax=new Vector2(1,(1+1/scale)/2);}
  }
  int n=w>1500?2:1;
  for(int i=0;i<n;i++){
   var r=Child(root,"keys",(float)i/n,0,(i+1f)/n,1);
   Label(r,47,268,130,53,"冲刺");Label(r,858,135,136,95,"按住\n放大");
   Label(r,867,276,137,55,"蹲下");Label(r,777,449,164,48,"互动");
   Label(r,876,534,122,54,"跳跃");Label(r,45,607,223,53,"移动／选择");
   Label(r,414,607,132,52,"暂停");Label(r,748,637,151,51,"转动视角");
  }
  Debug.Log("[DreamCN] controls: "+tex.name);
 }
 static RectTransform Child(RectTransform parent,string label,float x,float y,float right,float top){
  var r=new GameObject(label,typeof(RectTransform)).GetComponent<RectTransform>();
  r.SetParent(parent,false);r.anchorMin=new Vector2(x,y);r.anchorMax=new Vector2(right,top);r.offsetMin=r.offsetMax=Vector2.zero;return r;
 }
 static void Label(RectTransform parent,int x,int y,int w,int h,string text){
  var r=Child(parent,"key",x/1024f,1-(y+h)/768f,(x+w)/1024f,1-y/768f);
  var bg=r.gameObject.AddComponent<Image>();bg.raycastTarget=false;bg.color=new Color32(23,21,32,255);
  var label=Child(r,"DreamCN label",0.03f,0.04f,0.97f,0.96f).gameObject.AddComponent<Text>();
  label.raycastTarget=false;label.font=face;label.alignment=TextAnchor.MiddleCenter;label.fontStyle=FontStyle.Bold;
  label.resizeTextMinSize=5;label.resizeTextMaxSize=38;label.resizeTextForBestFit=true;label.text=text;
 }
}





