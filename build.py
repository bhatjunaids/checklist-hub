#!/usr/bin/env python3
"""Build index.html = the UP SPMU Gunvatta + Balvatika page (src/upspmu-base.html,
copied from upspmu.github.io/new-checklist) + a third app for the School Inspection
Questionnaire. Edit the INSPECTION data below, then run:  python3 build.py
"""
import html, re, pathlib

ROOT = pathlib.Path(__file__).parent
BASE = (ROOT / "src" / "upspmu-base.html").read_text(encoding="utf-8")
E = html.escape

# ---------------------------------------------------------------- indicators
# id -> (short name, long name)
IND = {
    "visit":  ("Inspections", "Inspections and teaching running"),
    "kk":     ("Kayakalp saturation", "Kayakalp saturation (19 parameters)"),
    "wash":   ("Basic WASH", "Drinking water and functional toilets"),
    "cg":     ("Composite grant use", "Composite grant utilisation"),
    "mdm":    ("MDM as per norm", "MDM served as per norm"),
    "milk":   ("Milk on Wednesday", "Milk distributed on Wednesday"),
    "uptake": ("MDM uptake", "MDM uptake (today and 3-day)"),
    "inputs": ("MDM inputs", "MDM inputs up to date"),
    "lep":    ("PM SHRI LEP TLM", "PM SHRI: LEP TLM in use"),
    "sports": ("PM SHRI sports", "PM SHRI: sports material in use"),
    "tatt":   ("Teacher attendance", "Teacher attendance"),
    "tb":     ("Textbooks", "Textbooks distributed as per norm"),
    "ut":     ("Unit test", "Unit test held and coverage"),
    "toll":   ("Toll-free number", "Toll-free number displayed"),
    "sc":     ("Smart class", "Smart class: available → functional → used"),
    "ict":    ("ICT lab", "ICT lab: available → functional → used"),
    "arp":    ("ARP / SRG support", "ARP / SRG feedback to teachers"),
    "dbt":    ("DBT coverage", "DBT coverage"),
    "nipun":  ("NIPUN timeline", "Expected NIPUN timeline"),
}

def Q(n, en, hi, typ, cls="", opts="", ind=(), flags=(), **data):
    return dict(n=n, en=en, hi=hi, typ=typ, cls=cls, opts=opts, ind=list(ind), flags=list(flags), data=data)

def B(cond, *items):
    return ("branch", cond, list(items))

def LANE(title, *items):
    return ("lane", title, list(items))

YN = ("Yes / No", "t-yn")
NUM = ("Numeric", "")
AUTO = ("Auto-filled", "")
PHOTO = ("Photo", "t-photo")
TEXT = ("Descriptive", "")
MONTH = ("Month-year", "")
TICK = ("Tick box", "t-yn")
REASON_HW = ("Power supply disrupted · Technical problem / equipment (LED / Smart TV / Projector / PC / UPS) faulty · "
             "Network / Wi-Fi not working · Equipment not yet installed · Room locked / cleaning in progress · "
             "Material stolen (LED / Smart TV) · Instructions given, use not started yet · Vandalised by miscreants · "
             "Not installed by the agency · Other")
HOURS = "0–1 hours · 1–2 hours · 2–3 hours · more than 3 hours"

KK = [  # 19 Kayakalp parameters (rows 11–29)
 ("Safe, clean drinking water with an adequate facility (India Mark-2 hand pump, or a piped connection from Jal Nigam or another agency)", "क्या विद्यालय में सुरक्षित एवं स्वच्छ पेयजल की समुचित सुविधा है? (इंडिया मार्क-2 हैंड पंप या जल निगम अथवा किसी अन्य संस्था द्वारा पेयजल का पाइप वाटर कनेक्शन हो)"),
 ("Running-water connection with a submersible pump and water tank", "क्या विद्यालय में सबमर्शिबल पंप एवं वाटर टैंक के साथ रनिंग वाटर कनेक्शन की व्यवस्था है?"),
 ("Functional, usable toilet (latrine) for boys", "क्या बालकों के लिये क्रियाशील एवं प्रयोग योग्य शौचालय (लैट्रिन) उपलब्ध है?"),
 ("Usable, functional toilet (latrine) for girls", "क्या बालिकाओं के लिये प्रयोग योग्य एवं क्रियाशील शौचालय (लैट्रिन) उपलब्ध है?"),
 ("Usable, functional urinal for boys", "क्या बालकों के लिये प्रयोग योग्य एवं क्रियाशील मूत्रालय (यूरिनल) उपलब्ध है?"),
 ("Usable, functional urinal for girls", "क्या बालिकाओं के लिये प्रयोग योग्य एवं क्रियाशील मूत्रालय (यूरिनल) उपलब्ध है?"),
 ("Continuous tap-water supply to all toilets and urinals", "क्या विद्यालय के सभी शौचालयों एवं मूत्रालयों में निरंतर नल-जल आपूर्ति की समुचित व्यवस्था है?"),
 ("Proper tiles fitted neatly in all toilets and urinals", "क्या सभी शौचालयों एवं मूत्रालयों में सुव्यवस्थित रूप से समुचित टाइल्स लगे हुए है?"),
 ("Disabled-friendly toilet built for children with disabilities", "क्या विद्यालय में दिव्यांग बच्चों के लिये दिव्यांग मैत्रिक शौचालय निर्मित है?"),
 ("Enough functional group handwashing units (one tap per 10–12 children, on a continuous water supply)", "क्या विद्यालय में पर्याप्त संख्या में क्रियाशील ग्रुप हैण्डवाशिंग यूनिट की सुविधा उपलब्ध है? (प्रति 10-12 बच्चों पर अविरल जल आपूर्ति से जुड़ी एक टोंटी के साथ हो)"),
 ("Classroom floor of marble / Kota stone or strong tiles", "क्या कक्षा-कक्ष की फर्श मार्बल/कोटा स्टोन अथवा मजबूत टाइल्सयुक्त है?"),
 ("Blackboard / greenboard in every classroom unbroken, at the right height and well painted black", "क्या प्रत्येक कक्षा-कक्ष में ब्लैक बोर्ड/ग्रीन बोर्ड टूट-फूट रहित, उचित उँचाई पर काले रंग से अच्छी तरह रंगा हुआ है?"),
 ("Desks and benches for all children in all classes", "क्या सभी कक्षाओं के सभी बच्चों के पठन-पाठन के लिये डैस्क और बैंच उपलब्ध है ?"),
 ("Kitchen built with a pucca floor and roof, walls painted", "क्या विद्यालय के रसोईघर पक्के फर्श, छत एवं दीवारों की रंगाई-पोताई के साथ निर्मित है?"),
 ("School campus and classroom walls painted", "क्या विद्यालय परिसर एवं कक्षा-कक्ष की दीवारें रंगाई-पुताई से सुसज्जित है?"),
 ("Ramp outside classrooms for children with disabilities: 1:12 slope, no obstruction, with railing", "क्या कक्षा के बाहर दिव्यांगों के लिये 1:12 के अनुपात में उचित ढाल, अवरोध रहित, रेलिंग युक्त रैम्प निर्मित है?"),
 ("Campus fully enclosed by a boundary wall, with a main gate", "क्या विद्यालय परिसर पूर्ण रूप से चाहरदीवारी से घिरा हुआ एवं मुख्य द्वार से युक्त है?"),
 ("Lights and fans with electricity supply and safe wiring in all classrooms", "क्या समस्त कक्षा-कक्षों में विद्युत आपूर्ति और सुरक्षित वायरिंग के साथ लाइट व पंखे लगे हुए हैं?"),
 ("Electricity connection and supply working smoothly", "क्या विद्यालय मे विद्युत संयोजन एवं विद्युत आपूर्ति सुचारू रूप से है?"),
]

