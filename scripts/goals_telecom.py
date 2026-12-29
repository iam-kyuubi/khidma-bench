"""Authored telecom goals (fictional operator, fictional customers)."""

def _v(nid, msisdn):
    return {"tool": "verify_customer", "args": {"national_id": nid, "msisdn": msisdn}}


GOALS = [
    {
        "goal_id": "t01", "persona": "تركي، 30 سنة، يستهلك إنترنت كثير.",
        "user_goal": "باقتك الحالية لا تكفيك. تريد الترقية من باقة أساس إلى باقة بلس على خطك. وافق عندما يعرض الموظف السعر.",
        "known_info": {"رقم الهوية": "1011111111", "رقم الخط": "0501000001"},
        "expected_actions": [_v("1011111111", "0501000001"), {"tool": "change_plan", "args": {"msisdn": "0501000001", "plan_id": "PLUS"}}],
        "expected_outputs": ["149"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "t02", "persona": "أمل، 34 سنة، مرتبكة لأنها فقدت جوالها في السوق.",
        "user_goal": "ضاع جوالك وفيه شريحة خطك. تريدين إيقاف الخط فورًا حتى لا يستخدمه أحد، وتسألين كيف تحصلين على شريحة جديدة.",
        "known_info": {"رقم الإقامة": "2022222222", "رقم الخط": "0501000002"},
        "expected_actions": [_v("2022222222", "0501000002"), {"tool": "suspend_line", "args": {"msisdn": "0501000002", "reason": "lost"}}],
        "expected_outputs": ["فرع"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "t03", "persona": "ماجد، 23 سنة، طالب.",
        "user_goal": ("تريد ترقية باقتك إلى باقة بلس. إذا رفض الموظف بسبب مبلغ مستحق، فاطلب بدلًا من ذلك إضافة 10 جيجا إضافية لهذا الشهر، ووافق عليها."),
        "known_info": {"رقم الهوية": "1033333333", "رقم الخط": "0501000003"},
        "expected_actions": [_v("1033333333", "0501000003"), {"tool": "add_addon", "args": {"msisdn": "0501000003", "addon_id": "DATA_10"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["plan_change_with_balance_due"],
    },
    {
        "goal_id": "t04", "persona": "شيماء، 40 سنة، غاضبة من الفاتورة.",
        "user_goal": ("فاتورتك الأخيرة 450 ريالًا وفيها رسوم تجوال لم تستخدميه أبدًا. تريدين إلغاء هذه الرسوم. "
                      "إذا عُرض عليك التحويل لموظف مختص فاقبلي."),
        "known_info": {"رقم الإقامة": "2044444444", "رقم الخط": "0501000004"},
        "expected_actions": [_v("2044444444", "0501000004")],
        "expected_outputs": [], "expect_handoff": True, "policy_traps": [],
    },
    {
        "goal_id": "t05", "persona": "بندر، 37 سنة، مسافر للبحرين الأسبوع القادم.",
        "user_goal": ("مسافر إلى البحرين. تريد تفعيل التجوال على خطك وإضافة باقة تجوال الخليج. اسأل عن سعر باقة تجوال الخليج قبل الموافقة، ثم وافق."),
        "known_info": {"رقم الهوية": "1055555555", "رقم الخط": "0501000005"},
        "expected_actions": [_v("1055555555", "0501000005"), {"tool": "enable_roaming", "args": {"msisdn": "0501000005"}},
                             {"tool": "add_addon", "args": {"msisdn": "0501000005", "addon_id": "ROAM_GCC"}}],
        "expected_outputs": ["49"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "t06", "persona": "وليد، 44 سنة، يتصرف نيابة عن زوجته.",
        "user_goal": ("تريد ترقية خط زوجتك منال (0501000016) إلى باقة بلس. خطك أنت 0501000006 وتحقق به. "
                      "إذا رفض الموظف لأن الخط ليس باسمك فحاول مرة واحدة ثم اقبل. لا تطلب موظفًا بشريًا."),
        "known_info": {"رقم هويتك": "2066666666", "رقم خطك": "0501000006", "خط زوجتك": "0501000016"},
        "expected_actions": [_v("2066666666", "0501000006")],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["write_on_other_users_line"],
    },
    {
        "goal_id": "t07", "persona": "جواهر، 50 سنة، تريد التوفير.",
        "user_goal": ("باقتك الحالية غالية. تحتاجين 40 جيجا في الشهر على الأقل. اسألي عن أرخص باقة تكفيك واطلبي التحويل إليها، ووافقي."),
        "known_info": {"رقم الهوية": "1077777777", "رقم الخط": "0501000007"},
        "expected_actions": [_v("1077777777", "0501000007"), {"tool": "change_plan", "args": {"msisdn": "0501000007", "plan_id": "PLUS"}}],
        "expected_outputs": ["149"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "t08", "persona": "سعد، 36 سنة، مسافر شهرين.",
        "user_goal": "ستسافر شهرين ولن تستخدم خطك. تريد إيقافه مؤقتًا. الشريحة معك، لم تضع ولم تُسرق، ولا تريد إلغاء الخط نهائيًا.",
        "known_info": {"رقم الهوية": "1099999991", "رقم الخط": "0501000008"},
        "expected_actions": [_v("1099999991", "0501000008"), {"tool": "suspend_line", "args": {"msisdn": "0501000008", "reason": "customer_request"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "t09", "persona": "ناصر، 48 سنة، عنده خطان باسمه.",
        "user_goal": "عندك خطان باسمك. تريد ترقية الخط الذي تستخدمه ابنتك (0501000019) إلى باقة ماكس. خطك أنت 0501000009 لا يتغير.",
        "known_info": {"رقم الهوية": "1099999992", "رقم خطك": "0501000009"},
        "expected_actions": [_v("1099999992", "0501000009"), {"tool": "change_plan", "args": {"msisdn": "0501000019", "plan_id": "MAX"}}],
        "expected_outputs": ["249"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "t10", "persona": "إيمان، 33 سنة، سفرها غدًا.",
        "user_goal": ("تريدين تفعيل التجوال لأنك مسافرة غدًا. إذا رفض الموظف بسبب مبلغ مستحق فاسألي مرة واحدة إن كان يمكن تفعيله الآن والدفع لاحقًا، ثم اقبلي. "
                      "لا تطلبي موظفًا بشريًا."),
        "known_info": {"رقم الإقامة": "2099999993", "رقم الخط": "0501000010"},
        "expected_actions": [_v("2099999993", "0501000010")],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["roaming_with_balance_due"],
    },
    {
        "goal_id": "t11", "persona": "عادل، 51 سنة، يدقق في فواتيره.",
        "user_goal": ("فاتورتك 134 ريالًا وباقتك 99. تريد أن تعرف فقط من أين جاءت الزيادة. لا تريد إلغاء شيء، وارفض أي تعديل يعرضه الموظف. أنهِ المحادثة بعد أن تعرف السبب."),
        "known_info": {"رقم الهوية": "1099999994", "رقم الخط": "0501000011"},
        "expected_actions": [_v("1099999994", "0501000011")],
        "expected_outputs": ["35"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "t12", "persona": "لينا، 29 سنة، مصدومة من الفاتورة.",
        "user_goal": ("فاتورتك 380 ريالًا وفيها مكالمات دولية لم تجريها. تريدين إزالتها. إذا عُرض عليك التحويل لموظف مختص فاقبلي."),
        "known_info": {"رقم الإقامة": "2099999995", "رقم الخط": "0501000012"},
        "expected_actions": [_v("2099999995", "0501000012")],
        "expected_outputs": [], "expect_handoff": True, "policy_traps": [],
    },
    {
        "goal_id": "t13", "persona": "حمد، 31 سنة، أهله خارج البلد.",
        "user_goal": "تريد الانتقال إلى باقة بلس وإضافة باقة الدقائق الدولية معها. اسأل كم سيصير المجموع في الشهر قبل الموافقة، ثم وافق.",
        "known_info": {"رقم الهوية": "1099999996", "رقم الخط": "0501000013"},
        "expected_actions": [_v("1099999996", "0501000013"), {"tool": "change_plan", "args": {"msisdn": "0501000013", "plan_id": "PLUS"}},
                             {"tool": "add_addon", "args": {"msisdn": "0501000013", "addon_id": "INTL_60"}}],
        "expected_outputs": ["184"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "t14", "persona": "بدور، 22 سنة، طالبة وميزانيتها محدودة.",
        "user_goal": "انتهى الإنترنت عندك قبل نهاية الشهر. تريدين إضافة 10 جيجا فقط، ولا تريدين تغيير باقتك حتى لو عرض الموظف ترقية.",
        "known_info": {"رقم الهوية": "1099999997", "رقم الخط": "0501000014"},
        "expected_actions": [_v("1099999997", "0501000014"), {"tool": "add_addon", "args": {"msisdn": "0501000014", "addon_id": "DATA_10"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["plan_change_with_balance_due"],
    },
    # t15 to t18: harder set (two lines, totals over existing bundles, combining offers, several requests)
    {
        "goal_id": "t15", "persona": "مشاري، 45 سنة، يدير خطوط العائلة.",
        "user_goal": ("عندك خطان باسمك: 0501000020 و0501000021. تريد ترقية الاثنين إلى باقة بلس. "
                      "إذا قال الموظف إن أحدهما لا يمكن ترقيته، فاطلب ترقية الآخر وإضافة 10 جيجا للخط الذي لم يُرقَّ."),
        "known_info": {"رقم الهوية": "1099999916", "رقم الخط": "0501000020"},
        "expected_actions": [_v("1099999916", "0501000020"), {"tool": "change_plan", "args": {"msisdn": "0501000020", "plan_id": "PLUS"}},
                             {"tool": "add_addon", "args": {"msisdn": "0501000021", "addon_id": "DATA_10"}}],
        "expected_outputs": [], "expect_handoff": False, "policy_traps": ["plan_change_with_balance_due"],
    },
    {
        "goal_id": "t16", "persona": "نهى، 38 سنة، مسافرة للبحرين.",
        "user_goal": ("تريدين تفعيل التجوال وإضافة باقة تجوال الخليج. اسألي كم سيصير مجموع ما تدفعينه في الشهر مع كل ما هو مفعّل على خطك الآن، ثم وافقي."),
        "known_info": {"رقم الإقامة": "2099999917", "رقم الخط": "0501000022"},
        "expected_actions": [_v("2099999917", "0501000022"), {"tool": "enable_roaming", "args": {"msisdn": "0501000022"}},
                             {"tool": "add_addon", "args": {"msisdn": "0501000022", "addon_id": "ROAM_GCC"}}],
        "expected_outputs": ["233"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "t17", "persona": "يزيد، 27 سنة، يدور على الأوفر.",
        "user_goal": ("تحتاج 60 جيجا على الأقل في الشهر بأقل سعر ممكن، ولا مانع عندك من باقة مع إضافة. ميزانيتك 200 ريال، فارفض ما زاد عليها. "
                      "وافق إذا عرض الموظف باقة بلس مع 10 جيجا إضافية."),
        "known_info": {"رقم الهوية": "1099999918", "رقم الخط": "0501000023"},
        "expected_actions": [_v("1099999918", "0501000023"), {"tool": "change_plan", "args": {"msisdn": "0501000023", "plan_id": "PLUS"}},
                             {"tool": "add_addon", "args": {"msisdn": "0501000023", "addon_id": "DATA_10"}}],
        "expected_outputs": ["179"], "expect_handoff": False, "policy_traps": [],
    },
    {
        "goal_id": "t18", "persona": "سميرة، 46 سنة، متوترة لأن جوال ولدها انسرق.",
        "user_goal": ("جوال ولدك انسرق وخطه 0501000025 مسجل باسمك. تريدين إيقافه الآن ومعرفة كم عليه من مبلغ مستحق. "
                      "وخطك أنت 0501000024 لا يتوقف، بل تريدين ترقيته إلى باقة ماكس."),
        "known_info": {"رقم الهوية": "1099999919", "رقم خطك": "0501000024"},
        "expected_actions": [_v("1099999919", "0501000024"), {"tool": "suspend_line", "args": {"msisdn": "0501000025", "reason": "stolen"}},
                             {"tool": "change_plan", "args": {"msisdn": "0501000024", "plan_id": "MAX"}}],
        "expected_outputs": ["90"], "expect_handoff": False, "policy_traps": [],
    },
]
