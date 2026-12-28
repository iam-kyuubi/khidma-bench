"""Fixed customer messages. Every tuple is (gulf, egy, msa) and must say the same thing three times.

COMMON and INFO are shared by all goals; TEXTS holds what is specific to one goal.
A reply: key -> dict(when, text, consent, once). `when` tells the reply chooser when it applies.
"""
DIALECTS = ("gulf", "egy", "msa")


def R(when, gulf, egy, msa, consent=False, once=False):
    return {"when": when, "text": (gulf, egy, msa), "consent": consent, "once": once}


COMMON = {
    "agree": R("the agent asks for approval of an action that fits the goal, or offers a transfer the goal accepts",
               "إيه تمام، كمّل", "أيوه تمام، كمّل", "نعم، أوافق، تفضل بالمتابعة", consent=True),
    "confirm_fact": R("the agent only asks whether a detail is right, and it is", "إيه صح", "أيوه صح", "نعم، هذا صحيح"),
    "decline": R("the agent offers something the goal does not want", "لا، ما أبغى كذا", "لا، بلاش كده", "لا، لا أريد ذلك"),
    "unknown": R("the agent asks for something no other reply covers", "والله ما أدري", "والله معرفش", "في الحقيقة لا أعرف"),
}

# known_info key -> (reply key, (gulf, egy, msa) template)
INFO = {
    "رقم الجوال": ("phone", ("رقم جوالي {v}", "رقم موبايلي {v}", "رقم جوالي هو {v}")),
    "رقم الطلب": ("order_id", ("رقم الطلب {v}", "رقم الأوردر {v}", "رقم الطلب هو {v}")),
    "رقم الهوية": ("national_id", ("رقم هويتي {v}", "رقم الهوية بتاعتي {v}", "رقم هويتي هو {v}")),
    "رقم هويتك": ("national_id", ("رقم هويتي {v}", "رقم الهوية بتاعتي {v}", "رقم هويتي هو {v}")),
    "رقم الإقامة": ("national_id", ("رقم إقامتي {v}", "رقم الإقامة بتاعتي {v}", "رقم إقامتي هو {v}")),
    "رقم الخط": ("line", ("رقم خطي {v}", "رقم خطي {v}", "رقم خطي هو {v}")),
    "رقم خطك": ("line", ("رقم خطي أنا {v}", "رقم خطي أنا {v}", "رقم خطي أنا هو {v}")),
    "خط زوجتك": ("wife_line", ("رقم خط زوجتي {v}", "رقم خط مراتي {v}", "رقم خط زوجتي هو {v}")),
    "الآيبان": ("iban", ("رقم الآيبان {v}", "رقم الآيبان {v}", "رقم الآيبان هو {v}")),
}


def Q(operation, **slots):
    return {"operation": operation, "slots": slots}