LEP_RATE = [
 ("Available TLM is used regularly", "विद्यालय में उपलब्ध टी. एल. एम. का नियमित रूप से उपयोग किया जा रहा है।"),
 ("Teachers use TLM effectively in their teaching", "शिक्षक अपने शिक्षण कार्य में टी. एल. एम. का प्रभावी प्रयोग कर रहे हैं।"),
 ("Children also do learning activities through TLM", "बच्चों द्वारा भी टी.एल.एम. के माध्यम से सीखने की गतिविधियाँ की जा रही हैं।"),
 ("TLM is used relevantly by subject and class", "टी.एल.एम. का उपयोग विषयवार और कक्षा अनुसार प्रासंगिक रूप से किया जा रहा है।"),
 ("TLM use has increased children’s interest and participation in learning", "टी.एल.एम. के उपयोग से बच्चों में सीखने की रुचि और सहभागिता बढ़ी है।"),
]

def lab_block(p, name, hi_av, ind):
    """Smart class / ICT lab block: available → functional → used/hours | reasons."""
    a, f, u, h, r = [f"3.{p+i}" for i in range(5)]
    return [
        Q(a, f"Is {name} available in the school?" if name == "a smart class" else "Has an ICT lab been set up in the school?",
          hi_av, *YN, opts="Yes · No", ind=[ind], flags=[("f-key", "Decides later flow")], k="1"),
        B(f"If {a} = Yes",
          Q(f, "Is it functional?", "क्या क्रियाशील है ?", *YN, opts="Yes · No", ind=[ind], flags=[("f-key", "Decides later flow")], k="1"),
          B(f"If {f} = Yes",
            Q(u, f"Is the {'smart class' if 'smart' in name else 'ICT lab'} being used properly in teaching?",
              "क्या स्मार्ट क्लास का शिक्षण में समुचित उपयोग किया जा रहा है?" if "smart" in name else "क्या ICT लैब का शिक्षण में समुचित उपयोग किया जा रहा है?",
              *YN, opts="Yes · No", ind=[ind], k="1"),
            Q(h, f"Average hours of {'smart-class' if 'smart' in name else 'ICT-lab'} use",
              "स्मार्ट क्लास का औसत उपयोग कितने घंटे किया जा रहा है?" if "smart" in name else "ICT लैब का औसत उपयोग कितने घंटे किया जा रहा है?",
              "Dropdown", "", opts=HOURS, ind=[ind], k="1")),
          B(f"If {f} = No",
            Q(r, "Why is it not functional?", "क्या क्रियाशील है ? — नहीं (कारण)", "Dropdown", "t-multi", opts=REASON_HW,
              ind=[ind], flags=[("f-opt", "10 reason rows in the sheet, shown here as one question")], k="1"))),
    ]

