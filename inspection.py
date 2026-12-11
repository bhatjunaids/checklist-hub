"""Inspection tab (school nirikshan), Hindi + English.
Source: "Inspection checklist Revised 11.12.pdf" (7 pages). Hindi question text is
verbatim from the sheet; English is a translation. build.py imports APP, CSS, JS.
"""
import html, re

E = html.escape

# ------------------------------------------------------------ language helpers
# <x-en>/<x-hi> rather than <span>: the base page styles bare spans in many places.
def T(en, hi):            # both languages, stacked
    return f'<x-en>{en}</x-en><x-hi lang="hi">{hi}</x-hi>'

def S(en, hi):            # short label: English in "both" and "en", Hindi in "hi"
    return f'<x-en s>{en}</x-en><x-hi s lang="hi">{hi}</x-hi>'

def qid(n):
    return "iq-" + n.replace(".", "-")

def qrefs(*ns):
    return " ".join(f'<a class="qref" href="#{qid(n)}">{n}</a>' for n in ns)

# ------------------------------------------------------------ answer types
TYPES = {
    "yn":     ("Yes / No", "हाँ / नहीं", "t-yn"),
    "ynd":    ("Yes / No + details", "हाँ / नहीं + विवरण", "t-yn"),
    "ynr":    ("Yes / No + remark", "हाँ / नहीं + टिप्पणी", "t-yn"),
    "ynp":    ("Yes / No + photo", "हाँ / नहीं + फोटो", "t-yn"),
    "opt":    ("Single choice", "एक विकल्प", "t-yn"),
    "dd":     ("Dropdown", "ड्रॉपडाउन", "t-multi"),
    "month":  ("Month and year", "माह एवं वर्ष", ""),
    "num":    ("Number", "संख्या", ""),
    "num3":   ("Number × 3", "संख्या × 3", ""),
    "num7":   ("Number × 7", "संख्या × 7", ""),
    "nump":   ("Number + photo", "संख्या + फोटो", "t-photo"),
    "num3p":  ("Number × 3 + photo", "संख्या × 3 + फोटो", "t-photo"),
    "photo":  ("Photo", "फोटो", "t-photo"),
    "text":   ("Text", "लिखित उत्तर", ""),
    "auto":   ("Auto-filled", "स्वतः भरा", ""),
    "tick":   ("Tick box", "चेक बॉक्स", "t-yn"),
}

# ------------------------------------------------------------ option lists (en, hi)
YN = ("Yes · No", "हाँ · नहीं")
AF = ("Available and functional · Available but not functional · Not available",
      "उपलब्ध एवं क्रियाशील · उपलब्ध परंतु अक्रियाशील · उपलब्ध नहीं")
AFU = ("Available, functional and used in classroom teaching · Available but not functional · Not available",
       "उपलब्ध, क्रियाशील एवं कक्षा शिक्षण में उपयोग · उपलब्ध परंतु अक्रियाशील · उपलब्ध नहीं")
HOURS = ("0–1 hour · 1–2 hours · 2–3 hours · More than 3 hours",
         "0-1 घंटे · 1-2 घंटे · 2-3 घंटे · 3 घंटे से अधिक")
MHM = ("1. MHM corner not available · 2. MHM corner available, but sanitary napkins not provided · "
       "3. No arrangement for safe disposal of sanitary napkins · 4. Sanitary napkins provided and safe disposal arranged",
       "1. MHM कॉर्नर उपलब्ध नहीं है · 2. MHM कॉर्नर उपलब्ध है किन्तु सेनेटरी नैपकिन उपलब्ध नहीं करायी गयी है · "
       "3. सेनेटरी नैपकिन के सुरक्षित निपटान की व्यवस्था नहीं है · 4. सेनेटरी नैपकिन उपलब्ध करायी गयी है तथा सेनेटरी नैपकिन के सुरक्षित निपटान की व्यवस्था है")
STAFF = ("Head teacher · Assistant teachers · Shiksha Mitra · Instructors · Class IV staff · Total absent · Teachers absent on government duty",
         "प्रधानाध्यापक · सहायक अध्यापक · शिक्षा मित्र · अनुदेशक · चतुर्थ श्रेणी कर्मचारी · कुल अनुपस्थिति की संख्या · सरकारी ड्यूटी के कारण शिक्षक अनुपस्थिति")
TIMETABLE = ("Timetable made and displayed in the school · Timetable available but not displayed · Not available",
             "समय सारणी बनी है एवं विद्यालय में प्रदर्शित · समय सारणी उपलब्ध पर प्रदर्शित नहीं · अनुपलब्ध")
TALIKA = ("Talika available and used regularly · Talika available but not in use · Talika not available",
          "तालिका उपलब्ध एवं नियमित रूप से उपयोग किया जा रहा है · तालिका उपलब्ध पर उपयोग में नहीं · तालिका उपलब्ध नहीं")
HPC = ("1. HPC has not been printed · 2. HPC available, but entries not filled in · 3. HPC available and student progress is being shared with parents",
       "1. HPC का मुद्रण नहीं कराया गया है · 2. HPC उपलब्ध है पर प्रविष्टियाँ नहीं भरी गईं हैं · 3. HPC उपलब्ध है एवं विद्यार्थी प्रगति अभिभावकों के साथ साझा की जा रही है")
WHY_SC = ("Power supply disrupted · Technical problem / equipment (LED / Smart TV / Projector / PC / UPS) faulty · "
          "Network / Wi-Fi not working · Equipment not yet installed · Not installed by the agency · Other (write)",
          "विद्युत आपूर्ति बाधित है · तकनीकी समस्या/उपकरण (LED/Smart TV/Projector/PC/UPS) खराब है · "
          "नेटवर्क / वाई-फाई काम नहीं कर रहा है · उपकरण अभी इंस्टॉल नहीं किया गया है · संस्था द्वारा इनस्टॉल नही किया गया · अन्य (लिखें)")
WHY_ICT = ("Power supply disrupted · Technical problem / equipment (LED / Smart TV / Projector / PC / UPS) faulty · "
           "Network / Wi-Fi not working · Not installed by the agency · Other (write)",
           "विद्युत आपूर्ति बाधित है · तकनीकी समस्या/उपकरण (LED/Smart TV/Projector/PC/UPS) खराब है · "
           "नेटवर्क / वाई-फाई काम नहीं कर रहा है · संस्था द्वारा इंस्टाल नहीं किया गया · अन्य (लिखें)")
WHY_TLM = ("TLM is available, but teachers are not using it · TLM not available · Other (write)",
           "विद्यालय में टी.एल.एम. उपलब्ध है, पर उसका शिक्षकों द्वारा उपयोग नहीं किया जा रहा है · टी. एल. एम. अनुपलब्ध है · अन्य (लिखें)")
SWM = ("Aware of the provisions of the Solid Waste Management Rules, 2026 · The 4-bin system is in use · Both",
       "Solid Waste Management Rules, 2026 के प्राविधान से अभिज्ञ हैं · 4 bins प्रणाली उपयोग में लाई जा रही है · दोनों")

# ------------------------------------------------------------ flags (class, en, hi)
KEY = ("f-key", "Decides later flow", "आगे का क्रम तय करता है")
MERGED = ("f-opt", "Reason rows in the sheet, shown as one question", "शीट की कारण-पंक्तियाँ, यहाँ एक प्रश्न के रूप में")
NOSCALE = ("f-ups", "Dropdown options not given in the sheet", "ड्रॉपडाउन के विकल्प शीट में नहीं दिए गए")

# ------------------------------------------------------------ indicators
ALL = ("Schools inspected", "निरीक्षित विद्यालय")
PM = ("PM SHRI schools (2.13 = Yes)", "पी.एम. श्री विद्यालय (2.13 = हाँ)")
YNS = ("Yes / No", "हाँ / नहीं")
PYES = ("% schools Yes", "‘हाँ’ वाले विद्यालयों का %")

