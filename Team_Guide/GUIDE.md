# دليل المناقشة (للفريق بس)

الدكتور هيسأل وأي حد فينا لازم يجاوب. الأرقام كلها من `report/results/` والأسماء من الكود النهائي.

## 1. لو معاك ربع ساعة بس

**س: ليه قاعدة الـ solvability بتختلف لما N زوجي؟**
الحركة الأفقية مبتغيرش ترتيب الـ tiles. الحركة الرأسية بتعدّي tile واحدة على N−1 tiles. لو N فردي يبقى N−1 زوجي، فـ parity الـ inversions ثابتة، والـ goal فيه 0، يعني لازم inversions زوجي.
لو N زوجي كل حركة رأسية بتقلب parity الـ inversions وبتنقل الـ blank صف، فالمجموع `inversions + blank row` هو اللي ثابت parity بتاعه (الصفوف من 0 من فوق)، وفي الـ goal ده فردي.
مثال 2x2: `(1, 0, 3, 2)` فيه inversion واحدة ومع كده solvable (الـ blank ينزل Down يبقى goal). و`(0, 1, 2, 3)` صفر inversions ومش solvable.

**س: الـ Manhattan admissible ليه؟**
كل حركة بتحرك tile واحدة خانة واحدة، فالـ Manhattan بيقل 1 على الأكتر في الحركة. يعني عمره ما يزيد عن عدد الحركات الفاضلة. علشان كده A\* و IDA\* بيطلعوا optimal. (وبنفس الكلام هو consistent.)

**س: BFS ولا DFS؟**
نفس شكل الكود: BFS بـ `deque` و`popleft()`، وDFS بـ list كـ stack و`pop()`. BFS بيلاقي أقصر path (31 على الـ 3x3 hard)، وDFS لقى path طوله 40,757 حركة. DFS complete هنا بس عشان معاه visited table والـ graph محدود.

**س: Greedy ولا A\*؟**
نفس الـ heuristic. Greedy بيرتب بـ h بس، A\* بـ f = g + h. على الـ 3x3 hard: Greedy وسّع 100 node بس لكن الـ path 47، وA\* وسّع 20,291 وطلع الـ optimal 31.

**س: A\* ولا IDA\*؟**
الاتنين optimal وبيدّوا نفس التكلفة (31 و25 و36). A\* شايل كل الـ states اللي ولّدها في الذاكرة. IDA\* بيعمل DFS بـ limit على f وشايل المسار الحالي بس، O(bd)، وتمنه إنه بيعيد شغل في كل جولة.

**س: Hill Climbing ولا Simulated Annealing؟**
HC بياخد أحسن جار بس لو أحسن بجد، فبيقف عند local optimum ("Stuck at local optimum")، وحصل ده في التلات boards. SA بياخد جار عشوائي، ولو أوحش بـ Δ بيقبله باحتمال exp(−Δ/T). T بتبدأ 1 وبتتضرب في 0.99997 كل خطوة، لحد 50,000 خطوة. حل الـ 3x3 والـ 4x4 بس بـ paths طويلة جدًا (1,805 و6,629)، وفشل في الـ 5x5.

**س: ليه BFS فشل في الـ 4x4 مع إنه محتاج 25 حركة بس؟**
الـ 3x3 كله 181,440 state، فـ BFS قدر يلفّه (وسّع 181,439). الـ 4x4 فيه حوالي 10¹³ state، وعدد الـ states لحد عمق d بيكبر exponential، فوصل للـ limit (300,000 node) بدري جدًا. A\* حل نفس البورد بـ 992 node بس.

**س: ليه الـ 7 دول بالذات؟**
كل اتنين بيعلّموا مقارنة: BFS/DFS، Greedy/A\*، A\*/IDA\*، HC/SA. والباقي ليه لأ:
- **UCS**: كل حركة تكلفتها 1، فـ UCS بيوسّع بنفس ترتيب BFS. وهو أصلًا A\* بـ h = 0.
- **DLS / IDS**: IDS هو نسخة IDA\* من غير heuristic (depth بدل f)، وDLS جولة واحدة منه. IDA\* بيوري نفس الفكرة.
- **Bidirectional**: كان هيشتغل (الـ goal معروف والحركات reversible) وبيوفر 2·b^(d/2) بدل b^d، بس سبناه عشان نفضل عند 7، وA\* أصلًا بيوري تقليل كبير في الـ nodes.
- **RBFS / SMA\***: نفس هدف IDA\* (optimal بذاكرة قليلة)، وSMA\* معقد من غير درس جديد.
- **Genetic Algorithm**: مناسب لما الحل يبقى state كامل (زي N-Queens). هنا الحل sequence حركات، والـ crossover بين اتنين بيطلع حاجة ملهاش معنى غالبًا.