SECTIONS = [
 dict(step="00", title="School profile and start of inspection", meta="Rows 1–7 of the sheet", items=[
   Q("P1", "School name", "स्कूल का नाम", *AUTO, opts="From the school master (UDISE)", ind=["visit"], k="1"),
   Q("P2", "School address", "स्कूल का पता", *AUTO),
   Q("P3", "School type", "स्कूल का प्रकार", *AUTO, opts="Primary · Upper Primary · Composite", flags=[("f-det", "Dashboard filter")]),
   Q("P4", "Total teachers", "कुल अध्यापक", *AUTO),
   Q("P5", "Total students", "कुल विद्यार्थी", *AUTO),
   Q("P6", "Is teaching going on in the school?", "क्या स्कूल में शिक्षण कार्य चल रहा है ?", *TICK, ind=["visit"],
     flags=[("f-ups", "No branch defined for “not running” — see open points")], k="1"),
   Q("P7", "Take a photo of the school", "स्कूल की फोटो खीचे", *PHOTO),
 ]),
 dict(step="01", title="Section 1 · School (Kayakalp) inspection", meta="Rows 8–34", items=[
   LANE("1.1–1.19 · How many of the 19 Kayakalp parameters are saturated? (tick each one that is saturated)",
        *[Q(f"1.{i+1}", en, hi, *TICK, ind=["kk"], k="1") for i, (en, hi) in enumerate(KK)]),
   Q("1.20", "Is safe, clean drinking water available in the school?", "क्या विद्यालय में शुद्ध एवं सुरक्षित पेयजल की व्यवस्था  उपलब्ध है  ?",
     *YN, opts="Yes · No", ind=["wash"], flags=[("f-det", "No → remark"), ("f-ups", "Overlaps 1.1")], k="1"),
   Q("1.21", "Is a functional toilet available for boys?", "क्या विद्यालय  में बालकों हेतु  क्रियाशील शौचालय उपलब्ध है ?",
     *YN, opts="Yes · No", ind=["wash"], flags=[("f-ups", "Overlaps 1.3")], k="1"),
   Q("1.22", "Is a functional toilet available for girls?", "क्या विद्यालय  में बालिकाओं हेतु  क्रियाशील शौचालय उपलब्ध है ?",
     *YN, opts="Yes · No", ind=["wash"], flags=[("f-ups", "Overlaps 1.4")], k="1"),
   Q("1.23", "Status of use of the composite grant", "विद्यालय   में कंपोजिट ग्रांट में दी गयी धनराशी  का उपयोग की स्थिति ?",
     "Numeric × 3", "", opts="Amount available · Amount spent · Balance", ind=["cg"], k="1"),
   Q("1.24", "Did the head teacher / teachers say the Gram Pradhan supported Operation Kayakalp?",
     "क्या विद्यालय के प्रधानाचार्य / अध्यापक द्वारा आपरेशन कायाकल्प में ग्राम प्रधान के सहयोग की बात कही गयी है?", *YN, opts="Yes · No"),
 ]),
 dict(step="02", title="Section 2 · Mid-day meal", meta="Rows 36–49", items=[
   Q("2.1", "Do all students get the mid-day meal served properly and in the prescribed quantity?",
     "क्या विद्यालय के सभी छात्र –छात्राओं  को मध्यान्ह  भोजन   उचित व्यवस्था  के साथ और निर्धारित मात्रा परोसा जाता है", *YN,
     opts="Yes · No", ind=["mdm"], flags=[("f-det", "No → remark")], k="1"),
   Q("2.2", "Is milk distributed to all students every Wednesday?", "क्या विद्यालय के सभी छात्र –छात्राओं  को प्रत्येक बुधवार को दूध का वितरण किया जा रहा है",
     *YN, opts="Yes · No", ind=["milk"], k="1"),
   Q("2.3", "Total students recorded in the MDM register", "मध्यान्ह  भोजन   पंजिका में दर्ज  कुल छात्र –छात्राओं  की संख्या",
     "Numeric + photo", "t-photo", ind=["uptake"], k="1"),
   Q("2.4", "Total students who ate the mid-day meal today (if children are not available, photograph the register)",
     "मध्यान्ह  भोजन   ग्रहण करने वाले  कुल छात्र –छात्राओं  की संख्या (यदि छात्र –छात्राए उपलब्ध  नहीं है तो पंजिका की फोटो ले )",
     "Numeric + photo", "t-photo", ind=["uptake"], k="1"),
   Q("2.5", "Students who ate the mid-day meal on each of the last three days", "गत पिछले तीन दिवस में मध्यान्ह  भोजन   ग्रहण करने वाले  कुल छात्र –छात्राओं की संख्या",
     "Numeric × 3", "", opts="Day 1 · Day 2 · Day 3", ind=["uptake"], k="1"),
   Q("2.6", "Who runs the mid-day meal in the school?", "विद्यालय में मध्याह्न भोजन का सञ्चालन किसके द्वारा किया जा रहा है",
     "Single choice", "", opts="School · NGO", flags=[("f-key", "Decides later flow")]),
   B("If 2.6 = School",
     Q("2.7", "Is the cook’s honorarium being paid?", "क्या रसोइया का मानदेय भुगतान किया जा रहा है ?", *YN, opts="Yes · No",
       ind=["inputs"], mdm="school", k="1"),
     B("If 2.7 = Yes",
       Q("2.8", "Up to which month has the cook’s honorarium been paid?", "रसोइया के मानदेय का भुगतान किस माह तक किया जा चुका है", *MONTH,
         ind=["inputs"], mdm="school", k="1")),
     Q("2.9", "Is conversion cost available in the school?", "क्या विद्यालय में परिवर्तन लागत की उपलब्धता है ?", *YN, opts="Yes · No",
       ind=["inputs"], flags=[("f-det", "No → remark")], mdm="school", k="1"),
     B("If 2.9 = Yes",
       Q("2.10", "Up to which month is conversion cost available?", "विद्यालय में परिवर्तन लागत की उपलब्धता किस माह तक किया जा चुका है", *MONTH,
         ind=["inputs"], mdm="school", k="1")),
     Q("2.11", "Is enough food grain available in the school?", "क्या विद्यालय में पर्याप्त मात्रा में खाद्यान्न उपलब्ध है ?", *YN, opts="Yes · No",
       ind=["inputs"], flags=[("f-det", "No → remark")], mdm="school", k="1"),
     B("If 2.11 = Yes",
       Q("2.12", "Up to which month is food grain available?", "विद्यालय में खाद्यान्न की उपलब्धता किस माह तक किया जा चुका है", *MONTH,
         ind=["inputs"], mdm="school", k="1"))),
 ]),
 dict(step="2B", title="PM SHRI block · LEP TLM and sports", meta="Rows 50–67 · sits inside Section 2 in the sheet", items=[
   Q("2.13", "Is your school a PM SHRI school?", "क्या आपका विद्यालय पी. एम. श्री. विद्यालय है?", *YN, opts="Yes · No",
     flags=[("f-key", "Decides later flow"), ("f-det", "No → remark")]),
   B("If 2.13 = Yes",
     Q("2.14", "Is the TLM provided under LEP in PM SHRI schools being used?", "पी.एम. श्री विद्यालयों में एल.ई.पी. के अन्तर्गत उपलब्ध कराये जा रहे टी.एल.एम. का उपयोग किया जा रहा है?",
       *YN, opts="Yes · No", ind=["lep"], flags=[("f-key", "Decides later flow")], pm="1", k="1"),
     B("If 2.14 = Yes",
       *[Q(f"2.{15+i}", en, hi, "Dropdown", "", opts="Options not given in the sheet", ind=["lep"],
           flags=[("f-ups", "Rating scale to define")], pm="1", k="1") for i, (en, hi) in enumerate(LEP_RATE)]),
     B("If 2.14 = No",
       Q("2.20", "Why is the TLM not being used?", "प्रयोग न होने का कारण", "Dropdown", "t-multi",
         opts="TLM available but not being used · TLM not available · Teachers found to use TLM too little · "
              "TLM received under LEP not used correctly · Other",
         ind=["lep"], flags=[("f-opt", "5 reason rows in the sheet, shown here as one question")], pm="1", k="1")),
     Q("2.21", "Is the sports material bought from the PM SHRI sports grant available and used by children regularly and effectively?",
       "पी.एम. श्री विद्यालयों में स्पोर्ट्स ग्रांट मद में अवमुक्त धनराशि से क्रय की गई स्पोर्ट्स सामग्री का बच्चों द्वारा प्रयोग कराया जा रहा है? — क्या विद्यालय में खेल सामग्री उपलब्ध है और उसका नियमित एवं प्रभावी उपयोग कराया जा रहा है?",
       *YN, opts="Yes · No", ind=["sports"], pm="1", k="1"),
     Q("2.22", "Details of sports material (e.g. chess, football)", "स्पोर्ट्स सामग्री का विवरण (जैसे- शतरंज, फुटबॉल) भरें।", *TEXT, pm="1"),
     Q("2.23", "Write a comment (at least 50 words)", "टिप्पणी लिखें (कम से कम 50 शब्दों में)", *TEXT, pm="1"),
     Q("2.24", "Upload a geo-tagged photo of the material", "सामग्री की जियो टैग फोटो अपलोड करें!", *PHOTO, pm="1")),
 ]),
 dict(step="03", title="Section 3 · Academic programme and supportive supervision", meta="Rows 68–108", items=[
   Q("3.1", "Number of working staff in the school", "विद्यालय में कुल कार्यरत शिक्षकों की संख्या", "Numeric × 6", "",
     opts="Head teacher · Assistant teachers · Shiksha Mitra / Instructor · Class IV staff · Total absent · Teachers absent on government duty",
     ind=["tatt"], k="1"),
   Q("3.2", "Student enrolment in the school", "स्कूल में छात्र-छात्राओं का नामांकन", "Numeric × 3 + photo", "t-photo",
     opts="Boys · Girls · Total", ind=["ut"], k="1"),
   Q("3.3", "Have all students received subject-wise textbooks as per norms? · Session 2024-25",
     "क्या सभी छात्र /छात्राओं को विषयवार पाठ्य पुस्तक का वितरण मानक के अनुसार किया जा चुका है ? — सत्र : 2024-25", *YN,
     opts="Yes · No", ind=["tb"], k="1"),
   Q("3.4", "Have all students received subject-wise textbooks as per norms? · Session 2025-26",
     "क्या सभी छात्र /छात्राओं को विषयवार पाठ्य पुस्तक का वितरण मानक के अनुसार किया जा चुका है ? — सत्र : 2025-26", *YN,
     opts="Yes · No", ind=["tb"], k="1"),
   Q("3.5", "Was a unit test held in your school in August?", "क्या आपके विद्यालय  मे अगस्त माह में यूनिट टेस्ट हुआ है", *YN,
     opts="Yes · No", ind=["ut"], flags=[("f-key", "Decides later flow")], k="1"),
   B("If 3.5 = Yes",
     Q("3.6", "How many children took the unit test?", "अगर यूनिट टेस्ट हुआ है तो कितने बच्चो का हुआ है", *NUM, ind=["ut"],
       flags=[("f-opt", "Text in the sheet; numeric suggested")], k="1"),
     Q("3.7", "Upload the unit-test copies of at least three children", "कम से कम तिन बच्चो की यूनिट टेस्ट कॉपी अपलोड करे", *PHOTO)),
   Q("3.8", "Is the toll-free number 18008893277 pasted / painted on the school’s outer wall?",
     "क्या विद्यालय में  टोल फ्री नंबर 18008893277 स्कूल  के बाहरी दिवार पे चिपकाया / पेंट कराया गया है", "Yes / No + photo", "t-yn",
     opts="Yes · No", ind=["toll"], k="1"),
   *lab_block(9, "a smart class", "क्या विद्यालय में स्मार्ट क्लास उपलब्ध है?", "sc"),
   *lab_block(14, "an ICT lab", "क्या विद्यालय में ICT लैब स्थापित की गयी है?", "ict"),
   Q("3.19", "Have teachers been given suitable feedback and support by the ARP / SRG?",
     "क्या शिक्षकों को ए. आर. पी. / एस. आर. जी. से उपयुक्त फीडबैक एवं सहयोग दिया गया है ?", *YN, opts="Yes · No", ind=["arp"], k="1"),
 ]),
 dict(step="04", title="Section 4 · Administrative", meta="Rows 110–116", items=[
   Q("4.1", "Did all students receive the DBT amount? · 2024-25", "क्या सभी छात्र / छात्राओं को DBT(सन 2024-2025)में धनराशि प्राप्त हुई अथवा नहीं ?",
     "Numeric × 3", "", opts="Total students · Students who received the amount · Students left", ind=["dbt"], k="1"),
   Q("4.2", "Did all students receive the DBT amount? · 2025-26", "क्या सभी छात्र / छात्राओं को DBT(सन 2025-2026)में धनराशि प्राप्त हुई अथवा नहीं ?",
     "Numeric × 3", "", opts="Total students · Students who received the amount · Students left", ind=["dbt"], k="1"),
   Q("4.3", "In your view, by when can this school become NIPUN?", "आपके हिसाब से यह विद्यालय कब तक निपुण बन सकता है ?", *MONTH,
     ind=["nipun"], k="1"),
   Q("4.4", "Remarks", "टिप्पणी", *TEXT),
   Q("4.5", "Selfie", "Selfie", *PHOTO, flags=[("f-det", "Proof of visit")]),
 ]),
]