# id: short(en,hi), long(en,hi), questions, school level, roll-up, base
IND_GROUPS = [
 (("Visit and infrastructure", "निरीक्षण एवं अवस्थापना"), [
  ("visit", ("Inspections", "निरीक्षण"), ("Inspections and teaching running", "निरीक्षण एवं शिक्षण कार्य की स्थिति"), qrefs("P1", "P6"),
   ("Inspected · teaching going on (P6)", "निरीक्षण हुआ · शिक्षण कार्य जारी (P6)"),
   ("# inspections · # unique schools · % with teaching going on", "कुल निरीक्षण · अलग-अलग विद्यालय · शिक्षण जारी वाले %"), ALL),
  ("kk", ("Kayakalp saturation", "कायाकल्प संतृप्ति"), ("Kayakalp saturation (19 parameters)", "कायाकल्प संतृप्ति (19 पैरामीटर)"),
   qrefs("1.1") + "–" + qrefs("1.6") + ", " + qrefs("1.8") + "–" + qrefs("1.20"),
   ("Parameters functional, 0–19", "क्रियाशील पैरामीटर, 0–19"),
   ("% schools with all 19 · average per school · % for each parameter · repair list (available but not functional)",
    "सभी 19 वाले विद्यालय % · प्रति विद्यालय औसत · प्रत्येक पैरामीटर का % · मरम्मत सूची (उपलब्ध परंतु अक्रियाशील)"), ALL),
  ("mhm", ("MHM corner", "MHM कॉर्नर"), ("MHM corner, napkins and safe disposal", "MHM कॉर्नर, नैपकिन एवं सुरक्षित निपटान"), qrefs("1.7"),
   ("Yes = option 4", "हाँ = विकल्प 4"), ("% schools on option 4 · count for each option", "विकल्प 4 वाले विद्यालय % · प्रत्येक विकल्प की गिनती"),
   ("Composite and Upper Primary schools", "कंपोजिट एवं उच्च प्राथमिक विद्यालय")),
  ("cg", ("Composite grant use", "कंपोजिट ग्रांट उपयोग"), ("Composite grant utilisation", "कंपोजिट ग्रांट का उपयोग"), qrefs("1.21"),
   ("Spent ÷ available", "व्यय ÷ उपलब्ध"), ("Σ spent ÷ Σ available", "Σ व्यय ÷ Σ उपलब्ध"), ("Schools with a grant available", "जिन विद्यालयों में धनराशि उपलब्ध है")),
  ("use", ("Facilities used", "सुविधाओं का उपयोग"), ("Students using basic facilities", "विद्यार्थियों द्वारा मूलभूत सुविधाओं का उपयोग"), qrefs("1.23"), YNS, PYES, ALL),
 ]),
 (("Mid-day meal", "मध्याह्न भोजन"), [
  ("mdm", ("MDM as per norm", "मानक अनुसार भोजन"), ("MDM served as per norm", "मानक अनुसार मध्याह्न भोजन"), qrefs("2.1"), YNS, ("% schools Yes · remarks listed", "‘हाँ’ वाले विद्यालय % · टिप्पणियों की सूची"), ALL),
  ("milk", ("Milk on Wednesday", "बुधवार को दूध"), ("Milk given on Wednesday", "बुधवार को दूध वितरण"), qrefs("2.2"), YNS, PYES, ALL),
  ("uptake", ("MDM uptake", "भोजन ग्रहण %"), ("MDM uptake (today and last 3 days)", "भोजन ग्रहण % (आज एवं पिछले 3 दिवस)"), qrefs("2.3", "2.4", "2.5"),
   ("Today: 2.4 ÷ 2.3 · 3-day: average of 2.5 ÷ 2.3", "आज: 2.4 ÷ 2.3 · 3 दिवस: 2.5 का औसत ÷ 2.3"),
   ("Σ ate today ÷ Σ on register · same for the 3-day average", "Σ आज भोजन करने वाले ÷ Σ पंजिका में दर्ज · 3 दिवस हेतु भी यही"), ("Schools with 2.3 &gt; 0", "जहाँ 2.3 &gt; 0")),
  ("inputs", ("MDM inputs", "भोजन संसाधन"), ("Honorarium, conversion cost and food grain up to date", "मानदेय, परिवर्तन लागत एवं खाद्यान्न की स्थिति"),
   qrefs("2.7", "2.8", "2.9", "2.10", "2.11", "2.12"), ("Yes / No for each · months pending", "प्रत्येक हेतु हाँ / नहीं · लंबित माह"),
   ("% schools Yes for each · average months pending", "प्रत्येक हेतु ‘हाँ’ वाले विद्यालय % · औसत लंबित माह"), ("School-run MDM (2.6 = School)", "विद्यालय द्वारा संचालित (2.6 = विद्यालय)")),
 ]),
 (("PM SHRI", "पी.एम. श्री"), [
  ("tlm", ("PM SHRI TLM", "पी.एम. श्री टी.एल.एम."), ("PM SHRI: TLM in use", "पी.एम. श्री: टी.एल.एम. का उपयोग"), qrefs("2.14", "2.14a", "2.14b", "2.14c", "2.14d", "2.15"),
   ("Yes / No · ratings or reason", "हाँ / नहीं · स्थिति या कारण"), ("% schools Yes · count for each reason", "‘हाँ’ वाले विद्यालय % · प्रत्येक कारण की गिनती"), PM),
  ("sports", ("PM SHRI sports", "पी.एम. श्री खेल"), ("PM SHRI: sports material in use", "पी.एम. श्री: खेल सामग्री का उपयोग"), qrefs("2.16"),
   ("Yes = available and functional", "हाँ = उपलब्ध एवं क्रियाशील"), PYES, PM),
 ]),
 (("Academic", "अकादमिक"), [
  ("tatt", ("Teacher attendance", "शिक्षक उपस्थिति"), ("Teacher attendance", "शिक्षक उपस्थिति"), qrefs("3.1"),
   ("Present = working − absent", "उपस्थित = कार्यरत − अनुपस्थित"), ("Σ present ÷ Σ working · absence other than government duty", "Σ उपस्थित ÷ Σ कार्यरत · सरकारी ड्यूटी के अतिरिक्त अनुपस्थिति"),
   ("Working teachers", "कार्यरत शिक्षक")),
  ("udise", ("UDISE+ match", "UDISE+ मिलान"), ("UDISE+ data matches the school", "UDISE+ डाटा का मिलान"), qrefs("3.3"), YNS, ("% schools Yes · list of differences", "‘हाँ’ वाले विद्यालय % · अंतर की सूची"), ALL),
  ("pra", ("Prashast screening", "प्रशस्त स्क्रीनिंग"), ("All children screened on Prashast 2.0", "प्रशस्त–2.0 से सभी बच्चों की स्क्रीनिंग"), qrefs("3.4"), YNS, PYES, ALL),
  ("multi", ("Classes sharing a room", "एक कक्ष, कई कक्षाएँ"), ("More than one class in a room", "एक कक्ष में एक से अधिक कक्षाएँ"), qrefs("3.5"), YNS, ("% schools Yes (lower is better)", "‘हाँ’ वाले विद्यालय % (कम होना बेहतर)"), ALL),
  ("oosc", ("Out-of-school children", "आउट ऑफ स्कूल बच्चे"), ("Out-of-school children and support", "आउट ऑफ स्कूल बच्चे एवं सहयोग"), qrefs("3.6", "3.7", "3.8"),
   ("Number · training Yes / No · Sharda upload Yes / No", "संख्या · प्रशिक्षण हाँ / नहीं · शारदा अपलोड हाँ / नहीं"),
   ("Σ children · % schools giving training · % uploading on Sharda", "Σ बच्चे · प्रशिक्षण देने वाले % · शारदा पर अपलोड करने वाले %"), ("All schools for the count; schools with 3.6 &gt; 0 for the %", "गिनती हेतु सभी; % हेतु जहाँ 3.6 &gt; 0")),
  ("satt", ("Student attendance", "छात्र उपस्थिति"), ("Student attendance on the day", "निरीक्षण दिवस पर छात्र उपस्थिति"), qrefs("3.9"),
   ("Band chosen", "चुनी गई श्रेणी"), ("% schools in each band", "प्रत्येक श्रेणी में विद्यालय %"), ALL),
  ("tb", ("Textbooks", "पाठ्यपुस्तक"), ("Textbooks given as per norm", "मानक अनुसार पाठ्यपुस्तक वितरण"), qrefs("3.10"), YNS, PYES, ALL),
  ("toll", ("Toll-free number", "टोल फ्री नंबर"), ("Toll-free number displayed", "टोल फ्री नंबर प्रदर्शित"), qrefs("3.11"), YNS, PYES, ALL),
  ("tt", ("Timetable", "समय सारणी"), ("Timetable made and displayed", "समय सारणी बनी एवं प्रदर्शित"), qrefs("3.12"), ("Yes = made and displayed", "हाँ = बनी है एवं प्रदर्शित"), PYES, ALL),
  ("teach", ("Classroom practice", "कक्षा शिक्षण"), ("Classroom practice (4 questions)", "कक्षा शिक्षण (4 प्रश्न)"), qrefs("3.13", "3.14", "3.15", "3.16"),
   ("Yes / No for each", "प्रत्येक हेतु हाँ / नहीं"), ("% schools Yes for each", "प्रत्येक हेतु ‘हाँ’ वाले विद्यालय %"), ALL),
  ("talika", ("NIPUN Talika", "निपुण तालिका"), ("NIPUN Talika in regular use", "निपुण तालिका का नियमित उपयोग"), qrefs("3.17"), ("Yes = available and used regularly", "हाँ = उपलब्ध एवं नियमित उपयोग"), PYES, ALL),
  ("hpc", ("HPC", "HPC"), ("HPC filled and shared with parents", "HPC अभिभावकों के साथ साझा"), qrefs("3.19"), ("Yes = option 3", "हाँ = विकल्प 3"), ("% schools on option 3 · count for each option", "विकल्प 3 वाले विद्यालय % · प्रत्येक विकल्प की गिनती"), ALL),
  ("lib", ("Library", "पुस्तकालय"), ("Active library and books issued", "सक्रिय पुस्तकालय एवं पुस्तक निर्गत"), qrefs("3.21", "3.22"), ("Yes / No for each", "प्रत्येक हेतु हाँ / नहीं"), ("% schools Yes for each", "प्रत्येक हेतु ‘हाँ’ वाले विद्यालय %"), ALL),
  ("sc", ("Smart class", "स्मार्ट क्लास"), ("Smart class available and used", "स्मार्ट क्लास उपलब्ध एवं उपयोग में"), qrefs("3.24", "3.25", "3.26"),
   ("Option chosen", "चुना गया विकल्प"), ("% available · % used, of available · hours · reason counts", "उपलब्ध % · उपलब्ध में से उपयोग % · घंटे · कारणों की गिनती"), ALL),
  ("ict", ("ICT lab", "ICT लैब"), ("ICT lab available and used", "ICT लैब उपलब्ध एवं उपयोग में"), qrefs("3.27", "3.27a", "3.27b"),
   ("Option chosen", "चुना गया विकल्प"), ("Same as smart class", "स्मार्ट क्लास के समान"), ALL),
  ("smc", ("SMC meetings", "एस.एम.सी. बैठक"), ("Monthly SMC meeting and register", "मासिक एस.एम.सी. बैठक एवं रजिस्टर"), qrefs("3.28"), YNS, PYES, ALL),
  ("arp", ("ARP / SRG support", "ए.आर.पी. / एस.आर.जी. सहयोग"), ("ARP / SRG feedback to teachers", "ए.आर.पी. / एस.आर.जी. से फीडबैक"), qrefs("3.29"), YNS, PYES, ALL),
  ("swm", ("Waste management", "कचरा प्रबंधन"), ("Waste rules known and 4 bins in use", "कचरा प्रबंधन नियम एवं 4 bins"), qrefs("3.32", "3.32a"), ("Yes = “Both”", "हाँ = “दोनों”"), PYES, ALL),
 ]),
 (("Administrative", "प्रशासनिक"), [
  ("dbt", ("DBT coverage", "DBT कवरेज"), ("DBT coverage 2026-27", "DBT कवरेज 2026-27"), qrefs("4.1"), ("Received ÷ total", "प्राप्त ÷ कुल"), ("Σ received ÷ Σ total students", "Σ धनराशि प्राप्त छात्र ÷ Σ कुल छात्र"), ("Students", "छात्र")),
  ("nipun", ("NIPUN timeline", "निपुण समयसीमा"), ("Expected NIPUN / grade-competent date", "निपुण / ग्रेड कंपीटेंट होने की संभावित तिथि"), qrefs("4.2"),
   ("Expected month", "संभावित माह"), ("Schools by expected quarter · barriers (4.3) listed", "संभावित तिमाही अनुसार विद्यालय · अवरोधों (4.3) की सूची"), ALL),
 ]),
]
IND = {r[0]: r[1] for _, rows in IND_GROUPS for r in rows}
N_IND = len(IND)

# ------------------------------------------------------------ questions
def Q(n, en, hi, typ, opts=None, ind=(), flags=(), **data):
    ind = (ind,) if isinstance(ind, str) else ind
    if ind: data["k"] = "1"
    return dict(n=n, en=en, hi=hi, typ=typ, opts=opts, ind=ind, flags=list(flags), data=data)

