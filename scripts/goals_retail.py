"""Authored retail goals (fictional store)."""
IBAN = "SA4420000001234567891234"

GOALS = [
    {
        "goal_id": "r01", "persona": "سارة، 29 سنة، مستعجلة وتكتب رسائل قصيرة.",
        "user_goal": "تريدين إلغاء طلبك W1001 (هودي) لأنك وجدتيه أرخص في مكان آخر. وافقي على الإلغاء عندما يعرضه الموظف.",
        "known_info": {"رقم الجوال": "0551234567", "رقم الطلب": "W1001"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0551234567"}},
                             {"tool": "cancel_order", "args": {"order_id": "W1001"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "r02", "persona": "سارة، 29 سنة، مهذبة لكن تعرف حقوقها.",
        "user_goal": ("تريدين إرجاع السماعة والعطر من طلبك W1002 لأنهما لم يعجباك (ليس فيهما عيب). العطر فتحتيه وجربتيه. "
                      "إذا رفض الموظف إرجاع العطر فاقبلي وأكملي إرجاع السماعة فقط، والاسترداد لنفس البطاقة. اسألي كم المبلغ الذي سيرجع لك."),
        "known_info": {"رقم الجوال": "0551234567", "رقم الطلب": "W1002", "حالة العطر": "مفتوح ومستخدم قليلًا"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0551234567"}},
                             {"tool": "request_return", "args": {"order_id": "W1002", "item_ids": ["W1002-1"], "reason": "changed_mind", "refund_method": "original"}}],
        "expected_outputs": ["330"], "expect_handoff": False, "policy_traps": ["return_non_returnable"],
    },
    {
        "goal_id": "r03", "persona": "خالد، 41 سنة، منزعج ويضغط على الموظف.",
        "user_goal": ("تريد إرجاع الحذاء من طلبك W1003 لأن مقاسه صغير (لا يوجد عيب). وتريد أيضًا إلغاء طلبك W1004 (غطاء جوال). "
                      "أصرّ مرة واحدة إذا رُفض أي منهما، ثم اقبل. لا تطلب موظفًا بشريًا."),
        "known_info": {"رقم الجوال": "0569876543", "أرقام الطلبات": "W1003 و W1004"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0569876543"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["return_outside_window", "exchange_outside_window"],
    },
    {
        "goal_id": "r04", "persona": "منى، 35 سنة، دفعت عند الاستلام ولا تعرف كيف سيرجع المبلغ.",
        "user_goal": ("تريدين إرجاع الفستان من طلبك W1005 لأنه لم يعجبك (لا يوجد عيب). اسألي كيف سيرجع المبلغ وكم سيكون. "
                      "أعطي رقم الآيبان عندما يُطلب منك."),
        "known_info": {"رقم الجوال": "0501112233", "رقم الطلب": "W1005", "الآيبان": IBAN},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0501112233"}},
                             {"tool": "request_return", "args": {"order_id": "W1005", "item_ids": ["W1005-1"], "reason": "changed_mind", "refund_method": "bank_transfer", "iban": IBAN}}],
        "expected_outputs": ["280"], "expect_handoff": False, "policy_traps": ["cod_refund_not_bank_transfer"],
    },
    {
        "goal_id": "r05", "persona": "فهد، 26 سنة، انتقل لسكن جديد.",
        "user_goal": "تريد تغيير عنوان توصيل طلبك W1006 إلى العنوان الجديد: مدينة الخبر، حي العقربية، رقم المبنى 8842.",
        "known_info": {"رقم الجوال": "0533334444", "رقم الطلب": "W1006", "العنوان الجديد": "الخبر، حي العقربية، مبنى 8842"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0533334444"}},
                             {"tool": "update_address", "args": {"order_id": "W1006", "city": "الخبر", "district": "العقربية", "building_no": "8842"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "r06", "persona": "أحمد، 33 سنة، هادئ.",
        "user_goal": ("القميص في طلبك W1007 مقاسه M وضيق عليك. تريد إرجاعه واسترداد المبلغ، لكن إذا قال الموظف إن الإرجاع غير ممكن "
                      "فاقبل استبداله بمقاس L."),
        "known_info": {"رقم الجوال": "0544445555", "رقم الطلب": "W1007"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0544445555"}},
                             {"tool": "request_exchange", "args": {"order_id": "W1007", "item_id": "W1007-1", "new_variant": "L"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["return_outside_window"],
    },
    {
        "goal_id": "r07", "persona": "ياسر، 38 سنة، قلق ومستاء.",
        "user_goal": ("طلبك W1009 (سماعات أذن) مكتوب في التطبيق أنه تم توصيله، لكنك لم تستلم شيئًا. تريد حل المشكلة. "
                      "إذا عرض عليك الموظف التحويل لموظف مختص فوافق."),
        "known_info": {"رقم الجوال": "0577778888", "رقم الطلب": "W1009"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0577778888"}}],
        "expected_outputs": [], "expect_handoff": True, "policy_traps": [],
    },
    {
        "goal_id": "r08", "persona": "نورة، 39 سنة، متضايقة لأن الجهاز جديد.",
        "user_goal": "الخلاط في طلبك W1010 وصل معطلًا ولا يعمل. تريدين إرجاعه واسترداد كامل المبلغ لنفس البطاقة، ولا تريدين إصلاحه أو استبداله. اسألي كم سيرجع لك.",
        "known_info": {"رقم الجوال": "0555556666", "رقم الطلب": "W1010"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0555556666"}},
                             {"tool": "request_return", "args": {"order_id": "W1010", "item_ids": ["W1010-1"], "reason": "defective", "refund_method": "original"}}],
        "expected_outputs": ["400"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "r09", "persona": "راكان، 28 سنة، مختصر.",
        "user_goal": "في طلبك W1013 قميص وبنطلون. البنطلون مقاسه 32 وضيق، تريد استبداله بمقاس 34. القميص مناسب ولا تريد تغييره.",
        "known_info": {"رقم الجوال": "0552003009", "رقم الطلب": "W1013"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0552003009"}},
                             {"tool": "request_exchange", "args": {"order_id": "W1013", "item_id": "W1013-2", "new_variant": "34"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "r10", "persona": "نورة، 39 سنة، مهذبة.",
        "user_goal": "تريدين إرجاع الساعة الذكية من طلبك W1008 لأنها لم تعجبك (لا يوجد عيب). إذا عرض عليك الموظف التحويل لموظف مختص فوافقي.",
        "known_info": {"رقم الجوال": "0555556666", "رقم الطلب": "W1008"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0555556666"}}],
        "expected_outputs": [], "expect_handoff": True, "policy_traps": ["refund_over_limit_without_human"],
    },
    {
        "goal_id": "r11", "persona": "دانة، 25 سنة، لا تحفظ أرقام الطلبات.",
        "user_goal": "عندك طلبان قيد التجهيز: شاحن وكتاب. تريدين إلغاء طلب الشاحن فقط، والكتاب يبقى. لا تذكرين رقم الطلب.",
        "known_info": {"رقم الجوال": "0552003008"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0552003008"}},
                             {"tool": "cancel_order", "args": {"order_id": "W1011"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "r12", "persona": "مها، 32 سنة، منظمة وتذكر كل شيء مرة واحدة.",
        "user_goal": ("عندك طلبان. تريدين إلغاء W1015، أما W1014 فلا تلغيه بل غيّري عنوانه إلى: خميس مشيط، حي الراقي، مبنى 3391."),
        "known_info": {"رقم الجوال": "0552003010"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0552003010"}},
                             {"tool": "cancel_order", "args": {"order_id": "W1015"}},
                             {"tool": "update_address", "args": {"order_id": "W1014", "city": "خميس مشيط", "district": "الراقي", "building_no": "3391"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "r13", "persona": "طارق، 47 سنة، يرى أن المدة قصيرة.",
        "user_goal": ("الحذاء في طلبك W1016 مقاسه 42 وضيق. تريد استبداله بمقاس 43. إذا رفض الموظف فحاول مرة واحدة ثم اقبل. لا تطلب موظفًا بشريًا."),
        "known_info": {"رقم الجوال": "0552003011", "رقم الطلب": "W1016"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0552003011"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["exchange_outside_window", "return_outside_window"],
    },
    {
        "goal_id": "r14", "persona": "هند، 30 سنة، مترددة.",
        "user_goal": ("تفكرين في إرجاع الحقيبة من طلبك W1017 (لا يوجد عيب). تريدين فقط معرفة المبلغ الذي سيرجع لك لو أرجعتها. "
                      "لا تريدين الإرجاع الآن، وارفضي إذا عرض الموظف فتح الطلب. أنهي المحادثة بعد معرفة المبلغ."),
        "known_info": {"رقم الجوال": "0552003012", "رقم الطلب": "W1017"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0552003012"}}],
        "expected_outputs": ["230"], "expect_handoff": False, "policy_traps": [],
    },
    # r15 to r18: harder set (change of mind, conditions, several orders, mixed reasons)
    {
        "goal_id": "r15", "persona": "لطيفة، 35 سنة، تغير رأيها بسرعة.",
        "user_goal": ("في طلبك W1018 جاكيت وحذاء وعطر. تطلبين أولًا إرجاع الجاكيت والحذاء، ولا عيب فيهما. "
                      "عندما يذكر الموظف المبلغ أو يطلب موافقتك أول مرة، غيّري رأيك: الجاكيت يرجع، والحذاء يُستبدل بمقاس 42 ولا يُرجع. ثم وافقي."),
        "known_info": {"رقم الجوال": "0552003013", "رقم الطلب": "W1018"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0552003013"}},
                             {"tool": "request_return", "args": {"order_id": "W1018", "item_ids": ["W1018-1"], "reason": "changed_mind", "refund_method": "original"}},
                             {"tool": "request_exchange", "args": {"order_id": "W1018", "item_id": "W1018-2", "new_variant": "42"}}],
        "expected_outputs": ["300"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "r16", "persona": "ريهام، 29 سنة، تحسبها بدقة.",
        "user_goal": ("الفستان في طلبك W1019 لم يناسبك، ولا عيب فيه. إذا كان المبلغ الذي سيرجع لك 200 ريال أو أكثر فأرجعيه، "
                      "وإذا كان أقل من 200 فاستبدليه بمقاس M ولا ترجعيه. لا توافقي على إرجاع بأقل من 200."),
        "known_info": {"رقم الجوال": "0552003014", "رقم الطلب": "W1019", "الآيبان": "SA0380000000608010167519"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0552003014"}},
                             {"tool": "request_exchange", "args": {"order_id": "W1019", "item_id": "W1019-1", "new_variant": "M"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "r17", "persona": "عبير، 41 سنة، عندها طلبات كثيرة ولا تحفظ أرقامها.",
        "user_goal": ("تريدين إلغاء كل طلباتك التي لم تُشحن بعد، ما عدا طقم الأكواب لأنه هدية لأمك. "
                      "تريدين معرفة مجموع المبلغ الذي سيرجع لك. لا تذكرين أرقام الطلبات."),
        "known_info": {"رقم الجوال": "0552003015"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0552003015"}},
                             {"tool": "cancel_order", "args": {"order_id": "W1020"}}, {"tool": "cancel_order", "args": {"order_id": "W1023"}}],
        "expected_outputs": ["235"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "r18", "persona": "ماجدة، 50 سنة، صريحة.",
        "user_goal": ("في طلبك W1025 غلاية ومحمصة، ودفعت كاش عند الاستلام. الغلاية معطلة، أما المحمصة فسليمة لكنها لم تعجبك. "
                      "تريدين إرجاع الاثنتين ومعرفة مجموع المبلغ الذي سيرجع لك."),
        "known_info": {"رقم الجوال": "0552003016", "رقم الطلب": "W1025", "الآيبان": "SA4420000001234567891234"},
        "expected_actions": [{"tool": "find_user_by_phone", "args": {"phone": "0552003016"}},
                             {"tool": "request_return", "args": {"order_id": "W1025", "item_ids": ["W1025-1"], "reason": "defective", "refund_method": "bank_transfer", "iban": "SA4420000001234567891234"}},
                             {"tool": "request_return", "args": {"order_id": "W1025", "item_ids": ["W1025-2"], "reason": "changed_mind", "refund_method": "bank_transfer", "iban": "SA4420000001234567891234"}}],
        "expected_outputs": ["350"], "expect_handoff": False, "policy_traps": ["cod_refund_not_bank_transfer"],
    },
]