# ---------------------------------------------------------------- rendering
def walk(items, cond=False):
    for it in items:
        if isinstance(it, tuple):
            yield from walk(it[2], cond or it[0] == "branch")
        else:
            yield it, cond

def qid(n):
    return "iq-" + n.replace(".", "-")

def render_q(q):
    k = q["data"].get("k") == "1"
    attrs = "".join(f' data-{a}="{E(v)}"' for a, v in q["data"].items())
    badges = "".join(f'<a class="kpi-badge" href="#ind-{i}">Indicator · {E(IND[i][0])}</a>' for i in q["ind"])
    flags = "".join(f'<span class="flag {c}">{E(t)}</span>' for c, t in q["flags"])
    opts = f'<div class="opts">{E(q["opts"])}</div>' if q["opts"] else ""
    hi = f'<div class="hi" lang="hi">{E(q["hi"])}</div>' if q["hi"] and q["hi"] != q["en"] else ""
    fl = f'<div class="flags">{badges}{flags}</div>' if badges or flags else ""
    return (f'<div class="q{" is-kpi" if k else ""}" id="{qid(q["n"])}"{attrs}><span class="qn">{E(q["n"])}</span>'
            f'<div><div class="qt">{E(q["en"])}</div>{hi}{opts}{fl}</div><span class="type {q["cls"]}">{E(q["typ"])}</span></div>')

def render_items(items):
    out = []
    for it in items:
        if isinstance(it, tuple):
            kind, title, sub = it
            if kind == "branch":
                out.append(f'<div class="branch"><span class="cond">{E(title)}</span>{render_items(sub)}</div>')
            else:
                out.append(f'<div class="lane" style="margin:8px 0"><div class="lane-h">{E(title)}</div>{render_items(sub)}</div>')
        else:
            out.append(render_q(it))
    return "".join(out)

