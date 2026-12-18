# COF-C03 读题法（日语版考试）

> 依据：官方 [Study Guide](SnowProCoreStudyGuideC03.pdf) 第 12–13 页的 5 道 C03 样题；日文术语按 Snowflake 日文文档核对（2026-12-10）。
> 用法：从现在起做题都按第一节的 4 步走。考前（12/26）把第一、二、五、八节过一遍。日文术语里最容易看错的做成了背诵卡 JP 组。

## 考试长什么样

| 项目 | 内容 | 依据 |
|---|---|---|
| 题数、时间 | 100 题、115 分钟，约 **70 秒一题** | 日本考生的体验文（官方页面没写） |
| 题型 | 单选、多选（多选会写「2つ選択」之类） | 同上 |
| 题干 | 官方样题 45～85 个英文单词：场景 → 现状 → 要求 / 限制 → 问句（你的题库题干中位数只有 19 词） | 官方样题 |
| 选项 | 常是「功能 + 理由」；同一个功能出现两次，理由不同 | 官方样题 3 |
| 语言 | 你报的是日语版。能不能切换英文原文：只有一篇 2023 年 C02 的体验文说可以，C03 没人提到 → **按不能切准备** | — |

## 一、4 步读题

1. **先读问句**（最后一句，约 5 秒）：问的是方案、原因、参数？选几个？是不是选错的？
2. **圈信号词**（约 20 秒）：只找第二节的几类，其余都是背景
3. **压缩成一句**：对象 + 问题 + 要求 / 限制。例：「COPY 后文件堆在 stage 里 → 加一个选项清理，不改错误处理、不重复加载」
4. **看选项**（约 30 秒）：先只看功能名，用限制条件排除；剩两个再比理由（日文在「〜ため」「〜ので」那半句），**功能和理由都对才选**

一道题超过 2 分钟还定不下来：选最像的，标记，往下走。

## 二、信号词

> 日文是常见说法，真考的措辞可能不一样。考试可以切换成英文，日文没把握时就切换成英文看原文。

| 类型 | 英文 | 日文常见说法 | 作用 |
|---|---|---|---|
| 问句 | Which change should … make? | どの変更を行うべきですか | 找方案 |
| | What explains this behavior? | この動作の理由／説明として正しいもの | 找原理 |
| | Which option should … add? | どのオプションを追加すべきですか | 找参数 |
| | Choose two. | 2つ選択してください | 数答案个数 |
| | NOT / incorrect | 正しくないもの／誤っているもの | 反着选 |
| | BEST / MOST | 最も適切な／最も効率的な | 几个都能用，选最好的 |
| 目标 | priority, requirement, must, needs to | 優先事項、要件、〜する必要がある | 决定方向 |
| | as low / few as possible, minimize, control costs | できるだけ少なく、最小限に、コストを抑える | 省钱方向 |
| | least operational overhead, without manual intervention | 運用負荷が最も少ない、手動の介入なしで | 选自动、托管的功能（serverless、Snowpipe、Task、Dynamic Table） |
| 限制 | without …, only, a single, directly | 〜せずに、〜することなく、1つだけ、〜のみ、直接 | 每个限制排除一个选项 |
| 可以接受 | acceptable, not needed | 許容できる、問題ない、不要 | 这件事不用解决，别被它带偏 |
| 现状 | currently, now takes several minutes, returns no records | 現在、数分かかる、返されない | 要解决的问题 |
| 数字 | available for + 时间, how long … retained, how far back, retention period | 保持期間、最大何か月 | 问的是**保留期**（能查到多久以前的数据），不是有效期 |
| | not showing recent …, real-time, delay | 最新の〜が表示されない、リアルタイム | 问的是**延迟** |

日文读法：
- 问句类型和否定都在**句末**（〜ですか、〜ないもの），一定读到最后几个字
- 日文的修饰语在名词前面：长句先找修饰语最后落到的那个名词，那就是主干
- 片假名念出来就是英文：エコノミー = economy，スピル = spill
- 参数和命令（PURGE、ON_ERROR、EXECUTE AS CALLER、MIN_CLUSTER_COUNT）在日文题里也是英文

## 三、选项的 4 种错法