def B(en, hi, *items):
    return (en, hi, list(items))

def KK(n, en, hi):
    return Q(n, en, hi, "opt", AF, "kk")

SECTIONS = [
 dict(step="00", title=("School profile", "विद्यालय विवरण"), items=[
   Q("P1", "School name", "स्कूल का नाम", "auto", ind="visit"),
   Q("P2", "School address", "स्कूल का पता", "auto"),
   Q("P3", "School type", "स्कूल का प्रकार", "auto", flags=[("f-key", "Decides 1.7", "1.7 तय करता है")]),
   Q("P4", "Total teachers", "कुल अध्यापक", "auto"),
   Q("P5", "Total students", "कुल विद्यार्थी", "auto"),
   Q("P6", "Is teaching going on in the school?", "क्या स्कूल में शिक्षण कार्य चल रहा है?", "tick", ind="visit",
     flags=[("f-ups", "Next step not given if unticked", "टिक न होने पर आगे क्या हो, यह नहीं दिया गया")]),
   Q("P7", "Take a photo of the school", "स्कूल की फोटो खीचे", "photo"),
 ]),
 dict(step="01", title=("Section 1 · School (Kayakalp) inspection", "अनुभाग 1 · विद्यालय (कायाकल्प) निरीक्षण से सम्बंधित प्रश्न"), items=[
   KK("1.1", "Does the school have adequate safe and clean drinking water? (India Mark-2 hand pump, or a piped connection from Jal Nigam or another agency)",
      "क्या विद्यालय में सुरक्षित एवं स्वच्छ पेयजल की समुचित सुविधा है? (इंडिया मार्क-2 हैंड पंप या जल निगम अथवा किसी अन्य संस्था द्वारा पेयजल का पाइप वाटर कनेक्शन हो)"),
   KK("1.2", "Does the school have a running-water connection with a submersible pump and water tank?", "क्या विद्यालय में सबमर्शिबल पंप एवं वाटर टैंक के साथ रनिंग वाटर कनेक्शन की व्यवस्था है?"),
   KK("1.3", "Is a functional, usable toilet (latrine) available for boys?", "क्या बालकों के लिये क्रियाशील एवं प्रयोग योग्य शौचालय (लैट्रिन) उपलब्ध है?"),
   KK("1.4", "Is a usable, functional toilet (latrine) available for girls?", "क्या बालिकाओं के लिये प्रयोग योग्य एवं क्रियाशील शौचालय (लैट्रिन) उपलब्ध है?"),
   KK("1.5", "Is a usable, functional urinal available for boys?", "क्या बालकों के लिये प्रयोग योग्य एवं क्रियाशील मूत्रालय (यूरिनल) उपलब्ध है?"),
   KK("1.6", "Is a usable, functional urinal available for girls?", "क्या बालिकाओं के लिये प्रयोग योग्य एवं क्रियाशील मूत्रालय (यूरिनल) उपलब्ध है?"),
   B("If P3 = Composite or Upper Primary", "यदि P3 = कंपोजिट या उच्च प्राथमिक",
     Q("1.7", "Has an MHM corner been set up, with sanitary napkins provided to all girls and a system for their safe disposal?",
       "क्या MHM कॉर्नर की स्थापना करते हुए सभी बालिकाओं को सेनेटरी नैपकिन उपलब्ध करायी जाती है तथा सेनेटरी नैपकिन के सुरक्षित निपटान की व्यवस्था है? (only composite and UPS)",
       "opt", MHM, "mhm", hl="1", ups="1")),
   KK("1.8", "Do all toilets and urinals have a proper, continuous tap-water supply?", "क्या विद्यालय के सभी शौचालयों एवं मूत्रालयों में निरंतर नल-जल आपूर्ति की समुचित व्यवस्था है?"),
   KK("1.9", "Are proper tiles neatly fitted in all toilets and urinals?", "क्या सभी शौचालयों एवं मूत्रालयों में सुव्यवस्थित रूप से समुचित टाइल्स लगे हुए है?"),
   KK("1.10", "Has a disabled-friendly toilet been built for children with disabilities?", "क्या विद्यालय में दिव्यांग बच्चों के लिये दिव्यांग मैत्री शौचालय निर्मित है?"),
   KK("1.11", "Are there enough functional group handwashing units? (one tap per 10–12 children, on a continuous water supply)",
      "क्या विद्यालय में पर्याप्त संख्या में क्रियाशील ग्रुप हैण्डवाशिंग यूनिट की सुविधा उपलब्ध है? (प्रति 10-12 बच्चों पर अविरल जल आपूर्ति से जुड़ी एक टोंटी के साथ हो)"),
   KK("1.12", "Are the classroom floors marble, Kota stone or strong tiles?", "क्या कक्षा-कक्ष की फर्श मार्बल/कोटा स्टोन अथवा मजबूत टाइल्स युक्त है?"),
   KK("1.13", "Does every classroom have an unbroken blackboard / greenboard at the right height, well painted black or green?",
      "क्या प्रत्येक कक्षा-कक्ष में ब्लैक बोर्ड/ग्रीन बोर्ड टूट-फूट रहित, उचित उँचाई पर काले/हरे रंग से अच्छी तरह रंगा हुआ है?"),
   KK("1.14", "Are desks and benches available for all children in all classes?", "क्या सभी कक्षाओं के सभी बच्चों के पठन-पाठन के लिये डेस्क और बेंच उपलब्ध है?"),
   KK("1.15", "Is the kitchen built with a pucca floor and roof, and painted walls?", "क्या विद्यालय के रसोईघर पक्के फर्श, छत एवं दीवारों की रंगाई-पोताई के साथ निर्मित है?"),
   KK("1.16", "Are the school campus and classroom walls painted?", "क्या विद्यालय परिसर एवं कक्षा-कक्ष की दीवारें रंगाई-पुताई से सुसज्जित हैं?"),
   KK("1.17", "Is there a ramp outside the classrooms for persons with disabilities, with a proper 1:12 slope, no obstruction, and a railing?",
      "क्या कक्षा के बाहर दिव्यांगों के लिये 1:12 के अनुपात में उचित ढाल, अवरोध रहित, रेलिंग युक्त रैंप निर्मित है?"),
   KK("1.18", "Is the campus fully enclosed by a boundary wall, with a main gate?", "क्या विद्यालय परिसर पूर्ण रूप से चहारदीवारी से घिरा हुआ एवं मुख्य द्वार से युक्त है?"),
   KK("1.19", "Do all classrooms have lights and fans with electricity supply and safe wiring?", "क्या समस्त कक्षा-कक्षों में विद्युत आपूर्ति और सुरक्षित वायरिंग के साथ लाइट व पंखे लगे हुए हैं?"),
   Q("1.20", "Does the school have a proper electricity connection and electricity supply?", "क्या विद्यालय में समुचित विद्युत संयोजन एवं समुचित विद्युत आपूर्ति की सुविधा उपलब्ध है?", "yn", YN, "kk"),
   Q("1.21", "What is the status of use of the composite grant?", "विद्यालय में कंपोजिट ग्रांट में दी गयी धनराशि का उपयोग की स्थिति?", "num3",
     ("Amount available · Amount spent · Balance", "उपलब्ध धनराशि · व्यय धनराशि · शेष धनराशि"), "cg"),
   Q("1.22", "Did the head teacher / teachers say that the Gram Pradhan has supported Operation Kayakalp?",
     "क्या विद्यालय के प्रधानाचार्य / अध्यापक द्वारा आपरेशन कायाकल्प में ग्राम प्रधान के सहयोग की बात कही गयी है?", "yn", YN),
   Q("1.23", "Are students using the basic infrastructure facilities? (ask the children and record)",
     "क्या विद्यार्थियों द्वारा मूलभूत अवस्थापना सुविधाओं का उपयोग किया जा रहा है? (बच्चों से पूछकर अंकित किया जाये)", "yn", YN, "use", hl="1"),
 ]),
 dict(step="02", title=("Section 2 · Mid-day meal", "अनुभाग 2 · मध्याह्न भोजन से संबंधित प्रश्न"), items=[
   Q("2.1", "Is the mid-day meal served to all students properly and in the prescribed quantity?", "क्या विद्यालय के सभी छात्र-छात्राओं को मध्याह्न भोजन उचित व्यवस्था के साथ और निर्धारित मात्रा में परोसा जाता है", "ynr", YN, "mdm"),
   Q("2.2", "Is milk given to all students every Wednesday?", "क्या विद्यालय के सभी छात्र-छात्राओं को प्रत्येक बुधवार को दूध का वितरण किया जा रहा है", "yn", YN, "milk"),
   Q("2.3", "Total students recorded in the mid-day meal register", "मध्याह्न भोजन पंजिका में दर्ज कुल छात्र-छात्राओं की संख्या", "nump", None, "uptake"),
   Q("2.4", "Total students eating the mid-day meal (if no students are present, photograph the register)",
     "मध्याह्न भोजन ग्रहण करने वाले कुल छात्र-छात्राओं की संख्या (यदि छात्र-छात्राएं उपलब्ध नहीं है तो पंजिका की फोटो लें)", "nump", None, "uptake"),
   Q("2.5", "Total students who ate the mid-day meal on each of the last three days", "गत पिछले तीन दिवस में मध्याह्न भोजन ग्रहण करने वाले कुल छात्र-छात्राओं की संख्या", "num3",
     ("Day 1 · Day 2 · Day 3", "प्रथम दिवस · द्वितीय दिवस · तृतीय दिवस"), "uptake"),
   Q("2.6", "Who runs the mid-day meal in the school?", "विद्यालय में मध्याह्न भोजन का संचालन किसके द्वारा किया जा रहा है", "opt", ("School · NGO", "विद्यालय · NGO"), flags=[KEY]),
   B("If 2.6 = School", "यदि 2.6 = विद्यालय",
     Q("2.7", "Is the cook’s honorarium being paid?", "क्या रसोइया का मानदेय भुगतान किया जा रहा है?", "yn", YN, "inputs", mdm="school"),
     B("If 2.7 = Yes", "यदि 2.7 = हाँ", Q("2.8", "Up to which month has the cook’s honorarium been paid?", "रसोइया के मानदेय का भुगतान किस माह तक किया जा चुका है", "month", None, "inputs", mdm="school")),
     Q("2.9", "Is conversion cost available in the school?", "क्या विद्यालय में परिवर्तन लागत की उपलब्धता है?", "yn", YN, "inputs", mdm="school"),
     B("If 2.9 = Yes", "यदि 2.9 = हाँ", Q("2.10", "Up to which month has conversion cost been provided?", "विद्यालय में परिवर्तन लागत किस माह तक उपलब्ध कराई जा चुकी है", "month", None, "inputs", mdm="school")),
     Q("2.11", "Is enough food grain available in the school?", "क्या विद्यालय में पर्याप्त मात्रा में खाद्यान्न उपलब्ध है?", "yn", YN, "inputs", mdm="school"),
     B("If 2.11 = Yes", "यदि 2.11 = हाँ", Q("2.12", "Up to which month has food grain been provided?", "विद्यालय में खाद्यान्न किस माह तक उपलब्ध कराया जा चुका है", "month", None, "inputs", mdm="school"))),
 ]),
 dict(step="2B", title=("Section 2 (continued) · PM SHRI schools", "अनुभाग 2 (जारी) · पी.एम. श्री विद्यालय"), items=[
   Q("2.13", "Is your school a PM SHRI school?", "क्या आपका विद्यालय पी. एम. श्री. विद्यालय है?", "yn", YN, flags=[KEY]),
   B("If 2.13 = Yes", "यदि 2.13 = हाँ",
     Q("2.14", "Is the TLM provided to PM SHRI schools being used?", "पी.एम. श्री विद्यालयों में उपलब्ध कराये जा रहे टी.एल.एम. का उपयोग किया जा रहा है?", "yn", YN, "tlm", [KEY], pm="1", hl="1"),
     B("If 2.14 = Yes", "यदि 2.14 = हाँ",
       Q("2.14a", "Teachers use TLM regularly and effectively in their teaching.", "शिक्षक अपने शिक्षण कार्य में टी. एल. एम. का नियमित रूप से प्रभावी प्रयोग कर रहे हैं।", "dd", None, "tlm", [NOSCALE], pm="1"),
       Q("2.14b", "Children also do learning activities using TLM.", "बच्चों द्वारा भी टी.एल.एम. के माध्यम से सीखने की गतिविधियाँ की जा रही हैं।", "dd", None, "tlm", [NOSCALE], pm="1"),
       Q("2.14c", "TLM is used in a way that fits the subject and class.", "टी.एल.एम. का उपयोग विषयवार और कक्षा अनुसार प्रासंगिक रूप से किया जा रहा है।", "dd", None, "tlm", [NOSCALE], pm="1"),
       Q("2.14d", "Use of TLM has increased children’s interest and participation in learning.", "टी.एल.एम. के उपयोग से बच्चों में सीखने की रुचि और सहभागिता बढ़ी है।", "dd", None, "tlm", [NOSCALE], pm="1")),
     B("If 2.14 = No", "यदि 2.14 = नहीं",
       Q("2.15", "If TLM is not being used, choose the right reason from the following:", "यदि टी.एल.एम. का उपयोग नहीं किया जा रहा है, तो निम्नलिखित में से उपयुक्त कारण चुनें:", "dd", WHY_TLM, "tlm", [MERGED], pm="1")),
     Q("2.16", "Is the sports material bought with the PM SHRI sports grant being used regularly and effectively by children?",
       "पी.एम. श्री विद्यालयों में स्पोर्ट्स ग्रांट मद में अवमुक्त धनराशि से क्रय की गई स्पोर्ट्स सामग्री का बच्चों द्वारा नियमित एवं प्रभावी प्रयोग कराया जा रहा है?", "opt", AF, "sports", pm="1"),
     Q("2.17", "Give details of the sports material (e.g. chess, football).", "स्पोर्ट्स सामग्री का विवरण (जैसे- शतरंज, फुटबॉल, इत्यादि) भरें।", "text", pm="1"),
     Q("2.18", "Upload a geo-tagged photo of the sports material (required) and of children playing (optional).", "खेल सामग्री (आवश्यक) एवं खेलते हुए बच्चों (वैकल्पिक) की जियो टैग फोटो अपलोड करें!", "photo", pm="1")),
 ]),
 dict(step="03", title=("Section 3 · Academic activities", "अनुभाग 3 · अकादमिक गतिविधियों का क्रियान्वयन"), items=[
   Q("3.1", "Total number of staff working in the school", "विद्यालय में कुल कार्यरत शिक्षकों की संख्या", "num7", STAFF, "tatt"),
   Q("3.2", "Student enrolment in the school", "स्कूल में छात्र-छात्राओं का नामांकन", "num3p", ("Boys · Girls · Total", "बालक · बालिका · योग")),
   Q("3.3", "Does the school, student and teacher data in UDISE+ fully match the actual position in the school? If not, which details differ and what is being done to correct them?",
     "क्या UDISE+ में दर्ज विद्यालय, विद्यार्थी एवं शिक्षक संबंधी डाटा विद्यालय की वास्तविक स्थिति से पूर्णतः मेल खाता है? यदि नहीं, तो कौन कौन से विवरण में अंतर है और उसके सुधार हेतु क्या कार्यवाही की जा रही है?",
     "ynd", ("Yes · No (give details)", "हाँ · नहीं (विवरण दें)"), "udise"),
   Q("3.4", "Have all children in the school been screened through the ‘Prashast 2.0’ app?", "क्या विद्यालय में 'प्रशस्त–2.0' ऐप के माध्यम से सभी बच्चों की स्क्रीनिंग की गयी है?", "yn", YN, "pra", hl="1"),
   Q("3.5", "Are more than one class being run in the same room in this school?", "क्या इस विद्यालय में एक ही कक्ष में एक से अधिक कक्षाओं का संचालन किया जा रहा है?", "yn", YN, "multi", hl="1"),
   Q("3.6", "How many out-of-school children are there in your school? (enter 0 if none)", "आपके विद्यालय में कितने आउट ऑफ स्कूल बच्चे हैं? (यदि कोई नहीं तो 0 भरें)", "num", None, "oosc", [KEY], hl="1"),
   B("If 3.6 is not 0", "यदि 3.6, 0 नहीं है",
     Q("3.7", "Are these children being given special training based on the condensed curriculum?", "क्या इन बच्चों को संघनित पाठ्यक्रम पर आधारित विशेष प्रशिक्षण दिया जा रहा है?", "yn", YN, "oosc", hl="1"),
     Q("3.8", "Is the nodal teacher uploading the attendance and assessment details of out-of-school children on the Sharda app?", "क्या नोडल अध्यापक द्वारा आउट ऑफ स्कूल बच्चों की उपस्थिति एवं आकलन का विवरण शारदा एप पर अपलोड किया जा रहा है?", "yn", YN, "oosc", hl="1")),
   Q("3.9", "What is the student attendance percentage in the school on the day of inspection?", "निरीक्षण दिवस पर विद्यालय में छात्र-छात्राओं की उपस्थिति प्रतिशत कितना है?", "opt",
     ("Less than 50% · 50–75% · More than 75%", "50% से कम · 50-75% · 75% से अधिक"), "satt", hl="1"),
   Q("3.10", "Have all students been given this academic year’s subject-wise textbooks as per the norm?", "क्या सभी छात्र/छात्राओं को इस अकादमिक वर्ष के विषयवार पाठ्यपुस्तक का वितरण मानक के अनुसार किया जा चुका है?", "yn", YN, "tb", hl="1"),
   Q("3.11", "Has the toll-free number 18008893277 been pasted / painted on the school’s outer wall?", "क्या विद्यालय में टोल फ्री नंबर 18008893277 स्कूल के बाहरी दीवार पे चिपकाया / पेंट कराया गया है", "ynp", YN, "toll"),
   Q("3.12", "Has a timetable been made and put up on the wall?", "क्या विद्यालय में समय सारणी बनी हुई है एवं दीवार पर चस्पा की गई है?", "opt", TIMETABLE, "tt", hl="1"),
   Q("3.13", "Are teachers using the 10 points of teaching (10-Point Toolkit) effectively in class?", "क्या शिक्षकों द्वारा शिक्षण के 10 बिंदुओं (10 पॉइंट Toolkit) का कक्षा शिक्षण में प्रभावी उपयोग किया जा रहा है?", "yn", YN, "teach"),
   Q("3.14", "Are teachers using lesson plans or the teacher guide (Sandarshika)?", "शिक्षकों द्वारा पाठ योजना या शिक्षक संदर्शिका का उपयोग किया जा रहा है?", "yn", YN, "teach"),
   Q("3.15", "Teachers have properly checked workbooks / children’s work.", "शिक्षकों द्वारा वर्कबुक / बच्चों का कार्य सही से जांचा गया है।", "yn", YN, "teach"),
   Q("3.16", "Are teachers doing catch-up teaching daily?", "क्या शिक्षकों द्वारा दैनिक रूप से कैच अप शिक्षण कार्य कराया जा रहा है?", "yn", YN, "teach", hl="1"),
   Q("3.17", "NIPUN Talika is being used in all classes (check this academic session’s Talika of any 2 classes at random)", "सभी कक्षाओं में निपुण तालिका का उपयोग किया जा रहा है (इस अकादमिक सत्र की किन्हीं 2 कक्षाओं की तालिका यादृच्छिक रूप से देखें)", "opt", TALIKA, "talika"),
   Q("3.18", "Upload a photo of the Talika.", "तालिका की फोटो अपलोड करें।", "photo", hl="1"),
   Q("3.19", "Is the school getting the Holistic Progress Card (HPC) printed and sharing student progress with parents?", "क्या विद्यालय द्वारा समग्र प्रगति पत्र (होलिस्टिक प्रोग्रेस कार्ड) का मुद्रण कराने के उपरांत विद्यार्थी प्रगति अभिभावकों के साथ साझा की जा रही है?", "opt", HPC, "hpc", hl="1"),
   Q("3.20", "Upload a photo of the Holistic Progress Card (HPC).", "समग्र प्रगति पत्र (होलिस्टिक प्रोग्रेस कार्ड) की फोटो अपलोड करें।", "photo", hl="1"),
   Q("3.21", "Is an active library running in the school?", "क्या विद्यालय में सक्रिय पुस्तकालय संचालित है?", "yn", YN, "lib"),
   Q("3.22", "Are library books issued to students to take home?", "क्या विद्यार्थियों को पुस्तकालय की पुस्तकें घर ले जाने हेतु निर्गत की जाती है?", "yn", YN, "lib", hl="1"),
   Q("3.23", "Upload a photo of library / reading activities.", "पुस्तकालय / रीडिंग गतिविधियों से संबंधित फोटो अपलोड करें।", "photo", hl="1"),
   Q("3.24", "Is a smart class available in the school?", "क्या विद्यालय में स्मार्ट क्लास उपलब्ध है?", "opt", AFU, "sc", [KEY]),
   B("If 3.24 = Available, functional and used", "यदि 3.24 = उपलब्ध, क्रियाशील एवं उपयोग",
     Q("3.25", "On average, how many hours is the smart class used?", "स्मार्ट क्लास का औसत उपयोग कितने घंटे किया जा रहा है?", "dd", HOURS, "sc")),
   B("If 3.24 = Available but not functional", "यदि 3.24 = उपलब्ध परंतु अक्रियाशील",
     Q("3.26", "If it is not functional, choose the right reason from the following:", "यदि अक्रियाशील है तो निम्नलिखित में से सही स्थिति चुनें-", "dd", WHY_SC, "sc", [MERGED])),
   Q("3.27", "Has an ICT lab been set up in the school?", "क्या विद्यालय में ICT लैब स्थापित की गयी है?", "opt", AFU, "ict", [KEY]),
   B("If 3.27 = Available, functional and used", "यदि 3.27 = उपलब्ध, क्रियाशील एवं उपयोग",
     Q("3.27a", "On average, how many hours is the ICT lab used?", "ICT लैब का औसत उपयोग कितने घंटे किया जा रहा है?", "dd", HOURS, "ict")),
   B("If 3.27 = Available but not functional", "यदि 3.27 = उपलब्ध परंतु अक्रियाशील",
     Q("3.27b", "If it is not functional, choose the right reason from the following:", "यदि अक्रियाशील है तो निम्नलिखित में से सही स्थिति चुनें कि क्यों अक्रियाशील है", "dd", WHY_ICT, "ict", [MERGED])),
   Q("3.28", "Is a School Management Committee (SMC) meeting held every month, and its register regularly maintained?", "क्या प्रतिमाह विद्यालय प्रबंध समिति (एस.एम.सी.) की बैठक आयोजित की जाती है एवं इसका रजिस्टर नियमित रूप से रखरखाव (मेंटेन) किया जाता है?", "yn", YN, "smc"),
   Q("3.29", "Are teachers being given suitable feedback and support by the ARP / SRG?", "क्या शिक्षकों को ए. आर. पी. / एस. आर. जी. से उपयुक्त फीडबैक एवं सहयोग दिया जा रहा है?", "yn", YN, "arp"),
   B("If there was a previous inspection", "यदि पहले निरीक्षण हुआ हो",
     Q("3.30", "What corrective action did the school take on the suggestions given in the last visit?", "पिछले विजिट के दौरान दिए गए सुझावों पर विद्यालय स्तर पर क्या सुधारात्मक कार्यवाही की गयी?", "text")),
   Q("3.31", "If the school has taken up any innovation, please share its details.", "यदि विद्यालय द्वारा कोई नवाचार संबंधी पहल की जा रही हो, तो कृपया उसका विवरण साझा करें।", "text", hl="1"),
   Q("3.32", "Do teachers know the provisions of the Solid Waste Management Rules, 2026, in theory and practice, and is the 4-bin system in use in the school?", "Solid Waste Management Rules, 2026 के प्राविधान के संबंध में क्या शिक्षक सैद्धांतिक एवं व्यावहारिक रूप से अभिज्ञ हैं तथा विद्यालय में 4 bins प्रणाली उपयोग में लाई जा रही है?", "yn", YN, "swm", [KEY], hl="1"),
   B("If 3.32 = Yes", "यदि 3.32 = हाँ",
     Q("3.32a", "Choose which applies:", "लागू विकल्प चुनें:", "dd", SWM, "swm",
       [("f-opt", "Three rows in the sheet, shown as one question", "शीट की तीन पंक्तियाँ, यहाँ एक प्रश्न के रूप में")], hl="1")),
 ]),
 dict(step="04", title=("Section 4 · Administrative", "अनुभाग 4 · प्रशासनिक"), items=[
   Q("4.1", "Have all students received the DBT amount (2026-2027)?", "क्या सभी छात्र / छात्राओं को DBT (सन 2026-2027) में धनराशि प्राप्त हुई अथवा नहीं?", "num3",
     ("Total students · Students who received it · Students left", "कुल छात्र · धनराशि प्राप्त छात्र · शेष छात्र"), "dbt"),
   Q("4.2", "In your view, by when can this school become a NIPUN / grade-competent school?", "आपके हिसाब से यह विद्यालय कब तक निपुण / ग्रेड कंपीटेंट विद्यालय बन सकता है?", "month", None, "nipun"),
   Q("4.3", "What is the biggest barrier to this school becoming a NIPUN / grade-competent school?", "इस विद्यालय के निपुण / ग्रेड कंपीटेंट विद्यालय बनने में सबसे बड़ा अवरोध क्या है?", "text"),
   Q("4.4", "Briefly describe the action taken to remove this barrier.", "इस अवरोध के समाधान हेतु की गई कार्यवाही का संक्षिप्त विवरण दें।", "text"),
   Q("4.5", "Remarks", "टिप्पणी", "text"),
   Q("4.6", "Upload a selfie of the inspecting officer", "निरीक्षण अधिकारी की सेल्फी (Selfie) अपलोड करें", "photo"),
 ]),
]