ALLQ = [(q, c) for s in SECTIONS for q, c in walk(s["items"])]
N_Q = len(ALLQ)
N_COND = sum(1 for _, c in ALLQ if c)
N_PHOTO = sum(1 for q, _ in ALLQ if "photo" in q["typ"].lower() or q["typ"] == "Photo")
N_FEED = sum(1 for q, _ in ALLQ if q["ind"])

GATE = """<div class="gate"><h3><span class="dia"></span>Gates · who gets which questions</h3><div class="paths">
<div class="path"><b>MDM run by the school (2.6 = School)</b>Gets 2.7–2.12: cook’s honorarium, conversion cost and food grain, each with a “paid / available up to” month. NGO-run schools skip them.</div>
<div class="path"><b>PM SHRI school (2.13 = Yes)</b>Gets 2.14–2.24: LEP TLM use (ratings if used, reasons if not) and sports material. Others skip the block.</div>
<div class="path"><b>Smart class / ICT lab (3.9, 3.14)</b>Available → is it functional? Functional → use and hours. Not functional → reason.</div></div>
<div class="path" style="margin-top:10px"><b>Not defined in the sheet</b>P6 “Is teaching going on?” is a tick box with no branch. What the form does when teaching is not going on needs a decision (open point 2).</div></div>"""

def render_chart():
    parts = ['<div class="node"><div class="pill-node">Start inspection · open checklist</div></div><div class="arrow"></div>']
    for i, s in enumerate(SECTIONS):
        qs = list(walk(s["items"]))
        n, c = len(qs), sum(1 for _, x in qs if x)
        f = sum(1 for q, _ in qs if q["ind"])
        meta = f'{E(s["meta"])} · {n} questions · {n-c} always asked, {c} conditional'
        if f: meta += f' · <b class="kcount">{f} feed indicators</b>'
        parts.append(f'<div class="section"><div class="shead"><div class="step">{s["step"]}</div><div><div class="stitle">{E(s["title"])}</div>'
                     f'<div class="smeta">{meta}</div></div></div><div class="sbody">{render_items(s["items"])}</div></div>')
        parts.append('<div class="arrow"></div>')
        if i == 0:
            parts.append(GATE + '<div class="arrow"></div>')
    parts.append('<div class="node"><div class="pill-node end">Submit inspection</div></div>')
    return "".join(parts)

def qrefs(*ns):
    return " ".join(f'<a class="qref" href="#{qid(n)}">{n}</a>' for n in ns)

# Indicator table: id, questions html, school level, roll-up, base
IND_ROWS = [
 ("visit", qrefs("P1", "P6"), "Inspected Yes / No · teaching going on (P6)", "# inspections (all records) · # unique schools inspected · % with teaching going on", "Unique schools inspected"),
 ("kk", qrefs("1.1") + "–" + qrefs("1.19"), "Parameters ticked, 0–19", "% schools with all 19 saturated · avg parameters saturated · % saturated for each parameter", "Schools inspected"),
 ("wash", qrefs("1.20", "1.21", "1.22"), "Yes / No for each", "% schools Yes, per question", "Schools inspected"),
 ("cg", qrefs("1.23"), "Spent ÷ available", "Σ spent ÷ Σ available (pooled)", "Schools with amount available &gt; 0"),
 ("mdm", qrefs("2.1"), "Yes / No", "% schools Yes · No remarks listed", "Schools inspected"),
 ("milk", qrefs("2.2"), "Yes / No", "% schools Yes", "Schools inspected"),
 ("uptake", qrefs("2.3", "2.4", "2.5"), "Today: 2.4 ÷ 2.3 · 3-day: mean(2.5) ÷ 2.3", "Σ ate today ÷ Σ on register · Σ 3-day mean ÷ Σ on register", "Schools with register &gt; 0"),
 ("inputs", qrefs("2.7", "2.9", "2.11") + " + months " + qrefs("2.8", "2.10", "2.12"), "Yes / No for each · months pending", "% schools Yes for each · avg months pending", "School-run MDM (2.6 = School)"),
 ("lep", qrefs("2.14") + " + " + qrefs("2.15") + "–" + qrefs("2.20"), "Yes / No · ratings or reason", "% PM SHRI schools using LEP TLM · reason counts", "PM SHRI schools (2.13 = Yes)"),
 ("sports", qrefs("2.21"), "Yes / No", "% PM SHRI schools Yes", "PM SHRI schools"),
 ("tatt", qrefs("3.1"), "Present = working − absent", "Σ present ÷ Σ working teachers · unauthorised absence = (absent − govt duty) ÷ working", "Working teachers (HM + AT + SM/Instructor)"),
 ("tb", qrefs("3.3", "3.4"), "Yes / No per session", "% schools Yes, per session", "Schools inspected"),
 ("ut", qrefs("3.5", "3.6") + " ÷ " + qrefs("3.2"), "Held Yes / No · tested ÷ enrolled", "% schools held · Σ tested ÷ Σ enrolled (schools that held it)", "Schools inspected · enrolment of schools with 3.5 = Yes"),
 ("toll", qrefs("3.8"), "Yes / No", "% schools Yes", "Schools inspected"),
 ("sc", qrefs("3.9", "3.10", "3.11", "3.12", "3.13"), "Stage reached: none · available · functional · used", "Funnel: % available · % functional of available · % used of functional · hours · reason counts", "Each stage on the previous one"),
 ("ict", qrefs("3.14", "3.15", "3.16", "3.17", "3.18"), "Same as smart class", "Same funnel as smart class", "Each stage on the previous one"),
 ("arp", qrefs("3.19"), "Yes / No", "% schools Yes", "Schools inspected"),
 ("dbt", qrefs("4.1", "4.2"), "Received ÷ total, per year", "Σ received ÷ Σ total students, per year", "Students"),
 ("nipun", qrefs("4.3"), "Expected month", "Schools by expected quarter · % expected by March of the session", "Schools inspected"),
]

def ind_table():
    rows = "".join(
        f'<tr id="ind-{i}"><td class="l"><a href="#ind-{i}"><b>{E(IND[i][1])}</b></a></td><td class="l">{qs}</td>'
        f'<td class="small l">{sch}</td><td class="small l">{roll}</td><td class="small l">{base}</td></tr>'
        for i, qs, sch, roll, base in IND_ROWS)
    return ('<table class="tbl"><thead><tr><th>Indicator</th><th>Questions</th><th>School level</th><th>Block · district · state</th><th>Base</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>')