| 错法 | 样题里的例子 |
|---|---|
| ① 事实对，但不满足题目要求 | 样题 3 A：Standard 确实一排队就加集群，可题目要的是集群越少越好 |
| ② 事实错：张冠李戴；绝对化的词（every、always、only；すべて、常に、必ず、〜のみ）是可疑信号，但要核对 | 样题 3 C：「每条排队的查询都会变慢」，而且题目说了等几秒可以接受 |
| ③ 功能对，理由错 | 样题 3 D：Economy 对，但理由说的是 MIN_CLUSTER_COUNT，和什么时候加集群无关 |
| ④ 根本不属于这个命令或对象 | 样题 5 A：AUTO_INGEST 是 pipe 的参数，不是 COPY 的选项 |

## 四、5 道官方样题拆解

| # | 问句 | 信号词 | 压缩成一句 | 排除 | 答案 |
|---|---|---|---|---|---|
| 1 | Which change should … make? | succeeds **because** 默认用 owner 的权限；should **fail** for any caller without SELECT | 默认 owner 权限 → 要让没权限的调用者失败 | A 给角色授 SELECT：过程还是用 owner 权限跑，没权限的人照样成功；C 转 ownership：还是 owner 权限；D secure view 只限制看到什么，不会让调用失败 | B EXECUTE AS CALLER |
| 2 | What explains this behavior? | clone、unconsumed、returns no records | 克隆后，stream 里原来没消费的记录查不到 | A stream 会被克隆；B 两个 stream 不共用 offset；D 有新 DML 后看到的也只是新变更 | C 克隆里的 stream 读不到原来没消费的记录 |
| 3 | Which scaling policy …? | acceptable（等几秒可以）；priority … as low as possible | 可以排一点队，集群越少越好 | A、C 是 Standard，方向错（C 的事实也错）；D 理由错 | B Economy |
| 4 | Which change reduces the time …? | all rows must be removed；DELETE takes several minutes；retention = 0、Time Travel not needed | 每晚清空整张表，DELETE 太慢 | B DROP + CREATE：表上的权限、约束要重建；C clustering key 帮不了删全表；D 分批删还是 DELETE | A TRUNCATE TABLE |
| 5 | Which option should … add? | a single option；without changing error handling；without … reloaded | COPY 后文件堆积，加一个选项清理 | A AUTO_INGEST 是 pipe 的参数；B ON_ERROR 会改错误处理；C FORCE 会重复加载 | D PURGE = TRUE |

样题 4 的「retention = 0、不需要 Time Travel」是在帮你打消顾虑，不是陷阱。

## 五、日文术语对照

> 依据 Snowflake 日文文档（docs.snowflake.com/ja，2026-12-10 核对）。真考的翻译不一定和文档一字不差，但大概率沿用。文档里同一个词有几种写法的，都列出来了。

### ⚠️ 最容易看错的

| 日文 | 是什么 | 注意 |
|---|---|---|
| **仮テーブル** | **Temporary**（会话结束就删） | 和中文「临时表」的直觉相反 |
| **一時テーブル** | **Transient**（一直存在，没有 Fail-safe） | 不是 temporary |
| 永続テーブル | Permanent | |
| クラスタリング | 一般指数据聚类（クラスタリングキー、自動クラスタリング）；但多集群仓库页面也拿它指**仓库集群**（例：最大クラスタリング数） | 看一起出现的词：ウェアハウス、スケーリングポリシー、同時実行性 → 集群；マイクロパーティション、プルーニング → 聚类 |
| 標準 | Standard 扩展策略（「標準（デフォルト）」）；也可能指 Standard 版（版本功能表的列头）、普通仓库（標準ウェアハウス） | 看上下文 |
| 自動中断／自動サスペンド／自動一時停止 | 三种写法都是 auto-suspend | auto-resume = 自動再開 |
| 通知と一時停止／通知と即時一時停止 | Resource monitor 的 SUSPEND／SUSPEND_IMMEDIATE | |
| **複製** | **Replication**（複製グループ = replication group） | 不是克隆（クローン），也不是 COPY |
| **リスト** | **Listing**（プライベートリスト = private listing） | 不是「列表」 |
| ファイルロードメタデータ | load metadata（64 天，防止重复加载） | ロード履歴 = load history，另一个东西 |
| 変更追跡 | change tracking | 変更データキャプチャ（CDC）是另一个概念 |
| 古くなる／陳腐化 | stream 变 stale | |
| 半構造化／非構造化 | semi-structured／unstructured | 字形很像 |
| ターゲットラグ | Dynamic Table 的 target lag | ターゲット補完間隔是 serverless task 的参数 |
| 権限 | privilege，也用在 owner's rights（所有者権限） | 偶尔写成 特権 |
| 暗号化キーのローテーション／定期的なキー更新 | key rotation／periodic rekeying（rekeying 要 Enterprise） | キーペアローテーション是用户 key-pair 的轮换 |
| 予算（Budgets）／クレジットクォータ | Budget／Resource monitor 的 credit 配额 | |

