TITLE="سلمى والسباق الكبير"
MUSIC_SEED=3
THUMB_T=3.7
META=dict(title="سلمى والسباق الكبير | قصة للأطفال عن الصبر واللطف | أطفال الفردوس",
 description="أقام الأصدقاء سباقًا في الغابة. ضحك لولو من بطء سلمى السلحفاة، لكن النهاية كانت مفاجئة!\\n\\nالدرس: لا نسخر من أحد، وأجمل ما في الصداقة أن نساعد بعضنا.\\n\\nاشترك في قناة أطفال الفردوس لتصلك قصص جديدة كل أسبوع.\\n\\nArabic kids story about kindness and patience.\\n#أطفال #قصص_أطفال #كرتون #Atfal_Al_Firdaws",
 tags=["قصص اطفال","كرتون اطفال","قصة عن الصبر","قصص عربية للأطفال","كرتون عربي","اطفال الفردوس","Arabic kids stories","kindness story for kids","Arabic cartoon"])
SCENES=[
 dict(kind="intro",fixed=4.8,bg="day",zoom=(1.25,1.0),chars={"fox":dict(x=470,act="wave"),"rabbit":dict(x=680,act="hop",seed=1),"turtle":dict(x=880,face=-1,act="wave")}),
 dict(speaker="narr",text="في يومٍ جميل، قرّر أصدقاء الغابة أن يقيموا سباقًا كبيرًا.",bg="day",zoom=(1.0,1.15),cx=(640,700),chars={"fox":dict(x=(-100,380),act="idle"),"rabbit":dict(x=(1400,700),face=-1),"turtle":dict(x=(1700,1000),face=-1)}),
 dict(speaker="zeeno",text="الجميعُ جاهز؟ سنركضُ حتى الشجرةِ الكبيرة!",bg="day",zoom=(1.2,1.3),cx=(480,520),chars={"fox":dict(x=380,act="jump",jh=40),"rabbit":dict(x=700,face=-1),"turtle":dict(x=1000,face=-1)}),
 dict(speaker="lulu",text="هاها! سلمى بطيئةٌ جدًا، سأفوزُ أنا بالتأكيد!",bg="day",zoom=(1.3,1.35),cx=(780,800),chars={"fox":dict(x=380),"rabbit":dict(x=700,face=-1,act="jump",jh=60,seed=1),"turtle":dict(x=1000,face=-1,emo="sad")}),
 dict(speaker="salma",text="سأحاولُ بقدرِ ما أستطيع، ولن أستسلم.",bg="day",zoom=(1.3,1.35),cx=(1000,1000),chars={"fox":dict(x=380),"rabbit":dict(x=700,face=-1),"turtle":dict(x=1000,face=-1,emo="determined")}),
 dict(speaker="narr",text="وانطلق السباق! ركض لولو بسرعةٍ كبيرة، وسلمى تمشي بهدوء.",bg="day",zoom=1.0,cx=(640,1700),pad=0.8,chars={"rabbit":dict(x=(700,2300)),"fox":dict(x=(380,1500)),"turtle":dict(x=(1000,1450))}),
 dict(speaker="narr",text="وفجأة، تعثّر لولو وسقط على الأرض، وآلمته قدمُه.",bg="dawn",zoom=(1.0,1.3),cx=(1700,1800),chars={"rabbit":dict(x=2300,emo="sad",tilt=0.3),"fox":dict(x=1500,face=-1,emo="surprised"),"turtle":dict(x=1450,emo="surprised")}),
 dict(speaker="lulu",text="آه! قدمي تؤلمني، لا أستطيعُ أن أكمل.",bg="dawn",zoom=(1.3,1.4),cx=(2200,2200),chars={"rabbit":dict(x=2300,emo="sad",tilt=0.3),"fox":dict(x=1500,face=1),"turtle":dict(x=(1450,1900))}),
 dict(speaker="salma",text="لا تخف يا لولو، سأبقى معك، ونكمل السباق معًا.",bg="dawn",zoom=(1.3,1.35),cx=(2100,2150),chars={"rabbit":dict(x=2300,emo="sad"),"turtle":dict(x=(1900,2140),emo="happy"),"fox":dict(x=(1500,1900))}),
 dict(speaker="lulu",text="سامحيني يا سلمى، لم يكن جميلًا أن أضحكَ منكِ.",bg="dawn",zoom=(1.35,1.4),cx=(2200,2200),chars={"rabbit":dict(x=2300,emo="sad",look=-1),"turtle":dict(x=2140),"fox":dict(x=1900)}),
 dict(speaker="zeeno",text="الأجملُ أن نصلَ جميعًا معًا، فنحنُ أصدقاء!",bg="day",zoom=(1.0,1.1),cx=(2200,2300),chars={"rabbit":dict(x=2300,act="hop",seed=1),"turtle":dict(x=2140,act="wave"),"fox":dict(x=1900,act="jump",jh=40)}),
 dict(speaker="narr",text="ووصل الأصدقاءُ الثلاثةُ إلى الشجرةِ الكبيرة، وهم يضحكون بسعادة.",bg="day",zoom=(1.0,1.2),cx=(2300,2500),pad=0.8,chars={"rabbit":dict(x=(2300,2750),act="hop",seed=1),"turtle":dict(x=(2140,2650)),"fox":dict(x=(1900,2550))}),
 dict(speaker="salma",text="الصبرُ واللطفُ يجعلان كلَّ شيءٍ أجمل. إلى اللقاء!",bg="day",zoom=(1.3,1.4),cx=(2600,2600),chars={"rabbit":dict(x=2750,act="wave"),"turtle":dict(x=2650,act="wave"),"fox":dict(x=2550,act="wave")}),
 dict(speaker="chorus",text="الصبرُ جميلٌ، الصبرُ جميل",song=True,fixed=4.61,bg="day",zoom=(1.0,1.15),cx=(2550,2600),chars={"rabbit":dict(x=2750,seed=1),"turtle":dict(x=2650,face=-1),"fox":dict(x=2550)}),
 dict(speaker="chorus",text="نمشي معًا، نمشي معًا",song=True,fixed=4.61,bg="day",zoom=(1.0,1.15),cx=(2570,2620),chars={"rabbit":dict(x=2750,seed=1),"turtle":dict(x=2650,face=-1),"fox":dict(x=2550)}),
 dict(speaker="chorus",text="الصديقُ الطيّبُ أجملُ هديّة",song=True,fixed=4.61,bg="day",zoom=(1.0,1.15),cx=(2590,2640),chars={"rabbit":dict(x=2750,seed=1),"turtle":dict(x=2650,face=-1),"fox":dict(x=2550)}),
 dict(kind="outro",fixed=7.0,bg="day",zoom=1.0,cx=640,chars={"fox":dict(x=380,act="wave"),"rabbit":dict(x=640,act="hop",seed=1),"turtle":dict(x=900,face=-1,act="wave")}),
]

SHORTS=[(2,4,"من سيفوز بالسباق؟"),(5,6,"سقط لولو!"),(7,9,"سلمى تساعد لولو"),(10,12,"وصلوا معًا"),(13,15,"أغنية الصبر")]