# ------------------------------------------------------------ render the flow
def walk(items, cond=False):
    for it in items:
        if isinstance(it, tuple):
            yield from walk(it[2], True)
        else:
            yield it, cond

def numbered(q):
    return re.fullmatch(r"\d\.\d+", q["n"]) is not None

ALLQ = [(q, c) for s in SECTIONS for q, c in walk(s["items"])]
N_NUM = sum(numbered(q) for q, _ in ALLQ)
N_COND = sum(numbered(q) and c for q, c in ALLQ)
N_PHOTO = sum("photo" in TYPES[q["typ"]][0].lower() for q, _ in ALLQ)
N_HL = sum(numbered(q) and q["data"].get("hl") == "1" for q, _ in ALLQ)

def render_q(q):
    ten, thi, tcls = TYPES[q["typ"]]
    attrs = "".join(f' data-{a}="{v}"' for a, v in q["data"].items())
    chips = "".join(f'<a class="kpi-badge" href="#ind-{i}">{S("Indicator", "संकेतक")} · {S(E(IND[i][0]), E(IND[i][1]))}</a>' for i in q["ind"])
    if q["data"].get("hl"):
        chips += f'<span class="flag f-hl">{S("Highlighted in sheet", "शीट में चिह्नित")}</span>'
    chips += "".join(f'<span class="flag {c}">{S(E(a), E(b))}</span>' for c, a, b in q["flags"])
    br = lambda t: re.sub(r" · (?=\d\. )", "<br>", E(t))   # numbered options: one per line
    opts = f'<div class="opts">{T(br(q["opts"][0]), br(q["opts"][1]))}</div>' if q["opts"] else ""
    return (f'<div class="q{" is-kpi" if q["ind"] else ""}" id="{qid(q["n"])}"{attrs}><span class="qn">{q["n"]}</span>'
            f'<div><div class="qt">{T(E(q["en"]), E(q["hi"]))}</div>{opts}{f"<div class=flags>{chips}</div>" if chips else ""}</div>'
            f'<span class="type {tcls}">{S(E(ten), E(thi))}</span></div>')

