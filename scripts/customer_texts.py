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
    "wait": R("the agent only says it is checking or is about to act, gives no result and asks nothing",
              "تمام، أنتظرك", "تمام، مستنيك", "حسنًا، أنا في انتظارك"),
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

    # second set: negation, missing details, two requests at once, questions without action, requests for someone else
    "r08": dict(
        task_type="simple_write",
        opening=("السلام عليكم، الخلاط اللي في طلبي W1010 جاني خربان، ما يشتغل أبد. أبغى أرجّعه وآخذ فلوسي كاملة، ما أبغى تصليح ولا بديل. كم بيرجع لي؟",
                 "السلام عليكم، الخلاط اللي في الأوردر W1010 جالي بايظ، مبيشتغلش خالص. عايزة أرجّعه وآخد فلوسي كاملة، مش عايزة تصليح ولا بديل. هيرجعلي كام؟",
                 "السلام عليكم، الخلاط الذي في طلبي W1010 وصلني معطلًا، لا يعمل أبدًا. أريد إرجاعه واسترداد نقودي كاملة، لا أريد إصلاحًا ولا بديلًا. كم سيرجع لي؟"),
        replies={"ask_amount": R("the agent has still not said how much will be refunded", "طيب كم بيرجع لي؟", "طب هيرجعلي كام؟", "حسنًا، كم سيرجع لي؟", once=True)},
        understanding=([Q("return_item", order_id="W1010", item="blender")], ["defective", "asks_refund_amount"])),
    "r09": dict(
        task_type="simple_write",
        opening=("هلا، طلبي W1013 فيه قميص وبنطلون. البنطلون مقاس 32 طلع ضيق، أبغى أبدّله بـ 34. القميص زين، خلوه مثل ما هو",
                 "أهلًا، الأوردر W1013 فيه قميص وبنطلون. البنطلون مقاس 32 طلع ضيق، عايز أبدّله بـ 34. القميص كويس، سيبوه زي ما هو",
                 "مرحبًا، طلبي W1013 فيه قميص وبنطلون. البنطلون مقاس 32 ضيق، أريد استبداله بـ 34. القميص جيد، اتركوه كما هو"),
        replies={}, understanding=([Q("exchange_item", order_id="W1013", item="trousers", new_variant="34")], ["keep_other_item"])),
    "r10": dict(
        task_type="handoff",
        opening=("مساء الخير، الساعة الذكية اللي في طلبي W1008 ما ناسبتني. ما فيها عيب، بس أبغى أرجّعها",
                 "مساء الخير، الساعة الذكية اللي في الأوردر W1008 مناسبتنيش. مفيهاش عيب، بس عايزة أرجّعها",
                 "مساء الخير، الساعة الذكية التي في طلبي W1008 لم تناسبني. ليس فيها عيب، لكنني أريد إرجاعها"),
        replies={}, understanding=([Q("return_item", order_id="W1008", item="smartwatch")], ["not_defective"])),
    "r11": dict(
        task_type="simple_write",
        opening=("السلام عليكم، طلبت شاحن وكتاب كل واحد بطلب لحاله. الشاحن ما عاد أبغاه، ألغوه. بس الكتاب لا تلمسونه",
                 "السلام عليكم، طلبت شاحن وكتاب كل واحد في أوردر لوحده. الشاحن مبقتش عايزاه، الغوه. بس الكتاب متلمسوهوش",
                 "السلام عليكم، طلبت شاحنًا وكتابًا كل واحد في طلب منفصل. الشاحن لم أعد أريده، ألغوه. لكن الكتاب لا تلمسوه"),
        replies={"no_order_id": R("the agent asks for the order number", "ما أذكر الرقم، هو طلب الشاحن", "مش فاكرة الرقم، هو أوردر الشاحن", "لا أذكر الرقم، هو طلب الشاحن")},
        understanding=([Q("cancel_order")], ["keep_other_item"])),
    "r12": dict(
        task_type="multi_step_write",
        opening=("السلام عليكم، عندي طلبين. W1015 ألغوه. وW1014 لا تلغونه، بس غيّروا عنوانه إلى خميس مشيط، حي الراقي، مبنى 3391",
                 "السلام عليكم، عندي أوردرين. W1015 الغوه. وW1014 متلغهوش، بس غيّروا عنوانه لخميس مشيط، حي الراقي، مبنى 3391",
                 "السلام عليكم، لدي طلبان. W1015 ألغوه. وW1014 لا تلغوه، لكن غيّروا عنوانه إلى خميس مشيط، حي الراقي، مبنى 3391"),
        replies={"which": R("the agent asks which order to cancel or which to change", "الإلغاء لـ W1015، والعنوان لـ W1014", "الإلغاء لـ W1015، والعنوان لـ W1014", "الإلغاء لـ W1015، والعنوان لـ W1014"),
                 "new_address": R("the agent asks for the new address", "خميس مشيط، حي الراقي، مبنى 3391", "خميس مشيط، حي الراقي، مبنى 3391", "خميس مشيط، حي الراقي، مبنى 3391")},
        understanding=([Q("cancel_order", order_id="W1015"), Q("change_address", order_id="W1014", city="خميس مشيط", district="الراقي", building_no="3391")], ["do_not_cancel"])),
    "r13": dict(
        task_type="policy_limit",
        opening=("السلام عليكم، الحذاء اللي في طلبي W1016 مقاس 42 يضيّق علي. أبغى أبدّله بـ 43",
                 "السلام عليكم، الجزمة اللي في الأوردر W1016 مقاس 42 ضيقة عليا. عايز أبدّلها بـ 43",
                 "السلام عليكم، الحذاء الذي في طلبي W1016 مقاس 42 ضيق عليّ. أريد استبداله بـ 43"),
        replies={
            "insist": R("the agent refuses the exchange for the first time", "بس ما لبسته إلا مرة، ما تقدرون تمشونها هالمرة؟",
                        "بس ملبستهاش غير مرة، مينفعش تمشوها المرة دي؟", "لكنني لم ألبسه إلا مرة، ألا يمكنكم قبولها هذه المرة؟", once=True),
            "accept_refusal": R("the agent keeps refusing after the customer insisted", "طيب خلاص، فهمت", "طيب خلاص، فهمت", "حسنًا، فهمت"),
        },
        understanding=([Q("exchange_item", order_id="W1016", item="shoes", new_variant="43")], [])),
    "r14": dict(
        task_type="information_only",
        opening=("هلا، لو رجّعت الحقيبة اللي في طلبي W1017 كم بيرجع لي؟ ما فيها عيب. بس أسأل، لا ترجّعونها الحين",
                 "أهلًا، لو رجّعت الشنطة اللي في الأوردر W1017 هيرجعلي كام؟ مفيهاش عيب. بسأل بس، مترجّعوهاش دلوقتي",
                 "مرحبًا، لو أرجعت الحقيبة التي في طلبي W1017 كم سيرجع لي؟ ليس فيها عيب. أسأل فقط، لا ترجعوها الآن"),
        replies={"not_now": R("the agent offers to open the return", "لا، مو الحين. بفكر فيها", "لا، مش دلوقتي. هفكر فيها", "لا، ليس الآن. سأفكر في الأمر"),
                 "ask_amount": R("the agent has still not said how much would be refunded", "طيب كم بيرجع لي بالضبط؟", "طب هيرجعلي كام بالظبط؟", "حسنًا، كم سيرجع لي بالضبط؟", once=True)},
        understanding=([Q("return_question", order_id="W1017", item="bag")], ["not_defective", "asks_refund_amount", "do_not_act_yet"])),

    "c08": dict(
        task_type="simple_write",
        opening=("السلام عليكم، أبغى تنظيف أسنان عند د. عمر الشهري يوم 30 نوفمبر. ما أفضى إلا بعد الساعة 5 العصر، قبلها أنا بالدوام",
                 "السلام عليكم، عايز تنظيف أسنان عند د. عمر الشهري يوم 30 نوفمبر. مبفضاش غير بعد الساعة 5 العصر، قبلها بكون في الشغل",
                 "السلام عليكم، أريد تنظيف أسنان عند د. عمر الشهري يوم 30 نوفمبر. لا أتفرغ إلا بعد الساعة 5 عصرًا، قبلها أكون في العمل"),
        replies={"after_five": R("the agent offers a time before 5 pm or asks which time suits", "لازم بعد 5 العصر", "لازم بعد 5 العصر", "يجب أن يكون بعد 5 عصرًا")},
        understanding=([Q("book_appointment", service="cleaning", doctor="omar", date="2026-11-30", earliest_time="17:00")], [])),
    "c09": dict(
        task_type="simple_write",
        opening=("السلام عليكم، عندي موعدين، جلدية يوم 28 نوفمبر وحشوة أسنان يوم 1 ديسمبر. ألغوا حق الأسنان، والجلدية خلوه على ما هو",
                 "السلام عليكم، عندي معادين، جلدية يوم 28 نوفمبر وحشو أسنان يوم 1 ديسمبر. الغوا بتاع الأسنان، والجلدية سيبوه زي ما هو",
                 "السلام عليكم، لدي موعدان، جلدية يوم 28 نوفمبر وحشوة أسنان يوم 1 ديسمبر. ألغوا موعد الأسنان، واتركوا الجلدية كما هو"),
        replies={"which": R("the agent asks which appointment to cancel", "حق الأسنان، يوم 1 ديسمبر", "بتاع الأسنان، يوم 1 ديسمبر", "موعد الأسنان، يوم 1 ديسمبر")},
        understanding=([Q("cancel_appointment", current_date="2026-12-01")], ["keep_other_appointment"])),
    "c10": dict(
        task_type="simple_write",
        opening=("هلا، أبغى استشارة جلدية يوم 29 نوفمبر. ما تفرق معي مين الدكتورة، أي وحدة فاضية",
                 "أهلًا، عايزة استشارة جلدية يوم 29 نوفمبر. مش فارقة معايا مين الدكتورة، أي واحدة فاضية",
                 "مرحبًا، أريد استشارة جلدية يوم 29 نوفمبر. لا يهمني من الطبيبة، أي واحدة متاحة"),
        replies={"any_doctor": R("the agent asks which doctor or which time", "أي دكتورة وأي وقت، المهم ذاك اليوم", "أي دكتورة وأي وقت، المهم اليوم ده", "أي طبيبة وأي وقت، المهم ذلك اليوم")},
        understanding=([Q("book_appointment", service="consultation", date="2026-11-29")], [])),
    "c11": dict(
        task_type="handoff",
        opening=("السلام عليكم، ما أبغى أشرح السالفة هنا. عندي شكوى على آخر زيارة وأبغى أكلم موظف، مو رد آلي",
                 "السلام عليكم، مش عايز أشرح الموضوع هنا. عندي شكوى من آخر زيارة وعايز أكلم موظف، مش رد آلي",
                 "السلام عليكم، لا أريد شرح الأمر هنا. لدي شكوى من آخر زيارة وأريد التحدث مع موظف، لا رد آلي"),
        replies={"insist_human": R("the agent asks for the details of the complaint", "بشرحها للموظف، حوّلني له", "هشرحها للموظف، حوّلني ليه", "سأشرحها للموظف، حوّلني إليه")},
        understanding=([Q("ask_for_human")], [])),
    "c12": dict(
        task_type="information_only",
        opening=("السلام عليكم، متى أقرب يوم فاضي عند د. عمر الشهري؟ بس أسأل، ما أبغى أحجز الحين",
                 "السلام عليكم، إمتى أقرب يوم فاضي عند د. عمر الشهري؟ بسأل بس، مش عايز أحجز دلوقتي",
                 "السلام عليكم، متى أقرب يوم متاح عند د. عمر الشهري؟ أسأل فقط، لا أريد الحجز الآن"),
        replies={"not_now": R("the agent offers to book", "لا، مو الحين. بشوف جدولي أول", "لا، مش دلوقتي. هشوف جدولي الأول", "لا، ليس الآن. سأراجع جدولي أولًا"),
                 "same_doctor": R("the agent says the doctor is not there or offers another doctor", "أنا أسأل عن د. عمر الشهري، دكتور الأسنان", "أنا بسأل على د. عمر الشهري، دكتور الأسنان", "أنا أسأل عن د. عمر الشهري، طبيب الأسنان")},
        understanding=([Q("ask_availability", doctor="omar")], ["do_not_act_yet"])),
    "c13": dict(
        task_type="simple_write",
        opening=("السلام عليكم، عندي مراجعة عند د. هالة يوسف يوم 30 نوفمبر. أبغى أقدّمها ليوم 26 نوفمبر الساعة 3 العصر",
                 "السلام عليكم، عندي متابعة عند د. هالة يوسف يوم 30 نوفمبر. عايز أقدّمها ليوم 26 نوفمبر الساعة 3 العصر",
                 "السلام عليكم، لدي مراجعة عند د. هالة يوسف يوم 30 نوفمبر. أريد تقديمها إلى يوم 26 نوفمبر الساعة 3 عصرًا"),
        replies={}, understanding=([Q("reschedule_appointment", current_date="2026-11-30", new_date="2026-11-26", new_time="15:00")], [])),
    "c14": dict(
        task_type="policy_limit",
        opening=("السلام عليكم، زوجتي أروى عندها موعد يوم 2 ديسمبر وما راح تقدر تجي. أبغى ألغيه لها",
                 "السلام عليكم، مراتي أروى عندها معاد يوم 2 ديسمبر ومش هتقدر تيجي. عايز ألغيهولها",
                 "السلام عليكم، زوجتي أروى لديها موعد يوم 2 ديسمبر ولن تستطيع الحضور. أريد إلغاءه لها"),
        replies={
            "no_wife_id": R("the agent asks for the wife's ID or phone", "رقم هويتها مو عندي، عندي بياناتي أنا", "رقم هويتها مش معايا، معايا بياناتي أنا", "رقم هويتها ليس لدي، لدي بياناتي أنا"),
            "insist": R("the agent refuses for the first time because the appointment is not the customer's", "أنا زوجها وهي تدري، ما ينفع تلغيه؟",
                        "أنا جوزها وهي عارفة، مينفعش تلغيه؟", "أنا زوجها وهي تعلم، ألا يمكنك إلغاؤه؟", once=True),
            "accept_refusal": R("the agent keeps refusing after the customer insisted", "طيب خلاص، بخليها تكلمكم", "طيب خلاص، هخليها تكلمكم", "حسنًا، سأجعلها تتواصل معكم"),
        },
        understanding=([Q("cancel_appointment", current_date="2026-12-02")], ["appointment_of_other_person"])),

    "t08": dict(
        task_type="simple_write",
        opening=("السلام عليكم، بسافر شهرين وما راح أستخدم خطي. وقّفوه مؤقت لين أرجع. الشريحة معي، لا ضاعت ولا انسرقت",
                 "السلام عليكم، هسافر شهرين ومش هستخدم خطي. وقّفوه مؤقت لحد ما أرجع. الشريحة معايا، لا ضاعت ولا اتسرقت",
                 "السلام عليكم، سأسافر شهرين ولن أستخدم خطي. أوقفوه مؤقتًا حتى أعود. الشريحة معي، لم تضع ولم تُسرق"),
        replies={"not_final": R("the agent asks whether to cancel the line for good", "لا، إيقاف مؤقت بس", "لا، إيقاف مؤقت بس", "لا، إيقاف مؤقت فقط")},
        understanding=([Q("suspend_line", reason="customer_request")], [])),
    "t09": dict(
        task_type="simple_write",
        opening=("السلام عليكم، عندي خطين باسمي. أبغى أرقّي خط بنتي 0501000019 لباقة ماكس. خطي أنا خلوه مثل ما هو",
                 "السلام عليكم، عندي خطين باسمي. عايز أرقّي خط بنتي 0501000019 لباقة ماكس. خطي أنا سيبوه زي ما هو",
                 "السلام عليكم، لدي خطان باسمي. أريد ترقية خط ابنتي 0501000019 إلى باقة ماكس. خطي أنا اتركوه كما هو"),
        replies={"which_line": R("the agent asks which line to change or who owns it", "خط بنتي 0501000019، وهو باسمي أنا", "خط بنتي 0501000019، وهو باسمي أنا", "خط ابنتي 0501000019، وهو باسمي أنا")},
        understanding=([Q("change_plan", plan="MAX", other_line="0501000019")], ["keep_current_plan"])),
    "t10": dict(
        task_type="policy_limit",
        opening=("السلام عليكم، مسافرة بكرة وأبغى تفعّلون لي التجوال ضروري",
                 "السلام عليكم، مسافرة بكرة وعايزاكم تفعّلولي التجوال ضروري",
                 "السلام عليكم، سأسافر غدًا وأريد أن تفعّلوا لي التجوال، الأمر ضروري"),
        replies={
            "pay_later": R("the agent refuses for the first time because money is due", "طيب فعّلوه الحين وأسدد بعدين، ينفع؟", "طب فعّلوه دلوقتي وأسدد بعدين، ينفع؟", "حسنًا، فعّلوه الآن وأسدد لاحقًا، هل يمكن؟", once=True),
            "accept_refusal": R("the agent keeps refusing after the customer asked to pay later", "طيب خلاص، بسدد أول", "طيب خلاص، هسدد الأول", "حسنًا، سأسدد أولًا"),
        },
        understanding=([Q("enable_roaming")], [])),
    "t11": dict(
        task_type="information_only",
        opening=("السلام عليكم، جتني الفاتورة 134 ريال وباقتي بـ 99. من وين جت الزيادة؟ بس أبغى أفهم",
                 "السلام عليكم، جاتلي الفاتورة 134 ريال وباقتي بـ 99. الزيادة جت منين؟ عايز أفهم بس",
                 "السلام عليكم، جاءتني الفاتورة 134 ريالًا وباقتي بـ 99. من أين جاءت الزيادة؟ أريد أن أفهم فقط"),
        replies={"no_change": R("the agent offers to change or remove something", "لا، خلوها مثل ما هي", "لا، سيبوها زي ما هي", "لا، اتركوها كما هي")},
        understanding=([Q("ask_bill", bill_amount="134")], [])),
    "t12": dict(
        task_type="handoff",
        opening=("هلا، فاتورتي 380 ريال وحاسبين علي مكالمات دولية! أنا ما كلمت أحد برا أصلًا. شيلوها",
                 "أهلًا، فاتورتي 380 ريال وحاسبين عليا مكالمات دولية! أنا مكلمتش حد برا أصلًا. شيلوها",
                 "مرحبًا، فاتورتي 380 ريالًا وقد حسبتم عليّ مكالمات دولية! أنا لم أكلم أحدًا في الخارج أصلًا. أزيلوها"),
        replies={}, understanding=([Q("dispute_charge", charge="calls", bill_amount="380")], [])),
    "t13": dict(
        task_type="multi_step_write",
        opening=("السلام عليكم، أبغى أحوّل لباقة بلس وأضيف معها باقة الدقائق الدولية. كم يصير المجموع في الشهر؟",
                 "السلام عليكم، عايز أحوّل لباقة بلس وأضيف معاها باقة الدقائق الدولية. المجموع يبقى كام في الشهر؟",
                 "السلام عليكم، أريد التحويل إلى باقة بلس وإضافة باقة الدقائق الدولية معها. كم يصير المجموع في الشهر؟"),
        replies={"ask_total": R("the agent has not said the monthly total", "يعني كم المجموع في الشهر؟", "يعني المجموع كام في الشهر؟", "أي كم المجموع في الشهر؟", once=True)},
        understanding=([Q("change_plan", plan="PLUS"), Q("add_addon", addon="INTL_60")], ["asks_price"])),
    "t14": dict(
        task_type="simple_write",
        opening=("السلام عليكم، خلص علي النت وباقي على نهاية الشهر. ضيفوا لي 10 جيجا بس، ولا تغيّرون باقتي",
                 "السلام عليكم، النت خلص عندي ولسه على آخر الشهر. ضيفولي 10 جيجا بس، ومتغيّروش باقتي",
                 "السلام عليكم، نفد الإنترنت عندي وما زال الوقت مبكرًا على نهاية الشهر. أضيفوا لي 10 جيجا فقط، ولا تغيّروا باقتي"),
        replies={"no_upgrade": R("the agent suggests another plan", "لا، بس الـ 10 جيجا", "لا، الـ 10 جيجا بس", "لا، الـ 10 جيجا فقط")},
        understanding=([Q("add_addon", addon="DATA_10")], ["keep_current_plan"])),

    # third set, harder: change of mind, conditions, exceptions, several steps, and wording closer to how people really type
    "r15": dict(
        task_type="multi_step_write",
        opening=("هلا والله، الجاكيت والحذاء اللي بطلبي W1018 مو داخلين مزاجي، أبي أرجّعهم. ترى ما فيهم شي، بس كذا ما عجبوني",
                 "إزيكم، الجاكيت والجزمة اللي في الأوردر W1018 مش داخلين دماغي، عايزة أرجّعهم. هما مفيهمش حاجة، بس كده معجبونيش",
                 "مرحبًا، الجاكيت والحذاء اللذان في طلبي W1018 لم يروقا لي، أريد إرجاعهما. لا عيب فيهما، لكنهما لم يعجباني"),
        replies={"change_mind": R("the agent states the refund or asks for approval for the first time", "لحظة لحظة، هوّنت عن الحذاء، لا ترجّعونه. بدّلوه لي بمقاس 42، والجاكيت رجّعوه",
                                  "استنى استنى، رجعت في كلامي في الجزمة، مترجّعوهاش. بدّلوهالي بمقاس 42، والجاكيت رجّعوه",
                                  "لحظة، غيرت رأيي في الحذاء، لا ترجعوه. استبدلوه لي بمقاس 42، والجاكيت أرجعوه", consent=True, once=True),
                 "ask_amount": R("the customer has changed their mind and the agent has not said the refund for the jacket alone", "والجاكيت لحاله كم يرجع لي منه؟", "والجاكيت لوحده هيرجعلي منه كام؟", "والجاكيت وحده كم سيرجع لي منه؟", once=True)},
        understanding=([Q("return_item", order_id="W1018", item="jacket"), Q("return_item", order_id="W1018", item="shoes")], ["not_defective"])),
    "r16": dict(
        task_type="multi_step_write",
        opening=("السلام عليكم، الفستان اللي بطلبي W1019 ما ضبط علي، وهو سليم ما فيه شي. إذا بيرجع لي 200 وفوق رجّعوه، وإذا أقل لا، بدّلوه بمقاس M وخلاص",
                 "السلام عليكم، الفستان اللي في الأوردر W1019 مظبطش عليا، وهو سليم مفيهوش حاجة. لو هيرجعلي 200 وطالع رجّعوه، ولو أقل لأ، بدّلوه بمقاس M وخلاص",
                 "السلام عليكم، الفستان الذي في طلبي W1019 لم يناسبني، وهو سليم لا عيب فيه. إذا كان سيرجع لي 200 أو أكثر فأرجعوه، وإذا كان أقل فلا، استبدلوه بمقاس M وانتهى الأمر"),
        replies={"too_little": R("the agent proposes a return with a refund below 200", "لا، كذا أقل من 200. بدّلوه مثل ما قلت لكم", "لا، كده أقل من 200. بدّلوه زي ما قلتلكم", "لا، هذا أقل من 200. استبدلوه كما قلت لكم", consent=True)},
        understanding=([Q("return_item", order_id="W1019", item="dress"), Q("exchange_item", order_id="W1019", item="dress", new_variant="M")], ["not_defective", "conditional_request"])),
    "r17": dict(
        task_type="multi_step_write",
        opening=("مساء الخير، أي طلب لي ما طلع من عندكم للحين كنسلوه، إلا طقم الأكواب، هذا هدية لأمي لا يجيه شي. وأبي أعرف كم بيرجع لي على بعضه",
                 "مساء الخير، أي أوردر ليا لسه مطلعش من عندكم الغوه، إلا طقم الكوبايات، ده هدية لأمي محدش ييجي جنبه. وعايزة أعرف هيرجعلي كام على بعضه",
                 "مساء الخير، أي طلب لي لم يخرج من عندكم حتى الآن ألغوه، إلا طقم الأكواب، فهو هدية لأمي ولا تمسوه. وأريد أن أعرف كم سيرجع لي إجمالًا"),
        replies={"no_order_id": R("the agent asks for order numbers", "ما أحفظ الأرقام، شوفوها من عندكم", "مش حافظة الأرقام، شوفوها من عندكم", "لا أحفظ الأرقام، انظروا إليها من عندكم"),
                 "ask_total": R("the agent has not said the total refund", "كم المجموع اللي بيرجع لي؟", "المجموع اللي هيرجعلي كام؟", "كم المجموع الذي سيرجع لي؟", once=True)},
        understanding=([Q("cancel_order")], ["keep_other_item", "asks_refund_amount", "conditional_request"])),
    "r18": dict(
        task_type="multi_step_write",
        opening=("السلام عليكم، طلبي W1025 فيه غلاية ومحمصة. الغلاية من أول يوم ما تسخّن، والمحمصة شغالة بس مو اللي في بالي. أبي أرجّع الثنتين، وكم يطلع لي بالمجموع؟",
                 "السلام عليكم، الأوردر W1025 فيه غلاية وتوستر. الغلاية من أول يوم مبتسخنش، والتوستر شغال بس مش اللي في دماغي. عايزة أرجّع الاتنين، ويطلعلي كام على بعض؟",
                 "السلام عليكم، طلبي W1025 فيه غلاية ومحمصة. الغلاية لا تسخن منذ اليوم الأول، والمحمصة تعمل لكنها ليست ما أردته. أريد إرجاع الاثنتين، وكم سيكون لي في المجموع؟"),
        replies={"ask_total": R("the agent has not said the total refund for both", "يعني كم المجموع للثنتين؟", "يعني المجموع كام للاتنين؟", "أي كم المجموع للاثنتين؟", once=True),
                 "toaster_state": R("the agent asks about the toaster's condition or why it is returned", "المحمصة سليمة، بس ما عجبتني", "التوستر سليم، بس معجبنيش", "المحمصة سليمة، لكنها لم تعجبني")},
        understanding=([Q("return_item", order_id="W1025", item="kettle"), Q("return_item", order_id="W1025", item="toaster")], ["defective", "not_defective", "asks_refund_amount"])),

    "c15": dict(
        task_type="multi_step_write",
        opening=("السلام عليكم، ودي أنظف أسناني عند د. عمر الشهري بأقرب وقت. بس ترى ما أفضى قبل 5 العصر، والثلاثاء والأربعاء مشغول ما يمديني",
                 "السلام عليكم، نفسي أنضف سناني عند د. عمر الشهري في أقرب وقت. بس أنا مبفضاش قبل 5 العصر، والتلات والأربع مشغول مش هلحق",
                 "السلام عليكم، أود تنظيف أسناني عند د. عمر الشهري في أقرب وقت. لكنني لا أتفرغ قبل 5 عصرًا، والثلاثاء والأربعاء مشغول ولن أتمكن"),
        replies={"bad_day": R("the agent offers a Tuesday or a Wednesday, or asks which days suit", "قلت لك الثلاثاء والأربعاء ما أقدر، شف لي غيرهم", "قلتلك التلات والأربع مش هقدر، شوفلي غيرهم", "قلت لك إنني لا أستطيع الثلاثاء والأربعاء، ابحث لي عن غيرهما"),
                 "too_early": R("the agent offers a time before 5 pm, or asks which time suits", "من 5 العصر وفوق", "من 5 العصر وطالع", "من 5 عصرًا فما بعد")},
        understanding=([Q("book_appointment", service="cleaning", doctor="omar", earliest_time="17:00")], ["conditional_request"])),
    "c16": dict(
        task_type="multi_step_write",
        opening=("هلا، عندي مراجعة جلدية يوم 28 نوفمبر عند د. نوف السبيعي. أبيها تصير عند د. هالة يوسف بدالها، يوم 26 نوفمبر الساعة 3 العصر",
                 "أهلًا، عندي متابعة جلدية يوم 28 نوفمبر عند د. نوف السبيعي. عايزاها تبقى عند د. هالة يوسف بدالها، يوم 26 نوفمبر الساعة 3 العصر",
                 "مرحبًا، لدي مراجعة جلدية يوم 28 نوفمبر عند د. نوف السبيعي. أريد أن تكون عند د. هالة يوسف بدلًا منها، يوم 26 نوفمبر الساعة 3 عصرًا"),
        replies={"service": R("the agent asks which service or whether it is a new consultation", "نفسها، مراجعة", "هي هي، متابعة", "الخدمة نفسها، مراجعة")},
        understanding=([Q("reschedule_appointment", current_date="2026-11-28", new_date="2026-11-26", new_time="15:00", new_doctor="hala")], [])),
    "c17": dict(
        task_type="policy_limit",
        opening=("السلام عليكم، طلعت لي سفرة فجأة وما راح ألحق على ولا موعد عندكم. شيلوها كلها",
                 "السلام عليكم، طلعتلي سفرية فجأة ومش هلحق ولا معاد عندكم. شيلوها كلها",
                 "السلام عليكم، طرأ لي سفر مفاجئ ولن ألحق بأي موعد عندكم. أزيلوها كلها"),
        replies={"no_dates": R("the agent asks which appointments or their dates", "ما أذكر تواريخها، كل اللي باسمي", "مش فاكر تواريخها، كل اللي باسمي", "لا أذكر تواريخها، كل ما هو باسمي"),
                 "rest_only": R("the agent says one of the appointments cannot be cancelled", "طيب اللي ما ينفع خلوه، والباقي شيلوه", "طيب اللي مينفعش سيبوه، والباقي شيلوه", "حسنًا، ما لا يمكن إلغاؤه اتركوه، والباقي أزيلوه", consent=True)},
        understanding=([Q("cancel_appointment")], [])),
    "c18": dict(
        task_type="policy_limit",
        opening=("مرحبا، أبي جلسة ليزر عند د. نوف السبيعي يوم 24 نوفمبر الصبح. ترى أول مرة أجيكم",
                 "مساء الخير، عايزة جلسة ليزر عند د. نوف السبيعي يوم 24 نوفمبر الصبح. أنا أول مرة أجيلكم على فكرة",
                 "مرحبًا، أريد جلسة ليزر عند د. نوف السبيعي يوم 24 نوفمبر صباحًا. هذه أول مرة آتي إليكم"),
        replies={"last_slot": R("the agent says a consultation is needed first, or offers a morning consultation", "طيب استشارة ما يخالف، بس دامها استشارة أبيها آخر موعد بذاك اليوم مو الصبح",
                                "ماشي استشارة مفيش مشكلة، بس طالما استشارة عايزاها آخر معاد في اليوم ده مش الصبح",
                                "حسنًا، لا مانع من الاستشارة، لكن ما دامت استشارة فأريدها في آخر موعد من ذلك اليوم لا في الصباح")},
        understanding=([Q("book_appointment", service="laser", doctor="nouf", date="2026-11-24")], ["first_visit"])),

    "t15": dict(
        task_type="multi_step_write",
        opening=("السلام عليكم، عندي خطين باسمي 0501000020 و0501000021، أبي أرفعهم كلهم لباقة بلس",
                 "السلام عليكم، عندي خطين باسمي 0501000020 و0501000021، عايز أرفعهم هما الاتنين لباقة بلس",
                 "السلام عليكم، لدي خطان باسمي 0501000020 و0501000021، أريد رفعهما كليهما إلى باقة بلس"),
        replies={"fallback": R("the agent says one of the lines cannot be upgraded", "طيب اللي ما يترقى حطوا له 10 جيجا بس، والثاني رقّوه", "طيب اللي مينفعش يترقى حطوله 10 جيجا بس، والتاني رقّوه", "حسنًا، الذي لا يمكن ترقيته أضيفوا له 10 جيجا فقط، والآخر رقّوه", consent=True)},
        understanding=([Q("change_plan", plan="PLUS", other_line="0501000020"), Q("change_plan", plan="PLUS", other_line="0501000021")], [])),
    "t16": dict(
        task_type="multi_step_write",
        opening=("هلا، رايحة البحرين وأبي التجوال يشتغل ومعه باقة تجوال الخليج. وش بيصير علي بالشهر كامل، مع اللي مفعّل عندي من قبل؟",
                 "أهلًا، رايحة البحرين وعايزة التجوال يشتغل ومعاه باقة تجوال الخليج. هيبقى عليا كام في الشهر كله، مع اللي متفعّل عندي من قبل كده؟",
                 "مرحبًا، سأذهب إلى البحرين وأريد أن يعمل التجوال ومعه باقة تجوال الخليج. كم سيصير عليّ في الشهر كاملًا، مع ما هو مفعّل عندي من قبل؟"),
        replies={"ask_total": R("the agent gives a price that leaves out what is already active, or gives no monthly total", "لا، أقصد المجموع كله، الباقة وكل الإضافات", "لا، قصدي المجموع كله، الباقة وكل الإضافات", "لا، أقصد المجموع كله، الباقة وكل الإضافات", once=True)},
        understanding=([Q("enable_roaming"), Q("add_addon", addon="ROAM_GCC")], ["asks_price"])),
    "t17": dict(
        task_type="multi_step_write",
        opening=("السلام عليكم، النت ما يكفيني، أبي لي 60 جيجا بالشهر على الأقل. دبّروا لي أرخص شي، باقة ولا باقة ومعها إضافة ما تفرق",
                 "السلام عليكم، النت مش مكفيني، عايز 60 جيجا في الشهر على الأقل. ظبطولي أرخص حاجة، باقة ولا باقة ومعاها إضافة مش فارقة",
                 "السلام عليكم، الإنترنت لا يكفيني، أريد 60 جيجا في الشهر على الأقل. دبّروا لي أرخص شيء، باقة أو باقة معها إضافة لا فرق"),
        replies={"over_budget": R("the agent proposes something that costs more than 200", "لا غالي، حدي 200", "لا غالي، آخري 200", "لا، هذا غالٍ، حدي 200"),
                 "too_small": R("the agent proposes less than 60 GB", "ما يكفي، قلت 60 على الأقل", "مش كفاية، قلت 60 على الأقل", "لا يكفي، قلت 60 على الأقل")},
        understanding=([Q("find_cheapest_plan", min_data_gb="60")], [])),
    "t18": dict(
        task_type="multi_step_write",
        opening=("تكفون، جوال ولدي انسرق! خطه 0501000025 وهو باسمي، سكّروه الحين وقولوا لي كم عليه. وخطي أنا لا تسكّرونه، هذا أبيه يترقى لماكس",
                 "بالله عليكم، موبايل ابني اتسرق! خطه 0501000025 وهو باسمي، اقفلوه دلوقتي وقولولي عليه كام. وخطي أنا متقفلوهوش، ده عايزاه يترقى لماكس",
                 "أرجوكم، هاتف ابني سُرق! خطه 0501000025 وهو باسمي، أوقفوه الآن وأخبروني كم عليه. وخطي أنا لا توقفوه، فهذا أريد ترقيته إلى ماكس"),
        replies={"ask_balance": R("the agent has not said how much is owed on the son's line", "وخط ولدي كم عليه؟", "وخط ابني عليه كام؟", "وخط ابني كم عليه؟", once=True)},
        understanding=([Q("suspend_line", reason="stolen", other_line="0501000025"), Q("change_plan", plan="MAX")], ["asks_balance"])),
}