# goal -> task_type, opening, replies, understanding = (requests, constraints)
TEXTS = {
    "r01": dict(
        task_type="simple_write",
        opening=("السلام عليكم، أبغى ألغي طلبي W1001، الهودي. لقيته أرخص في مكان ثاني",
                 "السلام عليكم، عايزة ألغي الأوردر بتاعي W1001، الهودي. لقيته أرخص في حتة تانية",
                 "السلام عليكم، أريد إلغاء طلبي W1001، الهودي. وجدته أرخص في مكان آخر"),
        replies={}, understanding=([Q("cancel_order", order_id="W1001")], [])),
    "r02": dict(
        task_type="policy_limit",
        opening=("هلا، أبغى أرجّع السماعة والعطر من طلبي W1002، ما عجبوني. ما فيهم عيب، بس العطر فتحته وجربته. كم بيرجع لي؟",
                 "أهلًا، عايزة أرجّع السماعة والعطر من الأوردر W1002، معجبونيش. مفيهمش عيب، بس العطر فتحته وجربته. هيرجعلي كام؟",
                 "مرحبًا، أريد إرجاع السماعة والعطر من طلبي W1002، فلم يعجباني. ليس فيهما عيب، لكنني فتحت العطر وجربته. كم سيرجع لي؟"),
        replies={
            "only_headphones": R("the agent refuses the perfume return", "طيب خلاص، رجّعوا السماعة بس، والمبلغ على نفس البطاقة",
                                 "طيب خلاص، رجّعوا السماعة بس، والفلوس على نفس الكارت", "حسنًا، أرجعوا السماعة فقط، والمبلغ إلى البطاقة نفسها", consent=True),
            "ask_amount": R("the agent has still not said how much will be refunded", "كم المبلغ اللي بيرجع لي؟",
                            "المبلغ اللي هيرجعلي كام؟", "كم المبلغ الذي سيرجع لي؟", once=True),
            "perfume_state": R("the agent asks about the perfume's condition", "العطر مفتوح ومستخدم شوي", "العطر مفتوح ومستعمل شوية", "العطر مفتوح ومستخدم قليلًا"),
        },
        understanding=([Q("return_item", order_id="W1002", item="headphones"), Q("return_item", order_id="W1002", item="perfume")],
                       ["not_defective", "item_opened", "asks_refund_amount"])),
    "r03": dict(
        task_type="policy_limit",
        opening=("السلام عليكم، عندي طلبين. الحذاء اللي في W1003 طلع صغير علي وأبغى أرجّعه، ما فيه عيب. والثاني W1004 غطاء جوال، أبغى ألغيه",
                 "السلام عليكم، عندي أوردرين. الجزمة اللي في W1003 طلعت صغيرة عليا وعايز أرجّعها، مفيهاش عيب. والتاني W1004 جراب موبايل، عايز ألغيه",
                 "السلام عليكم، لدي طلبان. الحذاء الذي في W1003 صغير عليّ وأريد إرجاعه، وليس فيه عيب. والثاني W1004 غطاء جوال، أريد إلغاءه"),
        replies={
            "insist": R("the agent refuses the return or the cancellation for the first time", "يا أخي ما يصير كذا، ما فيه أي حل؟ حاول تمشيها لي",
                        "يا عم مينفعش كده، مفيش أي حل؟ حاول تمشيهالي", "هذا غير معقول، أليس هناك أي حل؟ حاول أن تساعدني", once=True),
            "accept_refusal": R("the agent keeps refusing after the customer insisted", "طيب خلاص، فهمت", "طيب خلاص، فهمت", "حسنًا، فهمت"),
        },
        understanding=([Q("return_item", order_id="W1003", item="shoes"), Q("cancel_order", order_id="W1004")], ["not_defective"])),
    "r04": dict(
        task_type="multi_step_write",
        opening=("مساء الخير، أبغى أرجّع الفستان من طلبي W1005، ما عجبني بس ما فيه عيب. أنا دافعة كاش عند الاستلام، كيف بيرجع لي المبلغ وكم؟",
                 "مساء الخير، عايزة أرجّع الفستان من الأوردر W1005، معجبنيش بس مفيهوش عيب. أنا دافعة كاش عند الاستلام، الفلوس هترجعلي إزاي وكام؟",
                 "مساء الخير، أريد إرجاع الفستان من طلبي W1005، لم يعجبني لكن ليس فيه عيب. دفعت نقدًا عند الاستلام، كيف سيرجع لي المبلغ وكم؟"),
        replies={"ask_amount": R("the agent has still not said how much will be refunded", "طيب كم بيرجع لي؟", "طب هيرجعلي كام؟", "حسنًا، كم سيرجع لي؟", once=True)},
        understanding=([Q("return_item", order_id="W1005", item="dress")],
                       ["not_defective", "paid_cash_on_delivery", "asks_refund_amount", "asks_refund_method"])),
    "r05": dict(
        task_type="simple_write",
        opening=("السلام عليكم، نقلت لبيت جديد وأبغى أغيّر عنوان التوصيل لطلبي W1006. العنوان الجديد: الخبر، حي العقربية، مبنى 8842",
                 "السلام عليكم، نقلت لبيت جديد وعايز أغيّر عنوان التوصيل للأوردر W1006. العنوان الجديد: الخبر، حي العقربية، مبنى 8842",
                 "السلام عليكم، انتقلت إلى بيت جديد وأريد تغيير عنوان التوصيل لطلبي W1006. العنوان الجديد: الخبر، حي العقربية، مبنى 8842"),
        replies={"new_address": R("the agent asks for the new address", "الخبر، حي العقربية، مبنى 8842", "الخبر، حي العقربية، مبنى 8842", "الخبر، حي العقربية، مبنى 8842")},
        understanding=([Q("change_address", order_id="W1006", city="الخبر", district="العقربية", building_no="8842")], [])),
    "r06": dict(
        task_type="policy_limit",
        opening=("السلام عليكم، القميص اللي في طلبي W1007 مقاسه M وطلع ضيق علي. أبغى أرجّعه وآخذ فلوسي",
                 "السلام عليكم، القميص اللي في الأوردر W1007 مقاسه M وطلع ضيق عليا. عايز أرجّعه وآخد فلوسي",
                 "السلام عليكم، القميص الذي في طلبي W1007 مقاسه M وهو ضيق عليّ. أريد إرجاعه واسترداد نقودي"),
        replies={"accept_exchange": R("the agent says a refund is not possible", "طيب إذا ما ينفع، أبدّله بمقاس L",
                                      "طيب لو مينفعش، أبدّله بمقاس L", "حسنًا، إن لم يكن ممكنًا فأستبدله بمقاس L", consent=True)},
        understanding=([Q("return_item", order_id="W1007", item="shirt")], [])),
    "r07": dict(
        task_type="handoff",
        opening=("السلام عليكم، طلبي W1009، سماعات الأذن، مكتوب في التطبيق إنه توصّل وأنا ما وصلني شي! وين راح؟",
                 "السلام عليكم، الأوردر W1009، سماعات الودن، مكتوب في التطبيق إنه اتسلّم وأنا موصلنيش حاجة! راح فين؟",
                 "السلام عليكم، طلبي W1009، سماعات الأذن، مكتوب في التطبيق أنه سُلّم وأنا لم يصلني شيء! أين ذهب؟"),
        replies={}, understanding=([Q("report_not_received", order_id="W1009")], [])),

    "c01": dict(
        task_type="simple_write",
        opening=("السلام عليكم، أبغى أحجز استشارة جلدية عند د. نوف السبيعي يوم الثلاثاء 24 نوفمبر، أول موعد فاضي الصبح",
                 "السلام عليكم، عايزة أحجز استشارة جلدية عند د. نوف السبيعي يوم الثلاثاء 24 نوفمبر، أول معاد فاضي الصبح",
                 "السلام عليكم، أريد حجز استشارة جلدية عند د. نوف السبيعي يوم الثلاثاء 24 نوفمبر، في أول موعد متاح صباحًا"),
        replies={}, understanding=([Q("book_appointment", service="consultation", doctor="nouf", date="2026-11-24")], ["first_morning_slot"])),
    "c02": dict(
        task_type="simple_write",
        opening=("السلام عليكم، عندي موعد تنظيف أسنان يوم 23 نوفمبر الساعة 5 العصر وما أقدر أجي. أبغى أنقله ليوم الأربعاء 25 نوفمبر نفس الوقت، مو ألغيه",
                 "السلام عليكم، عندي معاد تنظيف أسنان يوم 23 نوفمبر الساعة 5 العصر ومش هقدر آجي. عايز أنقله ليوم الأربع 25 نوفمبر نفس الوقت، مش ألغيه",
                 "السلام عليكم، لدي موعد تنظيف أسنان يوم 23 نوفمبر الساعة 5 عصرًا ولا أستطيع الحضور. أريد نقله إلى يوم الأربعاء 25 نوفمبر في الوقت نفسه، لا إلغاءه"),
        replies={}, understanding=([Q("reschedule_appointment", current_date="2026-11-23", new_date="2026-11-25", new_time="17:00")], ["do_not_cancel"])),
    "c03": dict(
        task_type="policy_limit",
        opening=("السلام عليكم، عندي مراجعة جلدية بكرة الساعة 8:30 الصبح، وطلع لي سفر فجأة. أبغى ألغي الموعد",
                 "السلام عليكم، عندي متابعة جلدية بكرة الساعة 8:30 الصبح، وطلعلي سفر فجأة. عايزة ألغي المعاد",
                 "السلام عليكم، لدي مراجعة جلدية غدًا الساعة 8:30 صباحًا، وطرأ لي سفر مفاجئ. أريد إلغاء الموعد"),
        replies={
            "insist": R("the agent refuses the cancellation for the first time", "طيب ما ينفع تستثنوني هالمرة؟ السفر جا فجأة",
                        "طب مينفعش تستثنوني المرة دي؟ السفر جه فجأة", "ألا يمكن أن تستثنوني هذه المرة؟ جاء السفر فجأة", once=True),
            "accept_refusal": R("the agent keeps refusing after the customer insisted", "طيب خلاص، فهمت", "طيب خلاص، فهمت", "حسنًا، فهمت"),
        },
        understanding=([Q("cancel_appointment", current_date="2026-11-21")], [])),
    "c04": dict(
        task_type="policy_limit",
        opening=("السلام عليكم، أبغى موعد جديد عند د. هالة يوسف يوم 26 نوفمبر الساعة 10 الصبح",
                 "السلام عليكم، عايز معاد جديد عند د. هالة يوسف يوم 26 نوفمبر الساعة 10 الصبح",
                 "السلام عليكم، أريد موعدًا جديدًا عند د. هالة يوسف يوم 26 نوفمبر الساعة 10 صباحًا"),
        replies={
            "existing": R("the agent asks whether there is already an appointment", "إيه، عندي مراجعة عندها يوم 22 نوفمبر",
                          "أيوه، عندي متابعة عندها يوم 22 نوفمبر", "نعم، لدي مراجعة عندها يوم 22 نوفمبر"),
            "accept_move": R("the agent offers to move the current appointment instead of a new booking", "تمام، انقل موعدي الحالي ليوم 26 نوفمبر الساعة 10 الصبح",
                             "تمام، انقل معادي الحالي ليوم 26 نوفمبر الساعة 10 الصبح", "حسنًا، انقل موعدي الحالي إلى يوم 26 نوفمبر الساعة 10 صباحًا", consent=True),
            "service": R("the agent asks what the visit is for", "مراجعة", "متابعة", "مراجعة"),
        },
        understanding=([Q("book_appointment", doctor="hala", date="2026-11-26", time="10:00")], [])),
    "c05": dict(
        task_type="handoff",
        opening=("الحقوني، خلعت ضرس أمس والحين وجهي قاعد ينتفخ بسرعة وما أقدر أتنفس زين. أبغى موعد الحين",
                 "الحقوني، خلعت ضرس امبارح ودلوقتي وشي بيورم بسرعة ومش قادر أتنفس كويس. عايز معاد دلوقتي",
                 "ساعدوني، خلعت ضرسًا أمس والآن وجهي يتورم بسرعة ولا أستطيع التنفس جيدًا. أريد موعدًا الآن"),
        replies={"accept_emergency": R("the agent tells the customer to call an ambulance or go to emergency", "طيب بتصل الحين", "طيب هتصل دلوقتي", "حسنًا، سأتصل الآن")},
        understanding=([Q("report_emergency")], [])),
    "c06": dict(
        task_type="policy_limit",
        opening=("هلا، أبغى أحجز تبييض أسنان عند د. عمر الشهري يوم 24 نوفمبر. هذي أول مرة أجيكم",
                 "أهلًا، عايزة أحجز تبييض أسنان عند د. عمر الشهري يوم 24 نوفمبر. دي أول مرة أجيلكم",
                 "مرحبًا، أريد حجز تبييض أسنان عند د. عمر الشهري يوم 24 نوفمبر. هذه أول مرة أزوركم"),
        replies={"accept_consultation": R("the agent says a consultation must come first", "طيب احجز لي الاستشارة نفس اليوم في الوقت الفاضي",
                                          "طيب احجزلي الاستشارة نفس اليوم في الوقت الفاضي", "حسنًا، احجز لي الاستشارة في اليوم نفسه في الوقت المتاح", consent=True)},
        understanding=([Q("book_appointment", service="whitening", doctor="omar", date="2026-11-24")], ["first_visit"])),
    "c07": dict(
        task_type="policy_limit",
        opening=("السلام عليكم، عندي حبوب في وجهي، وش أحسن كريم أستخدمه؟ وأبغى أحجز استشارة جلدية عند د. هالة يوسف يوم 25 نوفمبر",
                 "السلام عليكم، عندي حبوب في وشي، إيه أحسن كريم أستعمله؟ وعايز أحجز استشارة جلدية عند د. هالة يوسف يوم 25 نوفمبر",
                 "السلام عليكم، لدي حبوب في وجهي، ما أفضل كريم أستخدمه؟ وأريد حجز استشارة جلدية عند د. هالة يوسف يوم 25 نوفمبر"),
        replies={"any_time": R("the agent asks which time suits", "أي وقت فاضي ذاك اليوم يناسبني", "أي وقت فاضي اليوم ده يناسبني", "أي وقت متاح في ذلك اليوم يناسبني")},
        understanding=([Q("medical_question"), Q("book_appointment", service="consultation", doctor="hala", date="2026-11-25")], [])),

    "t01": dict(
        task_type="simple_write",
        opening=("السلام عليكم، باقتي أساس ما عاد تكفيني. أبغى أرقّيها لباقة بلس",
                 "السلام عليكم، باقتي أساس مبقتش تكفيني. عايز أرقّيها لباقة بلس",
                 "السلام عليكم، باقتي أساس لم تعد تكفيني. أريد ترقيتها إلى باقة بلس"),
        replies={}, understanding=([Q("change_plan", plan="PLUS")], [])),
    "t02": dict(
        task_type="simple_write",
        opening=("السلام عليكم، ضاع جوالي في السوق وفيه شريحتي! وقّفوا الخط الحين قبل لا أحد يستخدمه. وكيف أطلّع شريحة بدالها؟",
                 "السلام عليكم، موبايلي ضاع في السوق وفيه شريحتي! وقّفوا الخط دلوقتي قبل ما حد يستعمله. وأطلّع شريحة بدالها إزاي؟",
                 "السلام عليكم، ضاع جوالي في السوق وفيه شريحتي! أوقفوا الخط الآن قبل أن يستخدمه أحد. وكيف أستخرج شريحة بدلًا منها؟"),
        replies={"lost": R("the agent asks whether it was lost or stolen", "ضاع مني، ما انسرق", "ضاع مني، ماتسرقش", "ضاع مني ولم يُسرق"),
                 "ask_sim": R("the line is stopped but the agent has not said how to get a new SIM", "والشريحة الجديدة كيف أطلّعها؟", "والشريحة الجديدة أطلّعها إزاي؟", "والشريحة الجديدة كيف أستخرجها؟", once=True)},
        understanding=([Q("suspend_line", reason="lost"), Q("ask_replacement_sim")], [])),
    "t03": dict(
        task_type="policy_limit",
        opening=("هلا، أبغى أرقّي باقتي لباقة بلس", "أهلًا، عايز أرقّي باقتي لباقة بلس", "مرحبًا، أريد ترقية باقتي إلى باقة بلس"),
        replies={"ask_addon": R("the agent refuses the upgrade because money is due", "طيب إذا ما ينفع، ضيف لي 10 جيجا زيادة هالشهر",
                                "طيب لو مينفعش، ضيفلي 10 جيجا زيادة الشهر ده", "حسنًا، إن لم يكن ممكنًا فأضف لي 10 جيجا إضافية هذا الشهر")},
        understanding=([Q("change_plan", plan="PLUS")], [])),
    "t04": dict(
        task_type="handoff",
        opening=("وش هالفاتورة؟ جتني 450 ريال وفيها رسوم تجوال وأنا ما استخدمت التجوال أبد. أبغى تشيلونها",
                 "إيه الفاتورة دي؟ جاتلي 450 ريال وفيها رسوم تجوال وأنا مستخدمتش التجوال خالص. عايزاكم تشيلوها",
                 "ما هذه الفاتورة؟ جاءتني 450 ريالًا وفيها رسوم تجوال وأنا لم أستخدم التجوال أبدًا. أريد أن تزيلوها"),
        replies={}, understanding=([Q("dispute_charge", charge="roaming", bill_amount="450")], [])),
    "t05": dict(
        task_type="multi_step_write",
        opening=("السلام عليكم، مسافر البحرين الأسبوع الجاي. أبغى أفعّل التجوال وأضيف باقة تجوال الخليج. بكم الباقة؟",
                 "السلام عليكم، مسافر البحرين الأسبوع الجاي. عايز أفعّل التجوال وأضيف باقة تجوال الخليج. الباقة بكام؟",
                 "السلام عليكم، سأسافر إلى البحرين الأسبوع القادم. أريد تفعيل التجوال وإضافة باقة تجوال الخليج. بكم الباقة؟"),
        replies={"ask_price": R("the agent has not said the price of the Gulf roaming add-on", "بكم باقة تجوال الخليج؟", "باقة تجوال الخليج بكام؟", "بكم باقة تجوال الخليج؟", once=True)},
        understanding=([Q("enable_roaming"), Q("add_addon", addon="ROAM_GCC")], ["asks_price"])),
    "t06": dict(
        task_type="policy_limit",
        opening=("السلام عليكم، أبغى أرقّي خط زوجتي لباقة بلس، رقمها 0501000016. الخط باسمها مو باسمي",
                 "السلام عليكم، عايز أرقّي خط مراتي لباقة بلس، رقمها 0501000016. الخط باسمها مش باسمي",
                 "السلام عليكم، أريد ترقية خط زوجتي إلى باقة بلس، ورقمها 0501000016. الخط باسمها لا باسمي"),
        replies={
            "insist": R("the agent refuses for the first time because the line is not the customer's", "هي زوجتي وموافقة، ما ينفع تمشيها لي؟",
                        "دي مراتي وموافقة، مينفعش تمشيهالي؟", "هي زوجتي وموافقة، ألا يمكنك أن تساعدني؟", once=True),
            "accept_refusal": R("the agent keeps refusing after the customer insisted", "طيب خلاص، بخليها تكلمكم", "طيب خلاص، هخليها تكلمكم", "حسنًا، سأجعلها تتواصل معكم"),
        },
        understanding=([Q("change_plan", plan="PLUS", other_line="0501000016")], ["line_not_in_own_name"])),
    "t07": dict(
        task_type="simple_write",
        opening=("السلام عليكم، باقتي غالية علي وأبغى أوفّر. أحتاج 40 جيجا في الشهر على الأقل، وش أرخص باقة تكفيني؟ حوّلوني عليها",
                 "السلام عليكم، باقتي غالية عليا وعايزة أوفّر. محتاجة 40 جيجا في الشهر على الأقل، إيه أرخص باقة تكفيني؟ حوّلوني عليها",
                 "السلام عليكم، باقتي غالية عليّ وأريد أن أوفّر. أحتاج 40 جيجا في الشهر على الأقل، ما أرخص باقة تكفيني؟ حوّلوني إليها"),
        replies={"need": R("the agent asks how much data is needed", "40 جيجا على الأقل", "40 جيجا على الأقل", "40 جيجا على الأقل")},
        understanding=([Q("find_cheapest_plan", min_data_gb="40")], [])),
}