### D1 架构、表、视图

| 英文 | 日文文档写法 |
|---|---|
| Cloud Services layer | クラウドサービス（レイヤー） |
| virtual warehouse | 仮想ウェアハウス |
| storage layer | データベースストレージ |
| micro-partition | マイクロパーティション |
| pruning | プルーニング（クエリプルーニング） |
| data clustering／clustering depth | データクラスタリング／クラスタリングの深さ |
| external table | 外部テーブル |
| Apache Iceberg table／external volume | Apache Iceberg™ テーブル／外部ボリューム |
| standard view | ビュー（也写 非マテリアライズドビュー、非実体化ビュー） |
| secure view／materialized view | セキュアビュー／マテリアライズドビュー |
| editions | Standard Edition、Enterprise Edition 等保留英文（功能表列头写「標準」） |
| account identifier／account locator | アカウント識別子／アカウントロケーター |
| UDF／stored procedure | ユーザー定義関数／ストアドプロシージャ |
| owner's rights／caller's rights | 所有者権限／呼び出し元権限（也写 所有者の権利、呼び出し側の権利） |
| sequence | シーケンス |

### D2 安全、治理、成本

| 英文 | 日文文档写法 |
|---|---|
| RBAC／DAC | ロールベースのアクセス制御／任意アクセス制御 |
| privilege／ownership | 権限／所有権（权限关键字写 OWNERSHIP 権限） |
| role hierarchy／system-defined roles | ロール階層／システム定義のロール |
| secondary roles | セカンダリロール（也写 二次的ロール） |
| future grants | 将来の付与 |
| managed access schema | 管理アクセススキーマ |
| database role | データベースロール |
| network policy／network rule | ネットワークポリシー／ネットワークルール |
| MFA／SSO | 多要素認証／シングルサインオン（フェデレーション認証） |
| key-pair authentication | キーペア認証 |
| authentication policy | 認証ポリシー |
| masking policy／column-level security | マスキングポリシー／列レベルのセキュリティ |
| row access policy | 行アクセスポリシー |
| object tagging | オブジェクトタグ（オブジェクトのタグ付け） |
| sensitive data classification | 機密データの分類 |
| access history／data lineage | アクセス履歴／データ系統 |
| Trust Center | トラストセンター |
| Tri-Secret Secure | 保留英文 |
| end-to-end encryption | エンドツーエンド暗号化 |
| resource monitor／credit quota | リソースモニター／クレジットクォータ |
| Budgets | Budgets（正文写 予算） |
| Cloud Services 10% 规则 | クラウドサービスの10%調整 |

### D3 加载、管道

| 英文 | 日文文档写法 |
|---|---|
| stage（internal／external） | ステージ（内部ステージ／外部ステージ） |
| user／table／named stage | ユーザーステージ／テーブルステージ／名前付きステージ |
| storage integration | ストレージ統合 |
| file format | ファイル形式（名前付きファイル形式） |
| bulk loading／continuous loading | 一括ロード／連続ロード（継続的データロード） |
| Snowpipe／Snowpipe Streaming | 保留英文 |
| unloading | アンロード |
| directory table | ディレクトリテーブル |
| copy options | コピーオプション；ON_ERROR、PURGE、FORCE、VALIDATION_MODE 都保留英文 |
| VARIANT | 保留英文 |
| stream／offset | ストリーム／オフセット |
| unconsumed change records | 未消費の変更記録 |
| task／serverless task／task graph | タスク／サーバーレスタスク／タスクグラフ |
| dynamic table | 動的テーブル |
| incremental／full refresh | インクリメンタルリフレッシュ（増分リフレッシュ）／フルリフレッシュモード |

### D4 性能

