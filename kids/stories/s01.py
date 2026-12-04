TITLE="زينو والنجمة الصغيرة"
MUSIC_SEED=1
G=600
SCENES=[
 dict(kind="intro",fixed=4.8,bg="day",zoom=(1.25,1.0),chars={
   "fox":dict(x=470,act="wave"),"rabbit":dict(x=680,act="hop",seed=1),"turtle":dict(x=880,face=-1,act="wave")}),
 dict(speaker="narr",text="كان يا ما كان، في غابةٍ جميلة، ثعلبٌ صغيرٌ اسمه زينو.",bg="day",zoom=(1.0,1.15),cx=(600,700),
   chars={"fox":dict(x=(-80,560))}),
 dict(speaker="narr",text="وفي المساء، سقطت من السماء نجمةٌ صغيرة!",bg="night",zoom=(1.1,1.0),cx=(640,640),
   chars={"fox":dict(x=300,emo="surprised",look=1),"star":dict(x=(1000,820),y=(-250,430),trail=1,face=1,emo="surprised")},sparkle=None),
 dict(speaker="zeeno",text="يا إلهي! من أنتِ؟",bg="night",zoom=(1.25,1.35),cx=(600,620),cy=(380,390),
   chars={"fox":dict(x=420,emo="surprised",look=1),"star":dict(x=820,y=430,emo="sad")}),
 dict(speaker="star",text="أنا نجمةٌ صغيرة، وقعتُ من السماء، وأريدُ أن أعودَ إلى بيتي.",bg="night",zoom=(1.35,1.45),cx=(700,720),cy=(390,400),
   chars={"fox":dict(x=420,emo="sad",look=1),"star":dict(x=820,y=430,emo="sad",face=-1)}),
 dict(speaker="zeeno",text="لا تحزني يا نجمتي، سأساعدُكِ! هيا نُنادي أصدقاءنا!",bg="night",zoom=(1.3,1.1),cx=(620,640),
   chars={"fox":dict(x=420,emo="determined",act="jump",jh=35),"star":dict(x=820,y=430,emo="happy",face=-1)}),
 dict(speaker="narr",text="فجاء لولو الأرنب يقفز، وسلمى السلحفاة تمشي ببطء.",bg="night",zoom=1.0,cx=(640,640),
   chars={"fox":dict(x=300,face=1,act="wave"),"star":dict(x=560,y=450),"rabbit":dict(x=(1500,900),face=-1),"turtle":dict(x=(1700,1120),face=-1)}),
 dict(speaker="lulu",text="أنا أستطيعُ أن أقفز عاليًا!",bg="night",zoom=(1.2,1.3),cx=(780,800),
   chars={"fox":dict(x=300),"star":dict(x=560,y=450),"rabbit":dict(x=900,face=-1,act="jump",jh=90,seed=1),"turtle":dict(x=1120,face=-1)}),
 dict(speaker="salma",text="وأنا أحملُ النجمةَ على ظهري، فأنا قويّة.",bg="night",zoom=(1.2,1.3),cx=(980,1000),
   chars={"fox":dict(x=300),"star":dict(x=560,y=450),"rabbit":dict(x=900,face=-1),"turtle":dict(x=1120,face=-1,tilt=-0.2)}),
 dict(speaker="narr",text="وساروا معًا نحو التلّةِ العالية.",bg="night",zoom=1.0,cx=(700,1700),pad=0.8,
   chars={"fox":dict(x=(300,1300),emo="happy"),"rabbit":dict(x=(480,1480)),"turtle":dict(x=(700,1700)),"star":dict(x=(700,1700),y=(330,330),s=0.6)}),
 dict(speaker="lulu",text="كيف نصلُ إلى السماء؟ إنها عاليةٌ جدًا!",bg="night",zoom=(1.0,1.0),cx=1700,cy=(330,300),
   chars={"fox":dict(x=1300,emo="sad",look=0.5),"rabbit":dict(x=1480,emo="sad"),"turtle":dict(x=1700,emo="sad"),"star":dict(x=1700,y=330,s=0.6,emo="sad")}),
 dict(speaker="zeeno",text="سنتعاون! أنا أقفُ على سلمى، ولولو يقفُ عليّ.",bg="night",zoom=(1.0,0.8),cx=1700,cy=(300,280),
   chars={"turtle":dict(x=1700,emo="determined"),"fox":dict(x=(1300,1700),y=(600,478),act="idle",emo="determined"),"rabbit":dict(x=(1480,1700),y=(600,330),emo="determined"),"star":dict(x=(1700,1700),y=(330,170),s=0.6)}),
 dict(speaker="narr",text="وهكذا، بالتعاون، رفعوا النجمةَ نحو السماء.",bg="night",zoom=(0.8,0.7),cx=1700,cy=(280,250),sparkle=(1700,-100),
   chars={"turtle":dict(x=1700),"fox":dict(x=1700,y=478),"rabbit":dict(x=1700,y=330),"star":dict(x=1700,y=(170,-100),s=(0.6,1.0))}),
 dict(speaker="star",text="شكرًا يا أصدقائي! أنتم أجملُ أصدقاء!",bg="night",zoom=0.7,cx=1700,cy=250,
   chars={"turtle":dict(x=1700,act="wave"),"fox":dict(x=1700,y=478,act="wave"),"rabbit":dict(x=1700,y=330,act="wave"),"star":dict(x=1700,y=-100,s=1.0,emo="happy")}),
 dict(speaker="narr",text="وأضاءت النجمةُ الغابةَ كلها.",bg="dawn",zoom=(1.0,1.1),cx=(1000,800),cy=360,sparkle=(900,200),
   chars={"turtle":dict(x=1100,face=-1,act="wave"),"fox":dict(x=700,act="jump",jh=45),"rabbit":dict(x=900,act="jump",jh=95,seed=1),"star":dict(x=800,y=130,s=1.0)}),
 dict(speaker="zeeno",text="عندما نتعاونُ ونساعدُ بعضَنا، نفعلُ أشياءَ رائعة!",bg="day",zoom=(1.0,1.2),cx=(700,760),
   chars={"turtle":dict(x=1000,face=-1,act="wave"),"fox":dict(x=620,act="wave"),"rabbit":dict(x=810,act="hop",seed=2,face=-1)}),
 dict(kind="outro",fixed=7.0,bg="day",zoom=1.0,cx=640,chars={"fox":dict(x=380,act="wave"),"rabbit":dict(x=640,act="hop",seed=1),"turtle":dict(x=900,face=-1,act="wave")}),
]

THUMB_T=3.7
META=dict(title="زينو والنجمة الصغيرة | قصة للأطفال عن التعاون | أطفال الفردوس",
 description="قصة جميلة للأطفال: وجد الثعلب زينو نجمة صغيرة سقطت من السماء، وتعاون مع أصدقائه لولو الأرنب وسلمى السلحفاة ليعيدوها إلى بيتها.\n\nالدرس: عندما نتعاون ونساعد بعضنا نفعل أشياء رائعة.\n\nاشترك في قناة أطفال الفردوس لتصلك قصص جديدة كل أسبوع.\n\nKids story in Arabic about teamwork: Zeeno the fox and his friends help a little star get home.\n#أطفال #قصص_أطفال #كرتون #Atfal_Al_Firdaws",
 tags=["قصص اطفال","كرتون اطفال","قصة للأطفال","قصص عربية للأطفال","كرتون عربي","اطفال الفردوس","Arabic kids stories","Arabic cartoon","kids story","teamwork"])

SHORTS=[(2,4,"نجمة سقطت من السماء!"),(6,8,"أصدقاء زينو الجدد"),(10,12,"كيف نصل إلى السماء؟"),(13,15,"النجمة تعود إلى بيتها")]