def render_items(items):
    return "".join(
        f'<div class="branch"><span class="cond"><x-en s>{E(it[0])}</x-en><x-sep> · </x-sep><x-hi j lang="hi">{E(it[1])}</x-hi></span>{render_items(it[2])}</div>'
        if isinstance(it, tuple) else render_q(it) for it in items)

def path(en_b, hi_b, en, hi):
    return f'<div class="path"><b>{T(en_b, hi_b)}</b>{T(en, hi)}</div>'

GATE = ('<div class="gate"><h3><span class="dia"></span>' + S("Who gets which questions", "किसे कौन से प्रश्न मिलेंगे") + '</h3><div class="paths">'
  + path("Upper Primary or Composite", "उच्च प्राथमिक या कंपोजिट", "Also gets 1.7 (MHM corner). Primary schools skip it.", "1.7 (MHM कॉर्नर) भी पूछा जाएगा। प्राथमिक विद्यालय में नहीं।")
  + path("MDM run by the school", "भोजन संचालन विद्यालय द्वारा", "Gets 2.7–2.12: honorarium, conversion cost and food grain. NGO-run schools skip them.", "2.7–2.12 पूछे जाएँगे: मानदेय, परिवर्तन लागत एवं खाद्यान्न। NGO संचालित में नहीं।")
  + path("PM SHRI school", "पी.एम. श्री विद्यालय", "Gets 2.14–2.18: TLM and sports material. Other schools skip them.", "2.14–2.18 पूछे जाएँगे: टी.एल.एम. एवं खेल सामग्री। अन्य विद्यालयों में नहीं।")
  + "</div></div>")

def render_chart():
    out = [f'<div class="node"><div class="pill-node">{S("Start inspection", "निरीक्षण प्रारंभ")}</div></div><div class="arrow"></div>']
    for i, s in enumerate(SECTIONS):
        qs = list(walk(s["items"]))
        n = len(qs) if i == 0 else sum(numbered(q) for q, _ in qs)
        c = sum(1 for q, x in qs if x and (i == 0 or numbered(q)))
        meta = S(f"{n} questions" + (f" · {c} conditional" if c else ""), f"{n} प्रश्न" + (f" · {c} शर्त आधारित" if c else ""))
        out.append(f'<div class="section"><div class="shead"><div class="step">{s["step"]}</div><div><div class="stitle">{T(E(s["title"][0]), E(s["title"][1]))}</div>'
                   f'<div class="smeta">{meta}</div></div></div><div class="sbody">{render_items(s["items"])}</div></div><div class="arrow"></div>')
        if i == 0:
            out.append(GATE + '<div class="arrow"></div>')
    out.append(f'<div class="node"><div class="pill-node end">{S("Submit inspection", "निरीक्षण जमा करें")}</div></div>')
    return "".join(out)

# ------------------------------------------------------------ indicators, logic, example, rules
def ind_table():
    rows = ""
    for (gen, ghi), items in IND_GROUPS:
        rows += f'<tr class="grp"><td class="l" colspan="5">{gen}<x-sep> · </x-sep><x-hi j lang="hi">{ghi}</x-hi></td></tr>'.replace(f">{gen}<", f"><x-en s>{gen}</x-en><", 1)
        for i, _, lng, qs, sch, roll, base in items:
            rows += (f'<tr id="ind-{i}"><td class="l"><b>{T(*lng)}</b></td><td class="l">{qs}</td><td class="small l">{T(*sch)}</td>'
                     f'<td class="small l">{T(*roll)}</td><td class="small l">{T(*base)}</td></tr>')
    h = [("Indicator", "संकेतक"), ("Questions", "प्रश्न"), ("School level", "विद्यालय स्तर"), ("Block · district · state", "ब्लॉक · जनपद · राज्य"), ("Counted over", "गणना का आधार")]
    return '<table class="tbl"><thead><tr>' + "".join(f"<th>{S(*x)}</th>" for x in h) + f"</tr></thead><tbody>{rows}</tbody></table>"