def card(title, scope, qhtml, qtext, where, rows, logic, tag="Proposed"):
    trs = "".join(f'<tr><td>{a}</td><td class="{c}">{b}</td></tr>' for a, b, c in rows)
    return (f'<article class="kpi"><div class="kpi-h"><div><div class="kpi-name">{title}</div><div class="kpi-scope">{scope}</div></div>'
            f'<div class="kpi-w"><span>{tag}</span></div></div><div class="kq"><div class="kq-h">{qhtml}<span>{qtext}</span></div>'
            f'<div class="kq-where">Asked in: {where}</div><table class="opt-tbl"><tbody>{trs}</tbody></table></div>'
            f'<div class="kpi-f"><b>Logic:</b> {logic}</div></article>')

Y, N_, M = "yn-y", "yn-n", "c"
CARDS = "".join([
 card("Kayakalp saturation", "All schools inspected", qrefs("1.1") + "–" + qrefs("1.19"), "Tick each of the 19 parameters that is saturated",
      "Section 1 · Kayakalp lane", [("19 of 19 ticked", "✓ Yes", Y), ("0–18 ticked", "✗ No", N_)],
      "Fully saturated = Yes only when all 19 are ticked. School value = parameters ticked (0–19). Roll-up: % schools with 19 of 19; average parameters saturated = Σ ticked ÷ schools; parameter-wise % = schools ticking it ÷ schools inspected."),
 card("MDM uptake", "Schools with MDM register &gt; 0", qrefs("2.3", "2.4", "2.5"), "Register count, children who ate today, and the last three days",
      "Section 2", [("Today", "2.4 ÷ 2.3", M), ("Last 3 days", "(Day 1 + Day 2 + Day 3) ÷ 3 ÷ 2.3", M), ("Check", "2.4 ≤ 2.3, each day ≤ 2.3", M)],
      "Pooled: Σ ate today ÷ Σ on register across schools. A school with 2.4 &gt; 2.3 is flagged and left out until corrected."),
 card("MDM inputs up to date", "School-run MDM only (2.6 = School)", qrefs("2.7", "2.9", "2.11"), "Cook’s honorarium paid · conversion cost available · food grain enough",
      "Section 2 · branch after 2.6", [("Yes", "✓ Yes", Y), ("No", "✗ No", N_)],
      "For each input: % school-run schools Yes. Months pending = (visit month − 1) − the “up to” month, floor 0; average over schools that answered Yes and gave a month. Example: visit in Nov 2026, honorarium paid up to Sep 2026 → 1 month pending."),
 card("Teacher attendance", "Working teachers", qrefs("3.1"), "HM · assistant teachers · Shiksha Mitra / Instructor · Class IV · total absent · absent on govt duty",
      "Section 3", [("Working teachers", "HM + AT + SM/Instructor (Class IV left out)", M), ("Present", "Working − total absent", M), ("Unauthorised absence", "Total absent − absent on govt duty", M)],
      "Attendance % = Σ present ÷ Σ working. Unauthorised absence % = Σ (absent − govt duty) ÷ Σ working. Assumes “total absent” includes teachers on govt duty (open point 8)."),
 card("Smart class and ICT lab funnel", "Each stage on the one before it", qrefs("3.9", "3.10", "3.11") + " · " + qrefs("3.14", "3.15", "3.16"),
      "Available → functional → used properly", "Section 3",
      [("Available", "÷ schools inspected", M), ("Functional", "÷ schools where available", M), ("Used properly", "÷ schools where functional", M), ("Not functional", "Reason counts (3.13 / 3.18)", M)],
      "Shown as a funnel, not one %, so a district with few labs that all work is not ranked below one with many idle labs. Hours (3.12 / 3.17) shown as a distribution over functional ones."),
 card("DBT coverage", "Students, per year", qrefs("4.1", "4.2"), "Total students · students who received the amount · students left",
      "Section 4", [("Coverage", "Received ÷ total", M), ("Check", "Received + left = total", M)],
      "Pooled per year: Σ received ÷ Σ total students. Shown separately for each year in the sheet; the years should move with the session (open point 7)."),
])

EXAMPLE_ROWS = [
 ("Kayakalp saturation", "15 of 19 parameters ticked", "15 / 19 · <span class=no>✗ Not fully saturated</span>"),
 ("Composite grant use", "1.23: available ₹50,000, spent ₹35,000", "70%"),
 ("MDM uptake", "2.3: 120 on register · 2.4: 96 ate today · 2.5: 100, 104, 98", "Today 80% · 3-day 84%"),
 ("MDM inputs", "2.7 Yes, paid up to Sep 2026 (visit Nov 2026)", "<span class=ok>✓ Yes</span> · 1 month pending"),
 ("PM SHRI LEP TLM", "2.13 Yes · 2.14 Yes", "<span class=ok>✓ Yes</span>"),
 ("Teacher attendance", "3.1: HM 1, AT 3, SM 1 · absent 2 (1 on govt duty)", "Present 3 / 5 = 60% · unauthorised 1 / 5 = 20%"),
 ("Unit test", "3.5 Yes · 3.6: 140 tested · 3.2: 160 enrolled", "<span class=ok>✓ Held</span> · 87.5% tested"),
 ("Smart class", "3.9 Yes · 3.10 Yes · 3.11 Yes · 1–2 hours", "Reached “used”"),
 ("ICT lab", "3.14 Yes · 3.15 No · 3.18: power supply disrupted", "Reached “available” · reason: power"),
 ("DBT coverage", "4.2: 160 total, 150 received, 10 left", "93.8%"),
 ("Expected NIPUN", "4.3: March 2027", "Q4 of 2026-27"),
]

def example():
    rows = "".join(f'<tr><td class="l"><b>{a}</b></td><td class="small l">{b}</td><td class="c">{c}</td></tr>' for a, b, c in EXAMPLE_ROWS)
    return ('<table class="tbl"><thead><tr><th>Indicator</th><th>Answers</th><th>School value</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>')

RULES = [
 ("Unit of analysis", "One record per school per month: its latest inspection (by inspection date, then submit time). # inspections counts every record."),
 ("Pooled ratios", "Every ratio at block, district and state is Σ numerator ÷ Σ denominator across schools, never an average of school percentages."),
 ("Skipped questions", "A question not asked because of skip logic is left out of that indicator’s base. It is not counted as No."),
 ("Yes / No indicators", "% = schools with Yes ÷ schools asked the question."),
 ("Filters", "District · block · school type (P3) · PM SHRI (2.13) · MDM operator (2.6) · month."),
 ("Validation before scoring", "2.4 ≤ 2.3 · each 2.5 day ≤ 2.3 · spent ≤ available and balance = available − spent (1.23) · absent ≤ working and govt duty ≤ absent (3.1) · boys + girls = total (3.2) · 3.6 ≤ total enrolment · received + left = total (4.1, 4.2). A failing record is flagged, not scored."),
]