| 英文 | 日文文档写法 |
|---|---|
| multi-cluster warehouse | マルチクラスターウェアハウス |
| scaling policy：Standard／Economy | スケーリングポリシー：標準（デフォルト）／エコノミー |
| Maximized／Auto-scale mode | 最大化／自動スケール |
| scale up／scale out | スケールアップ／スケールアウト |
| concurrency／queuing | 同時実行性／キューイング（キューに入れられた） |
| Query Acceleration Service | 保留英文（QAS） |
| Snowpark-optimized warehouse | Snowpark用に最適化されたウェアハウス |
| Query Profile／query history | クエリプロファイル／クエリ履歴 |
| spilling | スピル（说明文字写「流出」；界面标签 Bytes spilled to … 保留英文） |
| exploding joins | 「爆発」結合 |
| inefficient pruning | 非効率なプルーニング |
| query insights | クエリインサイト |
| result cache | 保存済みのクエリ結果（永続的なクエリ結果） |
| warehouse cache | ウェアハウスキャッシュ |
| clustering key／Automatic Clustering／reclustering | クラスタリングキー／自動クラスタリング／再クラスタリング |
| Search Optimization Service | 検索最適化サービス |
| point lookup／search access path | ポイントルックアップクエリ（也写 ポイント検索クエリ）／検索アクセスパス |
| high cardinality | カーディナリティが高い |
| estimating distinct values | 異なる値の数の推定（HyperLogLog 保留英文） |
| window functions／aggregate functions | ウィンドウ関数／集計関数 |

### D5 保护、共享

| 英文 | 日文文档写法 |
|---|---|
| Time Travel／Fail-safe／UNDROP | 保留英文 |
| data retention period | データ保持期間 |
| zero-copy cloning | ゼロコピークローン（ゼロコピークローニング） |
| replication／replication group | 複製／複製グループ |
| failover／failback／failover group | フェールオーバー／フェールバック／フェールオーバーグループ |
| client redirect | クライアントリダイレクト |
| primary／secondary database | プライマリデータベース／セカンダリデータベース |
| Secure Data Sharing | 保留英文 |
| share／provider／consumer | 共有／プロバイダー／コンシューマー |
| reader account | リーダーアカウント |
| listing／private listing | リスト／プライベートリスト |
| Snowflake Marketplace／Data Clean Rooms／Native App | 保留英文 |
| data exchange | データ交換 |
| continuous data protection | 継続的データ保護（CDP） |
| storage costs | ストレージコスト |

没查到固定译法的（按英文或片假名理解）：natural clustering、UDTF、auto-ingest、FLATTEN、sampling、metadata cache、query attribution。

## 六、时间分配

- 约 70 秒一题。第一遍全部做完，没把握的标记；最后留 15 分钟回看标记的题
- 回看时只改有明确理由的答案（比如发现漏看了限制条件），凭感觉别改

## 七、平时怎么练

- 题库和小测试的题虽然短，也照 4 步走，练成习惯
- 对答案时先分清两种错：不会（知识），还是读漏了条件（读题）。读漏的在答案文件里标〔读题〕，看看自己最常漏哪类信号词
- Udemy 模拟题按 70 秒一题计时
- 日文术语：翻背诵卡 JP 组；做日文题碰到不认识的片假名，查第五节

## 八、我的读题毛病

> 每道标〔读题〕的题都在这里记一行，看反复出现的是哪种毛病。

### 毛病：抓到熟悉的名词就当成被问的对象，没看它的修饰语

| 日期 | 题 | 我读成 | 题目实际问 | 漏看的地方 |
|---|---|---|---|---|
| 12-18 | [S4 小测试 Q7](小测试.md#L257)（ACCOUNT_USAGE） | view 的有效期 | view **里的数据**最多能查到多久以前（保留期，答案是 12 个月） | 被问的是 *data in these views*，不是 *views*；*available for + 时间* 就是保留期 |
| 12-18 | [S5 小测试 Q7](小测试.md#L461)（调整仓库尺寸） | 排队中的查询会怎样 | **正在执行的**查询会怎样（不受影响） | 名词前的修饰语 *existing* |

两次是同一个毛病：眼睛先抓到熟悉的名词（views、queries），就按这个词去理解，没看清修饰语到底把它限定成了什么。

### 对策（做第一步「先读问句」时加上）

1. **把真正被问的名词连同修饰语一起圈出来**
   - 英文的 *A in / of B*：被问的是 **A**。*data in these views* 问的是 data
   - 名词前的限定词要圈：existing、queued、new、dropped、current、recent，这些词往往就是考点
   - 日文修饰语在前，被问的是最后落到的那个名词：「これらのビューの**データ**」问的是データ（这句是我自己翻的示例，不是真题措辞）
2. **用知识核对**：自己理解的问题在 Snowflake 里有没有对应的概念？没有就是读错了（Snowflake 的 view 根本没有有效期），回去重读问句
3. **用选项反推**：选项全是同一种单位的数字（月、天、小时），问的就是某个数字。回想这个对象有哪些数字：保留期、延迟、上限。例如 ACCOUNT_USAGE 保留 1 年、Information Schema 保留 7 天～6 个月