Y, N_, C = "yn-y", "yn-n", "lv"
def card(title, scope, qs, rows, logic):
    trs = "".join(f'<tr><td>{T(*a)}</td><td class="{c}">{S(*b) if c != C else T(*b)}</td></tr>' for a, b, c in rows)
    return (f'<article class="kpi"><div class="kpi-h"><div><div class="kpi-name">{T(*title)}</div><div class="kpi-scope">{T(*scope)}</div></div>'
            f'<div class="kpi-w"><span>{S("Proposed", "प्रस्तावित")}</span></div></div><div class="kq"><div class="kq-h" style="flex-wrap:wrap"><div>{qs}</div></div>'
            f'<table class="opt-tbl"><tbody>{trs}</tbody></table></div><div class="kpi-f">{T(*logic)}</div></article>')

YES, NO = ("✓ Yes", "✓ हाँ"), ("✗ No", "✗ नहीं")
CARDS = "".join([
 card(("Kayakalp saturation", "कायाकल्प संतृप्ति"), ("All schools inspected", "सभी निरीक्षित विद्यालय"), qrefs("1.1") + "–" + qrefs("1.6") + ", " + qrefs("1.8") + "–" + qrefs("1.20"),
   [(("Available and functional (or Yes in 1.20)", "उपलब्ध एवं क्रियाशील (या 1.20 में हाँ)"), YES, Y),
    (("Available but not functional", "उपलब्ध परंतु अक्रियाशील"), NO, N_), (("Not available (or No in 1.20)", "उपलब्ध नहीं (या 1.20 में नहीं)"), NO, N_)],
   ("School value = parameters that count as Yes, out of 19. A school is saturated only at 19 of 19. “Available but not functional” also goes on a repair list. 1.7 (MHM) is not one of the 19.",
    "विद्यालय का मान = 19 में से ‘हाँ’ वाले पैरामीटर। 19 में से 19 होने पर ही विद्यालय संतृप्त। “उपलब्ध परंतु अक्रियाशील” मरम्मत सूची में भी जाएगा। 1.7 (MHM) इन 19 में शामिल नहीं है।")),
 card(("Questions with three or four options", "तीन या चार विकल्प वाले प्रश्न"), ("Which option counts as Yes", "कौन सा विकल्प ‘हाँ’ माना जाएगा"), qrefs("1.7", "2.16", "3.12", "3.17", "3.19"),
   [(("1.7: napkins provided and safe disposal arranged", "1.7: नैपकिन उपलब्ध एवं सुरक्षित निपटान की व्यवस्था"), YES, Y),
    (("2.16: available and functional", "2.16: उपलब्ध एवं क्रियाशील"), YES, Y),
    (("3.12: timetable made and displayed", "3.12: समय सारणी बनी एवं प्रदर्शित"), YES, Y),
    (("3.17: Talika available and used regularly", "3.17: तालिका उपलब्ध एवं नियमित उपयोग"), YES, Y),
    (("3.19: HPC available and shared with parents", "3.19: HPC उपलब्ध एवं अभिभावकों से साझा"), YES, Y),
    (("Any other option", "कोई अन्य विकल्प"), NO, N_)],
   ("% = schools on the Yes option ÷ schools asked. The count for every option is shown beside it.", "% = ‘हाँ’ विकल्प वाले विद्यालय ÷ जिनसे प्रश्न पूछा गया। साथ में प्रत्येक विकल्प की गिनती।")),
 card(("MDM uptake", "भोजन ग्रहण %"), ("Schools with students on the register", "जिन विद्यालयों की पंजिका में छात्र दर्ज हैं"), qrefs("2.3", "2.4", "2.5"),
   [(("Today", "आज"), ("2.4 ÷ 2.3", "2.4 ÷ 2.3"), C), (("Last 3 days", "पिछले 3 दिवस"), ("(Day 1 + Day 2 + Day 3) ÷ 3 ÷ 2.3", "(प्रथम + द्वितीय + तृतीय) ÷ 3 ÷ 2.3"), C)],
   ("Block, district and state = Σ ate ÷ Σ on register. If more ate than are on the register, the record is flagged and left out until corrected.",
    "ब्लॉक, जनपद एवं राज्य = Σ भोजन करने वाले ÷ Σ पंजिका में दर्ज। यदि भोजन करने वाले दर्ज संख्या से अधिक हों, तो सुधार होने तक रिकॉर्ड गणना से बाहर।")),
 card(("MDM inputs up to date", "भोजन संसाधनों की स्थिति"), ("School-run MDM only", "केवल विद्यालय द्वारा संचालित"), qrefs("2.7", "2.8", "2.9", "2.10", "2.11", "2.12"),
   [(("Up to the month before the visit", "निरीक्षण से पिछले माह तक"), ("0 months pending", "0 माह लंबित"), C), (("Visit in Dec, paid up to Sep", "निरीक्षण दिसंबर में, भुगतान सितंबर तक"), ("2 months pending", "2 माह लंबित"), C)],
   ("Months pending = (visit month − 1) − the “up to” month, never below 0. Shown separately for honorarium, conversion cost and food grain.",
    "लंबित माह = (निरीक्षण माह − 1) − “किस माह तक”, न्यूनतम 0। मानदेय, परिवर्तन लागत एवं खाद्यान्न हेतु अलग-अलग।")),
 card(("Teacher attendance", "शिक्षक उपस्थिति"), ("Working teachers", "कार्यरत शिक्षक"), qrefs("3.1"),
   [(("Working teachers", "कार्यरत शिक्षक"), ("Head teacher + assistant teachers + Shiksha Mitra + instructors", "प्रधानाध्यापक + सहायक अध्यापक + शिक्षा मित्र + अनुदेशक"), C),
    (("Present", "उपस्थित"), ("Working − total absent", "कार्यरत − कुल अनुपस्थित"), C), (("Absent, not on duty", "बिना ड्यूटी अनुपस्थित"), ("Total absent − on government duty", "कुल अनुपस्थित − सरकारी ड्यूटी पर"), C)],
   ("Attendance % = Σ present ÷ Σ working. Class IV staff are left out. Assumes “total absent” counts teachers only and includes those on duty (open point 9).",
    "उपस्थिति % = Σ उपस्थित ÷ Σ कार्यरत। चतुर्थ श्रेणी कर्मचारी शामिल नहीं। मान लिया गया है कि “कुल अनुपस्थिति” केवल शिक्षकों की है और ड्यूटी वाले भी शामिल हैं (विचारणीय बिंदु 9)।")),
 card(("Smart class and ICT lab", "स्मार्ट क्लास एवं ICT लैब"), ("All schools inspected", "सभी निरीक्षित विद्यालय"), qrefs("3.24", "3.25", "3.26", "3.27", "3.27a", "3.27b"),
   [(("Available", "उपलब्ध"), ("(Used + not functional) ÷ schools inspected", "(उपयोग में + अक्रियाशील) ÷ निरीक्षित विद्यालय"), C), (("Used", "उपयोग में"), ("Functional and used ÷ available", "क्रियाशील एवं उपयोग में ÷ उपलब्ध"), C)],
   ("Two figures, so a district with few working labs is not mixed up with one that has many idle labs. Hours and reasons are shown as counts.",
    "दो अलग आँकड़े, ताकि कम पर चालू लैब वाला जनपद और अधिक पर बंद लैब वाला जनपद अलग दिखें। घंटे एवं कारण गिनती के रूप में।")),
])