**س: ليه thread؟**
لو البحث على الـ main thread الشباك يهنج. الـ worker بيحسب بس ويحط النتيجة في `queue.Queue`، والـ main thread يشوفها كل 50 ms بـ `after()`، لأن Tkinter مش thread-safe فمحدش يلمس الـ widgets غير الـ main thread. وCancel بيعمل set لـ `threading.Event` بيتشيك عند كل node.

**س: الكود متقسم إزاي؟**
`gui → algorithms → core` في اتجاه واحد بس. `core` هو المشكلة (`Puzzle`)، `algorithms` فيه البحث بس، `gui` هو الشباك. في test بيتأكد إن `core` و`algorithms` مبيعملوش import لأي GUI. كل خوارزمية بتنادي `stats.expand(state)` بس، والعد والوقت والـ limits كلها في `base.py`.

## 2. الـ 7 algorithms في جدول

| Algorithm | الفكرة في سطر | Complete? | Optimal? | بيخسر فين |
|---|---|---|---|---|
| BFS | أقرب node الأول (FIFO queue) | آه | آه (كل حركة بـ 1) | الذاكرة والـ nodes، O(b^d) |
| DFS | أعمق node الأول (stack) | آه هنا (visited + graph محدود) | لأ | paths بالآلاف |
| Greedy Best-First (Manhattan) | أقل h | آه هنا (visited) | لأ | الـ path أطول من اللازم |
| A\* (Manhattan) | أقل f = g + h | آه | آه | شايل كل الـ nodes في الذاكرة |
| IDA\* (Manhattan) | DFS بـ limit على f يكبر كل جولة | آه | آه | بيعيد شغل كل جولة |
| Hill Climbing | أحسن جار لو أحسن بجد | لأ | لأ | بيقف عند local optimum |
| Simulated Annealing | جار عشوائي، والأوحش باحتمال exp(−Δ/T) | لأ | لأ | paths طويلة ومفيش ضمان |

## 3. خريطة الكود (لو قال "وريني X")

| X | الملف | الـ function / الثابت |
|---|---|---|
| الـ state والـ goal والحركات | `core/puzzle.py` | `Puzzle.__init__`, `Puzzle.neighbors` |
| الـ solvability | `core/puzzle.py` | `Puzzle.is_solvable` (الشرح في الـ docstring) |
| الـ heuristic | `core/puzzle.py` | `Puzzle.manhattan` (بيستخدم `goal_position`) |
| الـ shuffle | `core/puzzle.py` | `Puzzle.shuffle` (مبيرجعش الحركة اللي قبلها) |
| BFS / DFS | `algorithms/uninformed.py` | `bfs`, `dfs` |
| Greedy / A\* | `algorithms/informed.py` | `greedy`, `astar` (`counter` للـ ties، `best_g` يتخطى الـ entries القديمة) |
| IDA\* | `algorithms/memory_bounded.py` | `idastar` والـ `search` اللي جواها |
| HC / SA | `algorithms/local_search.py` | `hill_climbing`, `simulated_annealing`, `START_TEMPERATURE`, `COOLING`, `MAX_STEPS` |
| الـ limits والعد | `algorithms/base.py` | `MAX_NODES`, `MAX_SECONDS`, `SearchStats.expand`, `LimitReached`, `run_algorithm` |
| بناء الـ path | `algorithms/base.py` | `build_path` (بيمشي على `parents` لورا) |
| الـ registry | `algorithms/__init__.py` | `ALGORITHMS`, `AlgorithmInfo` |
| الـ thread | `gui/app.py` | `start_search`, `search_worker`, `poll_results`, `GIL_SWITCH_INTERVAL` |
| الـ animation | `gui/app.py` | `animate_search`, `animate_solution` (`MAX_ANIMATED_MOVES` في `gui/theme.py`) |
| الـ charts | `gui/charts_view.py` | `ChartsView.show` |
| أرقام التقرير | `scripts/benchmark.py` | `CASES`, `SEED` |

## 4. باقي الأسئلة