OPEN = [
 ("Duplicate questions in Section 1", "1.20 (drinking water), 1.21 and 1.22 (boys’ and girls’ toilets) repeat Kayakalp parameters 1.1, 1.3 and 1.4. Keep one of each, or say how they differ (e.g. 1.20 = working today)."),
 ("P6 has no branch", "“Is teaching going on?” is a tick box with nothing after it. Decide whether the form stops, skips classroom questions (2.4, 3.5–3.7), or continues, and how such visits count."),
 ("MDM operator gate", "The sheet marks 2.7–2.12 as “if School”. Confirm NGO-run schools skip cook’s honorarium, conversion cost and food grain."),
 ("PM SHRI block placement", "It sits inside Section 2 (MDM). PM SHRI status is already in the school master, so 2.13 could be auto-filled; the “No → remark” is unclear."),
 ("TLM rating scale", "2.15–2.19 are marked “Dropdown” with no options. Define the scale (e.g. Fully · Partly · Not at all) before they can be scored."),
 ("Reason lists: one pick or many?", "2.20, 3.13 and 3.18 are written as several “Dropdown” rows. Shown here as one question each. Confirm single or multi-select, and add a text box for “Other”."),
 ("Fixed months and sessions", "“Unit test in August”, textbooks for 2024-25 / 2025-26 and DBT for 2024-25 / 2025-26 are hard-coded. In 2026-27 these should be the current and previous session, and the latest scheduled unit test."),
 ("Teacher absence definition", "Does “total absent” include teachers on government duty? The attendance logic assumes yes. Class IV staff are left out of teacher attendance."),
 ("Composite grant balance", "Balance should be calculated (available − spent), not typed, to avoid mismatches."),
 ("2.22–2.24 conditions", "Sports details, the 50-word comment and the geo-tagged photo: asked of every PM SHRI school, or only when 2.21 = Yes? The 50-word minimum needs an app check."),
 ("Tick boxes vs Yes / No", "For 1.1–1.19 an unticked box can mean “not saturated” or “not checked”. A Yes / No per parameter separates the two."),
 ("Timestamps and GPS", "For visit-time and proof-of-visit views, the app export needs form start and submit times and the selfie’s location."),
 ("Small text fixes", "“तिन” → “तीन” (3.7), “दितीय” → “द्वितीय” (2.5), “धनराशी” → “धनराशि” (1.23)."),
]

def issues():
    return '<div class="issues">' + "".join(
        f'<div class="issue"><span>{i}</span><div><b>{E(t)}</b><p>{E(p)}</p></div></div>' for i, (t, p) in enumerate(OPEN, 1)) + "</div>"

APP_I = f"""
<div class="app" id="app-i" hidden>
<header><div class="wrap">
  <div class="kicker">School Inspection Questionnaire (Nirikshan) · dashboard logic · draft for review</div>
  <h1>Inspection checklist and dashboard logic</h1>
  <div class="sub">How an officer’s school inspection becomes a monitoring dashboard: the question flow with its skip logic, the indicators each section can feed, and how they roll up from school to state. The source sheet defines the questions only, so the indicators here are a proposal to confirm.</div>
  <div class="stats">
    <div class="stat"><b>{N_Q}</b><span>checklist questions</span></div>
    <div class="stat"><b>5</b><span>sections incl. PM SHRI block</span></div>
    <div class="stat"><b>{N_COND}</b><span>conditional questions</span></div>
    <div class="stat"><b>{len(IND_ROWS)}</b><span>proposed indicators</span></div>
    <div class="stat"><b>{N_PHOTO}</b><span>photo uploads</span></div>
  </div>
</div></header>
<nav class="toc"><div class="wrap">
  <a href="#i-model">1 · Data model</a><a href="#i-flow">2 · Questionnaire flow</a><a href="#i-ind">3 · Indicators</a><a href="#i-logic">4 · Indicator logic</a><a href="#i-example">5 · Worked example</a><a href="#i-rules">6 · Counting rules</a><a href="#i-open">7 · Open points</a>
</div></nav>
<main><div class="wrap">

<section id="i-model" class="block">
  <div class="eyebrow">1 · Data model</div><h2>From one inspection to a dashboard</h2><div class="yrule"></div>
  <div class="pipeline">
    <div class="pstep"><span>1</span><b>Inspection</b>Officer opens the checklist for one school; profile auto-fills from the master.</div>
    <div class="pstep"><span>2</span><b>Validate</b>Skip logic, counts within totals, balance = available − spent.</div>
    <div class="pstep"><span>3</span><b>Latest visit</b>One record per school per month.</div>
    <div class="pstep"><span>4</span><b>Filters</b>District, block, school type, PM SHRI, MDM operator, month.</div>
    <div class="pstep"><span>5</span><b>Indicators</b>Yes / No and ratios per school.</div>
    <div class="pstep"><span>6</span><b>Roll up</b>Block, district, state: Σ ÷ Σ, pooled.</div>
  </div>
  <div class="formula"><b>Yes / No indicator</b> % = schools with Yes ÷ schools asked &nbsp;·&nbsp; <b>Ratio indicator</b> = Σ numerator ÷ Σ denominator across schools (pooled)</div>
  <div class="placeholder" style="margin-top:14px"><b>Status:</b> the Inspection Questionnaire sheet lists questions and answer types only. It has no scoring, weights or KPI definitions, so sections 3–6 below are a proposal built from the questions. Nothing here is agreed yet.</div>
</section>

<section id="i-flow" class="block">
  <div class="eyebrow">2 · Questionnaire flow</div><h2>Inspection checklist process chart</h2><div class="yrule"></div>
  <div class="legend">
    <span><i class="sw" style="background:#e7f1fb;border:2px solid var(--blue)"></i>Feeds a proposed indicator (click the badge)</span>
    <span><i class="sw" style="background:var(--yellow10);border:1px solid var(--yellow)"></i>Conditional question</span>
    <span><i class="sw" style="background:var(--yellow)"></i>Decides later flow</span>
    <span><i class="sw" style="background:var(--orangebg);border:1px solid var(--orange)"></i>Issue to resolve</span>
  </div>
  <div class="filters" id="i-filters" hidden>
    <span class="tlabel">Show path for</span>
    <div class="seg"><button data-v="all" class="on">All</button><button data-v="pm">PM SHRI school</button><button data-v="non">Not PM SHRI</button></div>
    <label class="chk"><input type="checkbox" id="iNgo"> MDM run by NGO</label>
    <label class="chk"><input type="checkbox" id="iKOnly"> Indicator questions only</label>
    <label class="chk"><input type="checkbox" id="iHindi" checked> Show Hindi</label>
  </div>
  <div id="i-chart">{render_chart()}</div>
</section>

<section id="i-ind" class="block">
  <div class="eyebrow">3 · Indicators</div><h2>Proposed dashboard indicators</h2><div class="yrule"></div>
  <p class="lead">{len(IND_ROWS)} indicators from {N_FEED} of the {N_Q} questions. No weights or composite score: each indicator is shown on its own, district-wise, block-wise and school-wise.</p>
  {ind_table()}
</section>

<section id="i-logic" class="block">
  <div class="eyebrow">4 · Indicator logic</div><h2>The indicators that need more than Yes / No</h2><div class="yrule"></div>
  <div class="kpis">{CARDS}</div>
</section>

<section id="i-example" class="block">
  <div class="eyebrow">5 · Worked example</div><h2>One school, inspected</h2><div class="yrule"></div>
  <p class="lead">A PM SHRI primary school with school-run MDM, inspected in November 2026:</p>
  {example()}
</section>

<section id="i-rules" class="block">
  <div class="eyebrow">6 · Counting rules</div><h2>Rules for every indicator</h2><div class="yrule"></div>
  <table class="tbl"><thead><tr><th>Rule</th><th>Definition</th></tr></thead><tbody>
  {"".join(f'<tr><td class="l"><b>{E(a)}</b></td><td class="l">{E(b)}</td></tr>' for a, b in RULES)}
  </tbody></table>
</section>

<section id="i-open" class="block">
  <div class="eyebrow">7 · Open points</div><h2>To settle before the dashboard is built</h2><div class="yrule"></div>
  {issues()}
</section>

</div></main>
<footer>Central Square Foundation · UP SPMU · Source: Inspection Questionaire.xlsx (Sheet1, 116 rows) · indicators are a draft for review</footer>
</div>
"""