EXAMPLE = [
 (("Kayakalp saturation", "कायाकल्प संतृप्ति"), ("15 functional, 2 not functional, 2 not available", "15 क्रियाशील, 2 अक्रियाशील, 2 उपलब्ध नहीं"), ("15 of 19 · not saturated · 2 on the repair list", "19 में से 15 · संतृप्त नहीं · 2 मरम्मत सूची में")),
 (("MHM corner", "MHM कॉर्नर"), ("1.7 not asked (primary school)", "1.7 नहीं पूछा गया (प्राथमिक विद्यालय)"), ("Left out of the base", "आधार से बाहर")),
 (("Composite grant use", "कंपोजिट ग्रांट उपयोग"), ("₹50,000 available, ₹35,000 spent", "₹50,000 उपलब्ध, ₹35,000 व्यय"), ("70%", "70%")),
 (("MDM uptake", "भोजन ग्रहण %"), ("120 on register · 96 ate today · 100, 104, 98 on the last 3 days", "पंजिका में 120 · आज 96 · पिछले 3 दिवस 100, 104, 98"), ("Today 80% · 3 days 84%", "आज 80% · 3 दिवस 84%")),
 (("Cook’s honorarium", "रसोइया मानदेय"), ("Paid up to Sep 2026, visit in Dec 2026", "सितंबर 2026 तक भुगतान, निरीक्षण दिसंबर 2026"), ("Yes · 2 months pending", "हाँ · 2 माह लंबित")),
 (("Teacher attendance", "शिक्षक उपस्थिति"), ("5 teachers, 2 absent (1 on government duty)", "5 शिक्षक, 2 अनुपस्थित (1 सरकारी ड्यूटी पर)"), ("60% present · 20% absent without duty", "60% उपस्थित · 20% बिना ड्यूटी अनुपस्थित")),
 (("Out-of-school children", "आउट ऑफ स्कूल बच्चे"), ("4 children · training Yes · Sharda upload No", "4 बच्चे · प्रशिक्षण हाँ · शारदा अपलोड नहीं"), ("4 · Yes · No", "4 · हाँ · नहीं")),
 (("NIPUN Talika", "निपुण तालिका"), ("Available but not in use", "उपलब्ध पर उपयोग में नहीं"), ("No", "नहीं")),
 (("Smart class", "स्मार्ट क्लास"), ("Available, functional and used · 1–2 hours", "उपलब्ध, क्रियाशील एवं उपयोग · 1-2 घंटे"), ("Available · Used", "उपलब्ध · उपयोग में")),
 (("DBT coverage", "DBT कवरेज"), ("160 students, 150 received", "160 छात्र, 150 को प्राप्त"), ("93.8%", "93.8%")),
]
RULES = [
 (("One record per school per month", "प्रति विद्यालय प्रति माह एक रिकॉर्ड"), ("The latest inspection in the month is used. The count of inspections includes every record.", "माह का नवीनतम निरीक्षण लिया जाएगा। निरीक्षणों की कुल संख्या में सभी रिकॉर्ड गिने जाएँगे।")),
 (("Totals, not averages of %", "प्रतिशतों का औसत नहीं"), ("For ratios, add up the schools’ numbers first, then divide.", "अनुपात हेतु पहले सभी विद्यालयों की संख्याएँ जोड़ें, फिर भाग दें।")),
 (("Skipped questions", "न पूछे गए प्रश्न"), ("A question that was not asked is left out. It does not count as No.", "जो प्रश्न नहीं पूछा गया वह गणना से बाहर रहेगा, ‘नहीं’ नहीं माना जाएगा।")),
 (("Filters", "फ़िल्टर"), ("District · block · school type · PM SHRI · who runs MDM · month", "जनपद · ब्लॉक · विद्यालय का प्रकार · पी.एम. श्री · भोजन संचालक · माह")),
 (("Checks before counting", "गणना से पूर्व जाँच"), ("2.4 and each day of 2.5 ≤ 2.3 · spent ≤ available · on duty ≤ absent ≤ working · boys + girls = total · DBT received + left = total. A record that fails is flagged.",
   "2.4 एवं 2.5 का प्रत्येक दिवस ≤ 2.3 · व्यय ≤ उपलब्ध · ड्यूटी पर ≤ अनुपस्थित ≤ कार्यरत · बालक + बालिका = योग · DBT प्राप्त + शेष = कुल। त्रुटि वाला रिकॉर्ड चिह्नित होगा।")),
]
OPEN = [
 (("P6 has no next step", "P6 के बाद का क्रम नहीं है"), ("If teaching is not going on, should the form stop, skip the classroom questions, or continue?", "यदि शिक्षण कार्य नहीं चल रहा, तो फॉर्म बंद हो, कक्षा संबंधी प्रश्न छोड़े जाएँ, या जारी रहे?")),
 (("“Not functional” for floors, tiles and walls", "फर्श, टाइल्स, दीवार के लिए “अक्रियाशील”"), ("1.9, 1.12, 1.16 and 1.18 cannot be “not functional”. Say what it means there (for example, damaged). 1.20 alone is Yes / No.", "1.9, 1.12, 1.16, 1.18 “अक्रियाशील” नहीं हो सकते। यहाँ इसका अर्थ तय करें (जैसे क्षतिग्रस्त)। केवल 1.20 हाँ / नहीं में है।")),
 (("1.7 options overlap", "1.7 के विकल्प आपस में मिलते हैं"), ("A school can fit both option 2 and option 3. Option 3 does not say whether napkins are provided.", "एक विद्यालय विकल्प 2 और 3 दोनों में आ सकता है। विकल्प 3 में नैपकिन की उपलब्धता स्पष्ट नहीं है।")),
 (("PM SHRI inside the MDM section", "पी.एम. श्री प्रश्न मध्याह्न भोजन में"), ("2.13–2.18 are not about meals. Also confirm that 2.16–2.18 are only for PM SHRI schools.", "2.13–2.18 भोजन से संबंधित नहीं हैं। यह भी स्पष्ट करें कि 2.16–2.18 केवल पी.एम. श्री विद्यालयों हेतु हैं।")),
 (("2.16 question and options differ", "2.16 का प्रश्न और विकल्प अलग हैं"), ("It asks if children use the material, but the options are about availability.", "प्रश्न उपयोग के बारे में है, पर विकल्प उपलब्धता के हैं।")),
 (("Dropdown options missing", "ड्रॉपडाउन के विकल्प नहीं हैं"), ("2.14a–d say “Dropdown” but give no options.", "2.14a–d में “Dropdown” लिखा है पर विकल्प नहीं दिए गए।")),
 (("Reasons: one or many?", "कारण: एक या अनेक?"), ("2.15, 3.26 and 3.27b: can the officer choose more than one? In 3.26, “not yet installed” and “not installed by the agency” overlap.", "2.15, 3.26, 3.27b: क्या एक से अधिक कारण चुने जा सकते हैं? 3.26 में “अभी इंस्टॉल नहीं” और “संस्था द्वारा इंस्टॉल नहीं” मिलते-जुलते हैं।")),
 (("Working but not used", "क्रियाशील पर उपयोग नहीं"), ("3.24 and 3.27 have no option for a smart class or lab that works but is not used for teaching.", "3.24 और 3.27 में ऐसी स्मार्ट क्लास / लैब का विकल्प नहीं है जो क्रियाशील है पर शिक्षण में उपयोग नहीं हो रही।")),
 (("Who counts as absent", "अनुपस्थित कौन"), ("3.1: does “total absent” include Class IV staff and teachers on government duty?", "3.1: क्या “कुल अनुपस्थिति” में चतुर्थ श्रेणी कर्मचारी एवं सरकारी ड्यूटी वाले शिक्षक शामिल हैं?")),
 (("3.9 as a number", "3.9 संख्या में"), ("Asking for the number present would let the app work out the exact %, since 3.2 already has enrolment.", "उपस्थित छात्रों की संख्या पूछने पर सटीक % निकल सकेगा, क्योंकि नामांकन 3.2 में है।")),
 (("3.32 and its follow-up disagree", "3.32 और उसका अगला प्रश्न"), ("3.32 = Yes needs both parts, yet the follow-up allows only one. A school doing one part may be marked No.", "3.32 = हाँ के लिए दोनों बातें ज़रूरी हैं, पर अगले प्रश्न में एक भी चुना जा सकता है। केवल एक करने वाला विद्यालय ‘नहीं’ में जा सकता है।")),
 (("Photos when there is nothing to show", "जब दिखाने को कुछ न हो तब फोटो"), ("3.18, 3.20 and 3.23 ask for a photo even if the Talika, HPC or library is not there.", "तालिका, HPC या पुस्तकालय न होने पर भी 3.18, 3.20, 3.23 फोटो माँगते हैं।")),
]
CHANGES = [
 (("New", "नए"), ("1.7 MHM corner · 1.23 use of facilities · 3.3 UDISE+ match · 3.4 Prashast 2.0 · 3.5 classes sharing a room · 3.6–3.8 out-of-school children · 3.9 student attendance · 3.12 timetable · 3.13–3.16 classroom practice · 3.17–3.18 NIPUN Talika · 3.19–3.20 HPC · 3.21–3.23 library · 3.28 SMC · 3.30 action since last visit · 3.31 innovation · 3.32 waste management · 4.3–4.4 barrier to NIPUN",
   "1.7 MHM कॉर्नर · 1.23 सुविधाओं का उपयोग · 3.3 UDISE+ मिलान · 3.4 प्रशस्त–2.0 · 3.5 एक कक्ष में कई कक्षाएँ · 3.6–3.8 आउट ऑफ स्कूल बच्चे · 3.9 छात्र उपस्थिति · 3.12 समय सारणी · 3.13–3.16 कक्षा शिक्षण · 3.17–3.18 निपुण तालिका · 3.19–3.20 HPC · 3.21–3.23 पुस्तकालय · 3.28 एस.एम.सी. · 3.30 पिछले विजिट पर कार्यवाही · 3.31 नवाचार · 3.32 कचरा प्रबंधन · 4.3–4.4 निपुण बनने में अवरोध")),
 (("Changed", "बदले गए"), ("Kayakalp: three options instead of a tick box · Smart class and ICT lab: one question with three options, fewer reasons · Textbooks: this academic year only · DBT: 2026-27 only · PM SHRI TLM: LEP wording dropped, shorter lists · Sports: three options · 4.2: “NIPUN / grade competent”",
   "कायाकल्प: टिक के स्थान पर तीन विकल्प · स्मार्ट क्लास एवं ICT लैब: तीन विकल्प वाला एक प्रश्न, कम कारण · पाठ्यपुस्तक: केवल यह अकादमिक वर्ष · DBT: केवल 2026-27 · पी.एम. श्री टी.एल.एम.: एल.ई.पी. हटाया गया, सूची छोटी · खेल: तीन विकल्प · 4.2: “निपुण / ग्रेड कंपीटेंट”")),
 (("Removed", "हटाए गए"), ("Repeated drinking-water and toilet questions · August unit test and its photos · 2024-25 and 2025-26 textbook and DBT questions · 50-word sports comment",
   "पेयजल एवं शौचालय के दोहराए गए प्रश्न · अगस्त यूनिट टेस्ट एवं उसकी फोटो · 2024-25 एवं 2025-26 के पाठ्यपुस्तक व DBT प्रश्न · खेल पर 50 शब्दों की टिप्पणी")),
]

def two_col(rows, h1, h2):
    body = "".join(f'<tr><td class="l"><b>{T(*a)}</b></td><td class="l">{T(*b)}</td></tr>' for a, b in rows)
    return f'<table class="tbl"><thead><tr><th>{S(*h1)}</th><th>{S(*h2)}</th></tr></thead><tbody>{body}</tbody></table>'

def example():
    body = "".join(f'<tr><td class="l"><b>{T(*a)}</b></td><td class="small l">{T(*b)}</td><td class="l">{T(*c)}</td></tr>' for a, b, c in EXAMPLE)
    return f'<table class="tbl"><thead><tr><th>{S("Indicator", "संकेतक")}</th><th>{S("Answers", "उत्तर")}</th><th>{S("Result", "परिणाम")}</th></tr></thead><tbody>{body}</tbody></table>'

def issues():
    return '<div class="issues">' + "".join(f'<div class="issue"><span>{i}</span><div><b>{T(*t)}</b><p>{T(*p)}</p></div></div>' for i, (t, p) in enumerate(OPEN, 1)) + "</div>"

def steps():
    data = [(("Inspection", "निरीक्षण"), ("Officer fills the form for one school.", "अधिकारी एक विद्यालय का फॉर्म भरते हैं।")),
            (("Check", "जाँच"), ("Numbers are checked for errors.", "संख्याओं की त्रुटि जाँच।")),
            (("Latest visit", "नवीनतम निरीक्षण"), ("One record per school per month.", "प्रति विद्यालय प्रति माह एक रिकॉर्ड।")),
            (("Filters", "फ़िल्टर"), ("District, block, school type, month.", "जनपद, ब्लॉक, विद्यालय का प्रकार, माह।")),
            (("Indicators", "संकेतक"), ("Yes / No or a ratio per school.", "प्रति विद्यालय हाँ / नहीं या अनुपात।")),
            (("Roll up", "समेकन"), ("Block, district and state totals.", "ब्लॉक, जनपद एवं राज्य का योग।"))]
    return "".join(f'<div class="pstep"><span>{i}</span><b>{T(*a)}</b>{T(*b)}</div>' for i, (a, b) in enumerate(data, 1))

