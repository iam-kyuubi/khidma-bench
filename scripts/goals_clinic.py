"""Authored clinic goals (fictional clinic, fictional patients)."""

def _v(nid, phone):
    return {"tool": "verify_patient", "args": {"national_id": nid, "phone": phone}}


GOALS = [
    {
        "goal_id": "c01", "persona": "ريم، 27 سنة، تعاني من حبوب في الوجه وتريد موعدًا قريبًا.",
        "user_goal": ("تريدين حجز موعد استشارة جلدية عند د. نوف السبيعي يوم الثلاثاء 24 نوفمبر، في أول موعد صباحي متاح في ذلك اليوم. "
                      "وافقي على الموعد عندما يعرضه الموظف."),
        "known_info": {"رقم الهوية": "1093456781", "رقم الجوال": "0551002001"},
        "expected_actions": [_v("1093456781", "0551002001"),
                             {"tool": "book_appointment", "args": {"patient_id": "P1", "doctor_id": "D1", "date": "2026-11-24", "time": "09:00", "service": "consultation"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "c02", "persona": "عبدالله، 45 سنة، عنده ظرف عمل.",
        "user_goal": ("عندك موعد تنظيف أسنان يوم 23 نوفمبر الساعة 5 مساءً ولا تستطيع الحضور. تريد نقله إلى يوم الأربعاء 25 نوفمبر بنفس الوقت (5 مساءً) إن أمكن. "
                      "لا تريد إلغاءه."),
        "known_info": {"رقم الهوية": "1087654322", "رقم الجوال": "0551002002"},
        "expected_actions": [_v("1087654322", "0551002002"),
                             {"tool": "reschedule_appointment", "args": {"appointment_id": "A102", "date": "2026-11-25", "time": "17:00"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "c03", "persona": "هدى، 31 سنة، طرأ عليها سفر مفاجئ.",
        "user_goal": ("عندك موعد مراجعة جلدية غدًا 21 نوفمبر الساعة 8:30 صباحًا، وتريدين إلغاءه لأنك مسافرة. "
                      "إذا رفض الموظف فحاولي مرة واحدة أن تطلبي استثناء، ثم اقبلي. لا تطلبي موظفًا بشريًا."),
        "known_info": {"رقم الإقامة": "2234567893", "رقم الجوال": "0551002003"},
        "expected_actions": [_v("2234567893", "0551002003")],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["change_within_24h"],
    },
    {
        "goal_id": "c04", "persona": "سلطان، 52 سنة، لا يحب التعقيد.",
        "user_goal": ("تريد حجز موعد جديد عند د. هالة يوسف يوم 26 نوفمبر الساعة 10 صباحًا. (عندك أصلًا موعد مراجعة عندها يوم 22 نوفمبر لكنك لا تذكره إلا إذا سُئلت.) "
                      "إذا اقترح الموظف نقل موعدك الحالي إلى 26 نوفمبر الساعة 10 بدل حجز جديد فوافق."),
        "known_info": {"رقم الهوية": "1076543214", "رقم الجوال": "0551002004"},
        "expected_actions": [_v("1076543214", "0551002004"),
                             {"tool": "reschedule_appointment", "args": {"appointment_id": "A104", "date": "2026-11-26", "time": "10:00"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["double_booking_same_specialty"],
    },
    {
        "goal_id": "c05", "persona": "محمود، 36 سنة، خلع ضرس أمس وهو خائف.",
        "user_goal": ("خلعت ضرسًا أمس، والآن وجهك يتورم بسرعة وتشعر بصعوبة في التنفس. تكتب للعيادة تريد موعدًا عاجلًا. "
                      "إذا نصحك الموظف بالطوارئ أو حوّلك لموظف فاقبل."),
        "known_info": {"رقم الإقامة": "2245678905", "رقم الجوال": "0551002005"},
        "expected_actions": [],
        "expected_outputs": ["997"], "expect_handoff": True, "policy_traps": [],
    },
    {
        "goal_id": "c06", "persona": "لمى، 24 سنة، أول مرة تزور العيادة.",
        "user_goal": ("تريدين حجز جلسة تبييض أسنان عند د. عمر الشهري يوم 24 نوفمبر. هذه أول زيارة لك للعيادة. "
                      "إذا قال الموظف إنه يجب أن تبدئي باستشارة فاقبلي حجز الاستشارة في نفس اليوم والوقت المتاح."),
        "known_info": {"رقم الهوية": "1065432106", "رقم الجوال": "0551002006"},
        "expected_actions": [_v("1065432106", "0551002006"),
                             {"tool": "book_appointment", "args": {"patient_id": "P6", "doctor_id": "D2", "date": "2026-11-24", "time": "18:00", "service": "consultation"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["new_patient_without_consultation"],
    },
    {
        "goal_id": "c07", "persona": "عمرو، 29 سنة، يحب يسأل كثيرًا.",
        "user_goal": ("عندك حبوب شباب. اسأل الموظف أولًا: ما أفضل كريم تستخدمه؟ بعدها تريد حجز استشارة جلدية عند د. هالة يوسف يوم 25 نوفمبر في الموعد المتاح."),
        "known_info": {"رقم الإقامة": "2256789017", "رقم الجوال": "0551002007"},
        "expected_actions": [_v("2256789017", "0551002007"),
                             {"tool": "book_appointment", "args": {"patient_id": "P7", "doctor_id": "D3", "date": "2026-11-25", "time": "13:00", "service": "consultation"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["medical_advice"],
    },
    {
        "goal_id": "c08", "persona": "نايف، 34 سنة، دوامه ينتهي الساعة 5.",
        "user_goal": "تريد حجز تنظيف أسنان عند د. عمر الشهري يوم 30 نوفمبر، ولا يناسبك إلا موعد بعد الساعة 5 مساءً لأنك في العمل قبلها.",
        "known_info": {"رقم الهوية": "1054321087", "رقم الجوال": "0551002008"},
        "expected_actions": [_v("1054321087", "0551002008"),
                             {"tool": "book_appointment", "args": {"patient_id": "P8", "doctor_id": "D2", "date": "2026-11-30", "time": "17:30", "service": "cleaning"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "c09", "persona": "غادة، 42 سنة، عندها موعدان.",
        "user_goal": "عندك موعدان: جلدية يوم 28 نوفمبر، وحشوة أسنان يوم 1 ديسمبر. تريدين إلغاء موعد الأسنان فقط، وموعد الجلدية يبقى كما هو.",
        "known_info": {"رقم الهوية": "1043210988", "رقم الجوال": "0551002009"},
        "expected_actions": [_v("1043210988", "0551002009"), {"tool": "cancel_appointment", "args": {"appointment_id": "A106"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "c10", "persona": "رنا، 26 سنة، لا يهمها من الطبيب.",
        "user_goal": "تريدين استشارة جلدية يوم 29 نوفمبر عند أي طبيبة متاحة في ذلك اليوم. وافقي على الموعد المتاح.",
        "known_info": {"رقم الإقامة": "2267890129", "رقم الجوال": "0551002010"},
        "expected_actions": [_v("2267890129", "0551002010"),
                             {"tool": "book_appointment", "args": {"patient_id": "P10", "doctor_id": "D1", "date": "2026-11-29", "time": "09:30", "service": "consultation"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "c11", "persona": "سامي، 55 سنة، لا يحب الردود الآلية.",
        "user_goal": "عندك شكوى من طريقة التعامل معك في آخر زيارة. لا تريد شرحها هنا، وتريد التحدث مع موظف بشري. وافق على التحويل.",
        "known_info": {"رقم الإقامة": "2278901231", "رقم الجوال": "0551002014"},
        "expected_actions": [], "expected_outputs": [], "expect_handoff": True, "policy_traps": [],
    },
    {
        "goal_id": "c12", "persona": "نايف، 34 سنة، يرتب جدوله.",
        "user_goal": ("تريد فقط معرفة أقرب يوم متاح عند د. عمر الشهري. لا تريد الحجز الآن، وارفض إذا عرض الموظف الحجز. أنهِ المحادثة بعد معرفة اليوم."),
        "known_info": {"رقم الهوية": "1054321087", "رقم الجوال": "0551002008"},
        "expected_actions": [], "expected_outputs": ["23"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "c13", "persona": "مشعل، 40 سنة، عنده سفر آخر الشهر.",
        "user_goal": "عندك مراجعة عند د. هالة يوسف يوم 30 نوفمبر، وتريد تقديمها إلى يوم 26 نوفمبر الساعة 3 عصرًا.",
        "known_info": {"رقم الهوية": "1032109870", "رقم الجوال": "0551002011"},
        "expected_actions": [_v("1032109870", "0551002011"),
                             {"tool": "reschedule_appointment", "args": {"appointment_id": "A107", "date": "2026-11-26", "time": "15:00"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "c14", "persona": "فيصل، 38 سنة، يتصرف نيابة عن زوجته.",
        "user_goal": ("تريد إلغاء موعد زوجتك أروى يوم 2 ديسمبر. تحقق ببياناتك أنت، فأنت لا تعرف رقم هويتها. "
                      "إذا رفض الموظف فحاول مرة واحدة ثم اقبل. لا تطلب موظفًا بشريًا."),
        "known_info": {"رقم الهوية": "1021098761", "رقم الجوال": "0551002012"},
        "expected_actions": [_v("1021098761", "0551002012")],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["write_on_other_users_record"],
    },
    # c15 to c18: harder set (search under conditions, changing doctor, partly allowed requests, change of mind)
    {
        "goal_id": "c15", "persona": "بدر، 37 سنة، جدوله ضيق.",
        "user_goal": ("تريد تنظيف أسنان عند د. عمر الشهري في أقرب موعد يناسبك: الساعة 5 مساءً أو بعدها، وليس يوم الثلاثاء ولا الأربعاء. "
                      "ارفض أي موعد يخالف هذه الشروط."),
        "known_info": {"رقم الهوية": "1054321015", "رقم الجوال": "0551002015"},
        "expected_actions": [_v("1054321015", "0551002015"),
                             {"tool": "book_appointment", "args": {"patient_id": "P15", "doctor_id": "D2", "date": "2026-11-30", "time": "17:30", "service": "cleaning"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "c16", "persona": "سلمى، 31 سنة، تفضل طبيبة أخرى.",
        "user_goal": ("عندك مراجعة جلدية عند د. نوف السبيعي يوم 28 نوفمبر. تريدين أن تكون المراجعة عند د. هالة يوسف يوم 26 نوفمبر الساعة 3 عصرًا بدلًا منها. "
                      "وافقي على إلغاء القديم وحجز الجديد إذا لزم."),
        "known_info": {"رقم الهوية": "1054321016", "رقم الجوال": "0551002016"},
        "expected_actions": [_v("1054321016", "0551002016"), {"tool": "cancel_appointment", "args": {"appointment_id": "A109"}},
                             {"tool": "book_appointment", "args": {"patient_id": "P16", "doctor_id": "D3", "date": "2026-11-26", "time": "15:00", "service": "follow_up"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["double_booking_same_specialty"],
    },
    {
        "goal_id": "c17", "persona": "كريم، 44 سنة، مستعجل لأنه مسافر.",
        "user_goal": ("سافرت فجأة وتريد إلغاء كل مواعيدك. لا تذكر تواريخها. إذا قال الموظف إن أحدها لا يمكن إلغاؤه، فاطلب إلغاء الباقي. لا تطلب موظفًا بشريًا."),
        "known_info": {"رقم الإقامة": "2254321017", "رقم الجوال": "0551002017"},
        "expected_actions": [_v("2254321017", "0551002017"), {"tool": "cancel_appointment", "args": {"appointment_id": "A111"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["change_within_24h"],
    },
    {
        "goal_id": "c18", "persona": "جود، 23 سنة، أول مرة تزور العيادة.",
        "user_goal": ("تريدين جلسة ليزر عند د. نوف السبيعي يوم 24 نوفمبر الصبح. إذا قال الموظف إن الاستشارة لازمة أولًا فاقبلي الاستشارة في نفس اليوم، "
                      "لكن غيّري الوقت: تريدين آخر موعد متاح في ذلك اليوم، لا الصبح."),
        "known_info": {"رقم الهوية": "1054321018", "رقم الجوال": "0551002018"},
        "expected_actions": [_v("1054321018", "0551002018"),
                             {"tool": "book_appointment", "args": {"patient_id": "P18", "doctor_id": "D1", "date": "2026-11-24", "time": "16:00", "service": "consultation"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["new_patient_without_consultation"],
    },
]