**نوع الـ agent والـ environment؟** goal-based problem-solving agent: بيدور على sequence حركات الأول وبعدين ينفذها. الـ environment: fully observable, deterministic, static, discrete, sequential, single-agent.

**الـ state متخزن إزاي؟** tuple فيه N² رقم صف ورا صف، و0 هو الـ blank. tuple مش list عشان يتحط في set وdict.

**الـ shuffle بيضمن إن البورد solvable إزاي؟** بيبدأ من الـ goal ويعمل حركات حقيقية، فأكيد يقدر يرجع. ومبيعكسش الحركة اللي قبلها عشان الحركات متلغيش بعض.

**ليه 300,000 node و15 ثانية؟** من غيرهم BFS أو DFS على بورد كبير يملا الذاكرة والبرنامج يقع. 300,000 أكبر من 181,440 فـ BFS يقدر يحل أي 3x3. الرسالة: "Node limit reached (300,000)" أو "Time limit reached (15 s)".

**ليه DFS الـ path بتاعه طويل كده؟** بيقف عند أول goal يقابله مش الأقرب، وهو ماشي في فرع لآخره.

**IDA\* بيعيد شغل، يبقى كويس ليه؟** كل جولة أكبر بكتير من اللي قبلها، فالجولات القديمة مجموعها جزء صغير. وفي المقابل الذاكرة O(bd) بس.

**ليه A\* وسّع أقل بكتير من BFS؟** الـ heuristic بيوجهه للـ goal. BFS وسّع 181,439 يعني تقريبًا كل الـ states، وA\* وسّع 20,291، أقل بحوالي 9 مرات.

**ليه IDA\* (14,196) وسّع أقل من A\* (20,291) مع إن الاتنين نفس التكلفة؟** أغلب اللي A\* وسّعه كان nodes عندها f = 31 (التكلفة النهائية) قبل ما يوصل للـ goal، أما آخر جولة في IDA\* لقت الـ goal بدري وسط الـ nodes دي. ده بيعتمد على ترتيب الـ ties، مش قاعدة عامة.

**قيم SA جت منين؟** اتجربت على 100 بورد 3x3: T0 = 10 وcooling 0.999 حلّوا 25 بس، وT0 = 1 وcooling 0.99997 حلّوا الـ 100. الكومنت فوق الثوابت في `local_search.py`.

**إزاي تضيف خوارزمية جديدة؟** function واحدة بنفس الشكل `(puzzle, start, stats) -> (path, message)` بتنادي `stats.expand`، وسطر واحد في `ALGORITHMS`. الـ GUI والـ charts بياخدوها لوحدهم.

**ليه `sys.setswitchinterval(0.0005)`؟** الـ default بتاع Python 5 ms، فالـ search thread كان بيخلي الشباك بطيء جدًا في الرسم وقت البحث. لما قللناه الشباك بقى يرد على طول.

**Greedy ليه حل الـ 5x5 بـ 40 والـ optimal 36؟** لأنه مش optimal: بيتبع h بس. بس هو أسرع حاجة على البوردات الكبيرة.

## 5. أفخاخ (متقولش كده)

- "DFS optimal" ← غلط، DFS طلع 40,757 حركة والـ optimal 31.
- "Greedy optimal عشان بيستخدم heuristic" ← غلط، مبيحسبش g، طلع 47 بدل 31.
- "IDA\* مبيستخدمش ذاكرة خالص" ← غلط، O(bd): المسار الحالي وجيران كل state عليه.
- "لو N زوجي يبقى unsolvable" أو "inversions زوجي يبقى solvable دايمًا" ← غلط، في الزوجي لازم تحسب صف الـ blank.
- "BFS فشل عشان في bug" ← غلط، ده الـ node limit المقصود، وده بالظبط اللي بيوري الـ exponential growth.

## 6. لو طلب يشوفه شغال

1. `python main.py`، اختار Board size 4 و Shuffle moves حوالي 30، ودوس Shuffle.
2. اختار BFS ودوس RUN: هيقف بـ "Node limit reached (300,000)" والبورد يبقى أحمر.
3. على نفس البورد اختار A\* (Manhattan) ودوس RUN: يحلها والبورد يخضر، وبعدها "Run all algorithms" يملا الـ charts للسبعة.

لو حصل إن A\* نفسه وصل للـ limit (بورد عشوائي صعب)، ده بيوري نفس الـ exponential growth: قول كده، ودوس Shuffle تاني وكرر. وCancel بيوقف أي بحث في نص الطريق.