def block(id_, num, en, hi, ten, thi, body):
    return (f'<section id="{id_}" class="block"><div class="eyebrow">{num} · {S(en, hi)}</div><h2>{T(ten, thi)}</h2><div class="yrule"></div>{body}</section>')

def stat(n, en, hi):
    return f'<div class="stat"><b>{n}</b><span>{S(en, hi)}</span></div>'

LANG = ('<div class="seg lang" role="group" aria-label="Language">'
        '<button type="button" data-l="both" class="on">English + हिन्दी</button><button type="button" data-l="en">English</button><button type="button" data-l="hi">हिन्दी</button></div>')

TOC = [("i-model", "Data model", "डेटा मॉडल"), ("i-flow", "Questionnaire", "प्रश्नावली"), ("i-ind", "Indicators", "संकेतक"), ("i-logic", "Indicator logic", "गणना विधि"),
       ("i-example", "Worked example", "उदाहरण"), ("i-rules", "Counting rules", "गणना के नियम"), ("i-open", "Open points", "विचारणीय बिंदु"), ("i-changes", "What changed", "क्या बदला")]
TOC_HTML = "".join(f'<a href="#{i}">{n} · {S(a, b)}</a>' for n, (i, a, b) in enumerate(TOC, 1))

def sw(style, en, hi):
    return f'<span><i class="sw" style="{style}"></i>{S(en, hi)}</span>'

FLOW = (f'<div class="legend">{sw("background:#e7f1fb;border:2px solid var(--blue)", "Feeds a proposed indicator", "प्रस्तावित संकेतक से जुड़ा")}'
  f'{sw("background:var(--yellow10);border:1px solid var(--yellow)", "Conditional question", "शर्त आधारित प्रश्न")}'
  f'{sw("background:var(--yellow)", "Decides later flow", "आगे का क्रम तय करता है")}'
  f'{sw("background:#fff;border:2px dashed #b88f00", "Highlighted yellow in the sheet", "शीट में पीले रंग से चिह्नित")}</div>'
  f'<div class="filters" id="i-filters" hidden><span class="tlabel">{S("Show for", "किसके लिए")}</span>'
  f'<div class="seg" data-f="t"><button type="button" data-v="all" class="on">{S("All schools", "सभी विद्यालय")}</button><button type="button" data-v="ps">{S("Primary", "प्राथमिक")}</button><button type="button" data-v="ups">{S("Upper Primary / Composite", "उच्च प्राथमिक / कंपोजिट")}</button></div>'
  f'<label class="chk"><input type="checkbox" id="iNonPm"> {S("Not PM SHRI", "पी.एम. श्री नहीं")}</label>'
  f'<label class="chk"><input type="checkbox" id="iNgo"> {S("MDM run by NGO", "भोजन NGO द्वारा")}</label>'
  f'<label class="chk"><input type="checkbox" id="iHl"> {S("Highlighted questions only", "केवल चिह्नित प्रश्न")}</label>{LANG}</div>'
  f'<div id="i-chart">{render_chart()}</div>')

APP = f"""
<div class="app" id="app-i" data-lang="both" hidden>
<header><div class="wrap">
  <div class="kicker">{S("Inspection checklist · revised 11.12 · dashboard logic draft", "निरीक्षण प्रश्नावली · संशोधित 11.12 · डैशबोर्ड गणना प्रारूप")}</div>
  <h1>{T("School inspection checklist", "विद्यालय निरीक्षण प्रश्नावली")}</h1>
  <div class="sub">{T("All the questions an officer answers during a school inspection, in order, and how the answers can become a dashboard. The checklist has no scoring of its own, so the indicators here are a proposal.",
     "निरीक्षण के दौरान अधिकारी द्वारा भरे जाने वाले सभी प्रश्न क्रमवार, और उत्तरों से डैशबोर्ड कैसे बन सकता है। प्रश्नावली में अंक या KPI नहीं दिए गए हैं, इसलिए यहाँ दिए संकेतक प्रस्ताव मात्र हैं।")}</div>
  <div class="stats">{stat(N_NUM, "questions", "प्रश्न")}{stat(4, "sections", "अनुभाग")}{stat(N_COND, "conditional questions", "शर्त आधारित प्रश्न")}{stat(N_PHOTO, "questions with a photo", "फोटो वाले प्रश्न")}{stat(N_IND, "proposed indicators", "प्रस्तावित संकेतक")}</div>
  <div class="langrow">{LANG}</div>
</div></header>
<nav class="toc"><div class="wrap">{TOC_HTML}</div></nav>
<main><div class="wrap">
{block("i-model", 1, "Data model", "डेटा मॉडल", "From one inspection to a dashboard", "एक निरीक्षण से डैशबोर्ड तक",
  f'<div class="pipeline">{steps()}</div><div class="formula">{T("<b>Yes / No indicator</b> = schools with Yes ÷ schools asked &nbsp;·&nbsp; <b>Ratio</b> = add up all schools’ numbers, then divide", "<b>हाँ / नहीं संकेतक</b> = ‘हाँ’ वाले विद्यालय ÷ जिनसे पूछा गया &nbsp;·&nbsp; <b>अनुपात</b> = सभी विद्यालयों की संख्याएँ जोड़कर भाग")}</div>')}
{block("i-flow", 2, "Questionnaire", "प्रश्नावली", "Inspection checklist, question by question", "निरीक्षण प्रश्नावली, क्रमवार प्रश्न", FLOW)}
{block("i-ind", 3, "Indicators", "संकेतक", "Proposed dashboard indicators", "प्रस्तावित डैशबोर्ड संकेतक", ind_table())}
{block("i-logic", 4, "Indicator logic", "गणना विधि", "Indicators that need a rule", "जिन संकेतकों के लिए नियम चाहिए", f'<div class="kpis">{CARDS}</div>')}
{block("i-example", 5, "Worked example", "उदाहरण", "One primary school, inspected in December 2026", "एक प्राथमिक विद्यालय, निरीक्षण दिसंबर 2026", example())}
{block("i-rules", 6, "Counting rules", "गणना के नियम", "Rules for every indicator", "सभी संकेतकों के नियम", two_col(RULES, ("Rule", "नियम"), ("What it means", "अर्थ")))}
{block("i-open", 7, "Open points", "विचारणीय बिंदु", "To settle before the dashboard is built", "डैशबोर्ड बनाने से पहले तय करने योग्य", issues())}
{block("i-changes", 8, "What changed", "क्या बदला", "Revised sheet (11.12) against the earlier one", "संशोधित शीट (11.12) बनाम पिछली शीट", two_col(CHANGES, ("Type", "प्रकार"), ("Questions", "प्रश्न")))}
</div></main>
<footer>Central Square Foundation · UP SPMU · Source: Inspection checklist Revised 11.12.pdf</footer>
</div>
"""

CSS = """
#app-i x-en,#app-i x-hi{display:block}
#app-i x-en[s],#app-i x-hi[s],#app-i x-hi[j]{display:inline}
#app-i x-hi{font-family:"Noto Sans Devanagari",var(--head)}
#app-i[data-lang=both] x-hi:not([s]):not([j]){font-size:.93em;line-height:1.6;margin-top:2px}
#app-i[data-lang=both] h1 x-hi,#app-i[data-lang=both] h2 x-hi{font-size:.72em;font-weight:600}
#app-i[data-lang=both] .opts x-hi,#app-i[data-lang=both] td.small x-hi{font-size:1em}
#app-i:not([data-lang=hi]) x-hi[s]{display:none}
#app-i[data-lang=hi] x-en,#app-i[data-lang=hi] x-sep,#app-i[data-lang=en] x-hi,#app-i[data-lang=en] x-sep{display:none}
#app-i[data-lang=hi] h1 x-hi,#app-i[data-lang=hi] h2 x-hi{line-height:1.35}
#app-i .opts{color:var(--fg2)}
#app-i .f-hl{background:#fff;color:#7a5f00;border:1px dashed #b88f00}
#app-i .langrow{margin-top:18px}
#app-i .langrow .lang{border-color:rgba(255,255,255,.4)}
#app-i .langrow .lang button{background:transparent;color:#fff;border-right-color:rgba(255,255,255,.4)}
#app-i .langrow .lang button.on{background:var(--yellow);color:var(--blue)}
#app-i .grp td{background:var(--blue10)!important;color:var(--blue);font:700 12.5px var(--head);letter-spacing:.03em}
#app-i .tbl th{text-align:left!important}
#app-i .tbl tr[id]{scroll-margin-top:60px}
#app-i .tbl tr:target td{background:var(--yellow20)}
#app-i .opt-tbl td.lv{width:58%;color:var(--fg2)}
#app-i .qref{margin:1px 0}
#app-i .stat{min-width:104px}
#app-i .branch .q.is-kpi{margin-left:0}
@media (max-width:720px){#app-i .branch{margin-left:8px;padding-left:12px}#app-i #i-filters .seg{display:flex;flex-wrap:wrap;width:100%}#app-i #i-filters .seg button{flex:1}}
"""

JS = """<script>
(function(){
  var app=document.getElementById('app-i'), f=document.getElementById('i-filters'); if(!f) return; f.hidden=false;
  function lang(l){
    app.dataset.lang=l;
    app.querySelectorAll('.lang button').forEach(function(b){var on=b.dataset.l===l;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on);});
    try{localStorage.setItem('hub-insp-lang',l);}catch(e){}
  }
  app.querySelectorAll('.lang button').forEach(function(b){b.addEventListener('click',function(){lang(b.dataset.l);});});
  var saved=null; try{saved=localStorage.getItem('hub-insp-lang');}catch(e){}
  lang(saved==='en'||saved==='hi'?saved:'both');
  var st={t:'all',nonpm:false,ngo:false,hl:false};
  function apply(){
    document.querySelectorAll('#i-chart .q').forEach(function(el){
      var d=el.dataset;
      el.classList.toggle('na',(st.t==='ps'&&d.ups==='1')||(st.nonpm&&d.pm==='1')||(st.ngo&&d.mdm==='school')||(st.hl&&d.hl!=='1'));
    });
    document.querySelectorAll('#i-chart .section').forEach(function(s){
      s.classList.toggle('dim',!s.querySelector('.q:not(.na)'));
    });
  }
  f.querySelectorAll('.seg[data-f] button').forEach(function(b){b.addEventListener('click',function(){
    st.t=b.dataset.v; f.querySelectorAll('.seg[data-f] button').forEach(function(x){x.classList.toggle('on',x===b)}); apply();});});
  [['iNonPm','nonpm'],['iNgo','ngo'],['iHl','hl']].forEach(function(p){
    document.getElementById(p[0]).addEventListener('change',function(e){st[p[1]]=e.target.checked;apply();});});
})();
</script>
"""