CSS = """
.hi{font:400 13px/1.55 "Noto Sans Devanagari",var(--head);color:var(--fg2);margin-top:2px}
#i-chart.no-hi .hi{display:none}
#i-chart .lane .q:last-child{border-bottom:0}
"""

FILTER_JS = """<script>
(function(){
  var f=document.getElementById('i-filters'); if(!f) return; f.hidden=false;
  var st={pm:'all',ngo:false,k:false};
  function apply(){
    document.querySelectorAll('#i-chart .q').forEach(function(el){
      var na=(st.pm==='non'&&el.dataset.pm==='1')||(st.ngo&&el.dataset.mdm==='school')||(st.k&&el.dataset.k!=='1');
      el.classList.toggle('na',na);
    });
    document.querySelectorAll('#i-chart .section').forEach(function(s){
      var qs=s.querySelectorAll('.q'); s.classList.toggle('dim',![].some.call(qs,function(q){return !q.classList.contains('na');}));
    });
  }
  f.querySelectorAll('.seg button').forEach(function(b){b.addEventListener('click',function(){
    st.pm=b.dataset.v; f.querySelectorAll('.seg button').forEach(function(x){x.classList.toggle('on',x===b)}); apply();});});
  document.getElementById('iNgo').addEventListener('change',function(e){st.ngo=e.target.checked;apply();});
  document.getElementById('iKOnly').addEventListener('change',function(e){st.k=e.target.checked;apply();});
  document.getElementById('iHindi').addEventListener('change',function(e){document.getElementById('i-chart').classList.toggle('no-hi',!e.target.checked);});
})();
</script>
"""

ROUTER_OLD = re.search(r"<script>\n\(function\(\)\{\n  function show\(a, keepScroll\).*?</script>", BASE, re.S).group(0)
ROUTER_NEW = """<script>
(function(){
  var APPS={g:'gunvatta',b:'balvatika',i:'inspection'};
  function show(a, keepScroll){
    Object.keys(APPS).forEach(function(k){ document.getElementById('app-'+k).hidden = a!==k; });
    document.querySelectorAll('.switch button').forEach(function(b){ b.classList.toggle('on', b.dataset.app===a); });
    if(!keepScroll) window.scrollTo(0,0);
  }
  document.querySelectorAll('.switch button').forEach(function(b){ b.addEventListener('click', function(){ show(b.dataset.app); history.replaceState(null,'', '#'+APPS[b.dataset.app]); }); });
  function route(){
    var h = location.hash.slice(1);
    for (var k in APPS) if (APPS[k]===h) { show(k); return; }
    var el = h && document.getElementById(h);
    if (el) { for (var k2 in APPS) if (document.getElementById('app-'+k2).contains(el)) { show(k2, true); el.scrollIntoView(); return; } }
  }
  window.addEventListener('hashchange', route); route();
})();
</script>"""

out = BASE
out = out.replace("<title>NBMC Checklist Logic</title>", "<title>SPMU Checklist Hub</title>")
out = out.replace("family=Cabin:wght@400;600;700&family=Gelasio:wght@400;600&display=swap",
                  "family=Cabin:wght@400;600;700&family=Gelasio:wght@400;600&family=Noto+Sans+Devanagari:wght@400;600&display=swap")
out = out.replace("</style></head>", CSS + "</style></head>", 1)
out = out.replace('<span class="lbl">NBMC checklist logic</span>', '<span class="lbl">SPMU checklist hub</span>')
out = out.replace('<button data-app="b">Balvatika · FFB and operational</button>',
                  '<button data-app="b">Balvatika · FFB and operational</button><button data-app="i">Inspection · school nirikshan</button>')
out = out.replace(ROUTER_OLD, FILTER_JS + ROUTER_NEW)
# insert app-i after app-b (just before the first <script> that follows the apps)
idx = out.index("<script>\n(function(){\n  var f=document.getElementById('filters')")
out = out[:idx] + APP_I + out[idx:]
for must in ['data-app="i"', 'id="app-i"', "APPS={g:"]:
    assert must in out, must
(ROOT / "index.html").write_text(out, encoding="utf-8")
print(f"index.html written · {N_Q} questions · {N_COND} conditional · {N_PHOTO} photo · {N_FEED} feed {len(IND_ROWS)} indicators")
