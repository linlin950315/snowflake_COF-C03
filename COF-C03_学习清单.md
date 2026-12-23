# COF-C03 (SnowPro Core) 官方文档学习清单

## 各单元题目占比（题库共 116 题）

统计口径：主要标签和次要标签都算，同一题里同一单元只算一次。19 题涉及多个单元，所以单元出现次数合计 135。

| 单元 | 涉及题数 | 占 116 题比例 | 占 135 次总数比例 |
|---|---|---|---|
| S2 | 34 | 29.3% | 25.2% |
| S6 | 21 | 18.1% | 15.6% |
| S9 | 20 | 17.2% | 14.8% |
| S4 | 19 | 16.4% | 14.1% |
| S7 | 17 | 14.7% | 12.6% |
| S5 | 14 | 12.1% | 10.4% |
| S3 | 6 | 5.2% | 4.4% |
| S8 | 4 | 3.4% | 3.0% |

- 第三列因为有跨单元的题，加起来超过 100%，看"这个单元的知识点会涉及多少题"。
- 第四列加起来是 100%，看"各单元的相对权重"。

---

按 Udemy 课程章节划分。⭐⭐⭐ 必读 / ⭐⭐ 重点 / ⭐ 补充

> 各章末尾的「本章题目」表来自题目索引（还需 = 做题前要先学的其他章节）。

> 注：部分链接（Row Access、Query Profile、Semi-structured、UDF 等）非 Guides 首页直链，如打不开请在 docs.snowflake.com 搜索标题。

---

## セクション2: Snowflake AI Data Cloud Features and Architecture

按课程每一讲对应官方文档。

### 架构 Architecture（6～10 讲）

**架构笔记（三层结构）**

Snowflake 从高到低分三层：

- **Cloud Services Layer（服务层）**：最上层。认证与访问控制、**元数据管理** Metadata management（含 `SNOWFLAKE` 库、Information Schema）、**查询解析与优化** Query parsing and optimization、基础设施管理
- **Query Processing Layer（查询处理层 / 虚拟仓库 virtual warehouse）**：中间层，负责计算与查询执行。特点：可动态（dynamically）resize；各虚拟仓库 virtual warehouse 相互隔离，互不影响；每个仓库可单独配置大小；支持自动挂起（auto-suspend）与自动恢复（auto-resume）
  - 仓库在 session 里提供 CPU、内存、临时存储（CPU, memory, and temporary storage），用来执行：SELECT 查询；DML（INSERT / UPDATE / DELETE）；加载数据（`COPY INTO <table>`）；卸载数据（`COPY INTO <location>`）
- **Storage Layer（存储层）**：最下层，存数据本身；列式压缩；结构化、半结构化、非结构化都能存；怎么存由 Snowflake 自动处理，用户不用管
  - ⚠️ 元数据描述 Storage 里的数据，但归 **Cloud Services** 管

- [x] **6. What is Snowflake? ／ 7. Multi-cluster Shared Data Architecture ／ 10. Services Layer Overview**
- ⭐⭐⭐ [Key Concepts & Architecture](https://docs.snowflake.com/en/user-guide/intro-key-concepts) — 三层架构、存算分离、shared-disk + shared-nothing
- ⭐⭐ [Supported Cloud Platforms](https://docs.snowflake.com/en/user-guide/intro-cloud-platforms) — AWS / Azure / GCP
- ⭐ [Supported Regions](https://docs.snowflake.com/en/user-guide/intro-regions)
- 📝 [Q2](题库.md#q2) Cloud Services 层职责　❌ **小测试第 3 题**错选 Secure socket（它不是 Cloud Services 的职责；漏了元数据管理）

- [x] **8. Storage Layer Overview**
- ⭐⭐⭐ [Micro-partitions & Data Clustering](https://docs.snowflake.com/en/user-guide/tables-clustering-micropartitions) — 列式存储、微分区 50～500MB（未压缩）
  - 微分区 micro-partitions 由 Snowflake 自动划分（derived automatically），用户不能定义，也不能改大小
  - 不可变（immutable）：写好后不再修改。INSERT / UPDATE / DELETE 都是写新的微分区，只重写受影响的那几个；旧的留给 Time Travel 和 Fail-safe。速记：**只换不改**
- 📝 [Q91](题库.md#q91) 微分区元数据（还需 S6-75 Clustering）

- [x] **9. Query Processing Layer Overview**
- ⭐⭐⭐ [Overview of Warehouses](https://docs.snowflake.com/en/user-guide/warehouses-overview) — 虚拟仓库 virtual warehouse 就是计算层（セクション5 会细讲）
- 📝 [Q13](题库.md#q13) Query Processing 层特征　❌ **小测试第 2 题**错选「每天 10% 免费」（是 Cloud Services 的计费规则，不是计算层的特征；漏了「动态调大小」）

### 版本与对象模型 Snowflake Editions / Databases, Tables & Views（11～17 讲）
- [x] **11. Snowflake Editions**

**版本笔记**

- **Standard**：1 天 Time Travel
- **Enterprise**：90 天 Time Travel；多集群仓库 multi-cluster warehouse
- **Business Critical**：适用银行、医疗等行业（HIPAA / PCI DSS 合规）；更强的加密与敏感数据保护
- **VPS（Virtual Private Snowflake）**：最高级版，适用政府和金融机构；完全独立环境，元数据不在 Cloud Services 层与其他客户共享

- ⭐⭐⭐ [Snowflake Editions](https://docs.snowflake.com/en/user-guide/intro-editions) — 哪个功能从哪个版本开始有（如多集群仓库 multi-cluster warehouse、90 天 Time Travel 需 Enterprise）
- 📝 [Q4](题库.md#q4) 90天 Time Travel 所需版本（还需 S9-105）

- [x] **12. Snowflake Object Model**
- ⭐⭐ [Databases, Tables & Views](https://docs.snowflake.com/en/guides-overview-db) — Organization → Account → Database → Schema → 对象
- ⭐ [Securable Objects](https://docs.snowflake.com/en/user-guide/security-access-control-overview#securable-objects) — 对象层级图

- [x] **13. Organizations, Accounts, Databases & Schemas**
- ⭐⭐ [Organizations](https://docs.snowflake.com/en/user-guide/organizations) — ORGADMIN
- ⭐⭐ [Account identifiers](https://docs.snowflake.com/en/user-guide/admin-account-identifier) — orgname-accountname / account locator
- 📝 [Q103](题库.md#q103) 业务隔离：多账号 ⚠️

- [x] **14. Table Types**

**表类型笔记**

`SHOW TABLES` 结果中有 `kind` 列，显示表的类型：

| kind 值 | 类型 | Time Travel | Fail-safe |
|---|---|---|---|
| `TABLE` | Permanent（永久表） | Standard 0～1 天；Enterprise 起 0～90 天 | 7 天 |
| `TRANSIENT` | Transient（跨会话临时表） | 0～1 天（默认 1） | 无 |
| `TEMPORARY` | Temporary（仅当前会话） | 0～1 天（默认 1） | 无 |

注意：Permanent 的 kind 值是 `TABLE` 而不是 `PERMANENT`。原因是 Permanent 是 Snowflake 最初唯一的表类型，就叫"TABLE"；Transient / Temporary 是后来加的特殊变体，才有了自己的名字。`CREATE TABLE` 不写修饰词默认就是 Permanent，`kind` 列也同理显示 `TABLE`。

- ⭐⭐⭐ [Temporary and Transient Tables](https://docs.snowflake.com/en/user-guide/tables-temp-transient) — Permanent / Transient / Temporary 对比
- ⭐⭐ [External Tables](https://docs.snowflake.com/en/user-guide/tables-external-intro)
- 📝 [Q6](题库.md#q6) 外部表的存储方式　❌ **小测试第 5 题**错选「用内部 transient 表引用」（数据留在外部 stage，Snowflake 只存文件级元数据，不建内部表）
- 📝 [Q19](题库.md#q19) Transient 表降低 CDP 存储成本（还需 S9-105）

- [x] **15. View Types**
- ⭐⭐⭐ [Overview of Views](https://docs.snowflake.com/en/user-guide/views-introduction) — 普通 / Secure / Materialized
- ⭐⭐ [Secure Views](https://docs.snowflake.com/en/user-guide/views-secure)
- ⭐⭐ [Materialized Views](https://docs.snowflake.com/en/user-guide/views-materialized) — 需 Enterprise、单表、后台维护有费用

- [x] **16. Update: Worksheets vs. Workspaces**
- ⭐⭐ [Snowsight](https://docs.snowflake.com/en/user-guide/ui-snowsight)
- ⭐ [Worksheets](https://docs.snowflake.com/en/user-guide/ui-snowsight-worksheets)
- ⭐ [Workspaces](https://docs.snowflake.com/en/user-guide/ui-snowsight/workspaces)
- 📝 [Q7](题库.md#q7) 可写入 Git 仓库的功能（还需 S2-29）

- [x] **17. Databases, Schemas, Tables & Views - Hands-on**
- ⭐⭐ [String & binary data types](https://docs.snowflake.com/en/sql-reference/data-types-text) — CHAR / CHARACTER / STRING / TEXT 都只是 VARCHAR 的同义词，显示时统一为 VARCHAR（Q18 考点）
- 📝 [Q18](题库.md#q18) CHARACTER 显示为 VARCHAR

### C03 新增：Apache Iceberg Tables / Parameters（18～20 讲）
- [x] **18. Open Table Formats & Apache Iceberg Table Type**

**Iceberg 笔记**

- Snowflake Open Catalog 是 Apache Iceberg™ 表的目录（Catalog）实现，基于 Iceberg REST Catalog 规范，使 Spark / Trino 等其他引擎也能通过统一接口访问 Iceberg 表
- Iceberg 支持的功能：
  - **ACID transactions**（原子性、一致性、隔离性、持久性）事务
  - **Schema evolution**（模式演化）
  - **Hidden partitioning**（隐藏分区）
  - **Table snapshots**（表格快照）

- ⭐⭐⭐ [Apache Iceberg Tables](https://docs.snowflake.com/en/user-guide/tables-iceberg) — External Volume、Snowflake 管理 vs 外部 Catalog
- ⭐ [Snowflake Open Catalog](https://docs.snowflake.com/en/user-guide/opencatalog/overview)
- 📝 [Q8](题库.md#q8) Iceberg 表（湖仓/ACID/Schema 演进）
- 📝 [Q12](题库.md#q12) Open Catalog 与 Iceberg

- [x] **19. Parameters ／ 20. Parameters Hands-on**
- ⭐⭐⭐ [Parameters](https://docs.snowflake.com/en/sql-reference/parameters) — Account / Session / Object 三类，可在不同层级设置并逐级覆盖：Session 参数 Account → User → Session（后者覆盖前者）；Object 参数 Account → 对象（database / schema / table 等，下层对象覆盖上层）。Object 并不排在 Session 之后
- ⭐ [SHOW PARAMETERS](https://docs.snowflake.com/en/sql-reference/sql/show-parameters)
- 📝 [Q16](题库.md#q16) DATA_RETENTION 参数层级继承（还需 S9-105）

### 函数与过程 User-defined Functions & Stored Procedures（21～24 讲）
- [x] **21. User Defined Functions (UDFs)**
- ⭐⭐⭐ [UDF Overview](https://docs.snowflake.com/en/developer-guide/udf/udf-overview) — 用来做内置函数（system-defined functions）做不到的操作，调用方式和内置函数一样
  - Handler 语言：SQL、JavaScript、Python、Java、Scala
  - **UDF（标量函数 scalar function）**：每个输入行返回一行，结果是单个值
  - **UDTF（user-defined table function，表函数）**：每个输入行返回一个表格结果（tabular value）；在 FROM 子句里用 `TABLE(...)` 调用；Scala 不支持
  - **UDAF（user-defined aggregate function，聚合函数）**：对多行做计算（sum、average、counting 等），只有 Python 支持
  - UDF 里的 SQL 只能做查询，不能执行 DML / DDL（这些要用存储过程，见 22 讲）
- ⭐⭐⭐ [SQL UDF 介绍](https://docs.snowflake.com/en/developer-guide/udf/sql/udf-sql-introduction) — SQL UDF 引用（reference）的 schema 对象：表（table）、视图（view）、其他函数（other function）
- 📝 [Q67](题库.md#q67) UDF 可引用的对象（还需 S2-15）　❌ **小测试第 10 题**错选外部表（文档举例写的是 table、view、other function，没说外部表不行；题库按原词选 View）

- [ ] **22. Stored Procedures**
- ⭐⭐⭐ [Stored Procedures Overview](https://docs.snowflake.com/en/developer-guide/stored-procedure/stored-procedures-overview) — 与 UDF 的区别、owner's rights / caller's rights

- [ ] **23. UDFs, External Functions & Stored Procedures - Hands-on**（实操；External Functions 不在考试说明里，UDF 和存储过程看 21、22 讲文档）

- [ ] **24. Sequences**
- ⭐⭐ [Using Sequences](https://docs.snowflake.com/en/user-guide/querying-sequences) — 不保证无间隙

### 管道 Streams, Tasks & Dynamic Tables（25～26 讲）
- [x] **25. Tasks & Streams**
- ⭐⭐⭐ [Streams](https://docs.snowflake.com/en/user-guide/streams-intro) — Standard / Append-only / Insert-only
  - 常见搭配：Stream 加 Task，做定时增量处理
  - Standard Stream 用来记录对表的增删改
  - Append-only：可建在标准表、(dynamic table、Snowflake 管理的 Iceberg 表、视图上)只记录新增行
  - 地理空间数据（geospatial）：Standard stream 取不到变更数据，建议用 append-only stream
  - Insert-only：只记录新增。**只**用在 external tables 和 externally managed Iceberg tables 上：这两种表建 stream 必须用 insert-only，其他对象不支持 insert-only
- ⭐⭐⭐ [Tasks](https://docs.snowflake.com/en/user-guide/tasks-intro) — 定时、DAG、serverless 任务
- 📝 [Q55](题库.md#q55) Stream 特性/失效　❌ **小测试第 11 题**错选「能给 views、external tables、external stages 建 stream」（stage 本身不能建 stream，只能跟踪它的 directory table）。正确答案：删表会让 stream 失效。另外：一张表可以建多个 stream；改名不会失效
- 📝 [Q56](题库.md#q56) Insert-only Stream（还需 S2-14）　❌ **小测试第 12 题**错选 Transient（insert-only 只用于外部表和外部管理的 Iceberg 表）
- 📝 [Q60](题库.md#q60) Stream + Task 定时处理变更
  - 笔记：Task 通常再加 `WHEN SYSTEM$STREAM_HAS_DATA('stream_name')`，没有新变更时就跳过执行，省 credits。
- 📝 [Q85](题库.md#q85) SCD Type 2：Stream + Task + MERGE（还需 S8）

- [x] **26. Dynamic Tables（动态表） - Hands-on**
- ⭐⭐⭐ [Dynamic Tables](https://docs.snowflake.com/en/user-guide/dynamic-tables/overview) — target lag、与 Streams+Tasks 对比
- ⭐⭐⭐ [Refresh modes](https://docs.snowflake.com/en/user-guide/dynamic-tables/refresh-modes) — 全量 vs 增量刷新
  - 笔记：创建时的几个关键参数
    - `TARGET_LAG`：数据允许落后源表的最大时长（如 `'1 minute'`、`'1 hour'`），或 `DOWNSTREAM`（由下游依赖它的 DT 的 lag 决定刷新节奏）。
    - `REFRESH_MODE`（官网新增的 ADAPTIVE、CUSTOM_INCREMENTAL 2026-07 才 GA，不考）：
      - `AUTO`（默认）：创建时 Snowflake 评估一次，选定 INCREMENTAL 或 FULL，之后锁定不再变化；不支持增量的查询会选 FULL。
      - `INCREMENTAL`：只处理源表变更的部分，**更高效（more efficient）**；查询不支持增量时创建报错。
      - `FULL`：每次刷新都重新计算整个查询结果。
    - `INITIALIZE`：首次刷新何时发生。
      - `ON_CREATE`（默认）：CREATE 语句会**阻塞**，直到初次刷新完成，建好即有数据。
      - `ON_SCHEDULE`：CREATE 立即返回，表**保持为空**，直到按调度完成第一次刷新。
- 📝 [Q62](题库.md#q62) Dynamic Table 全量刷新原因　❌ **小测试第 14 题**错选 DISTINCT（DISTINCT、GROUP BY、UNION ALL 都支持增量；普通 LATERAL JOIN 不支持 → 全量）
- 📝 [Q112](题库.md#q112) Dynamic Table　❌ **小测试第 15 题**单选题选了 stream + transient 两个（Stream 只记变更，不是结果表；transient 只是没有 Fail-safe 的普通表，不自动刷新。从两张表汇总 + 不管依赖 = Dynamic Table）

### 工具与连接 Connecting to Snowflake（27～30 讲）
- [x] **27. SnowSQL - Hands-on**
- ⭐⭐ [SnowSQL](https://docs.snowflake.com/en/user-guide/snowsql)
- ⭐ [Snowflake CLI](https://docs.snowflake.com/en/developer-guide/snowflake-cli/index) — 新一代命令行工具；可安装在 Linux / macOS / Windows
- 📝 [Q1](题库.md#q1) Snowflake CLI vs SnowSQL
  - **SnowSQL**：传统 SQL 客户端，侧重**执行操作**；Q9 用途是**加载和卸载数据**；典型用途：跑 SQL、批量脚本、PUT/GET、COPY 数据加载和卸载；状态：逐步被取代（补充）
  - **Snowflake CLI（`snow`）**：新一代开发者工具，侧重**管理和部署应用**；Q1 主要用于**管理工作负载和应用**；典型用途：开发和部署 Native Apps、Streamlit、Snowpark、Notebook 等，也可以跑 SQL；状态：官方主推的新工具
- 📝 [Q3](题库.md#q3) Snowflake CLI 变量模板语法 ⚠️　❌ **小测试第 17 题**没答（语法只有 STANDARD / LEGACY / JINJA 三种；NONE、ALL 是开关，先排除）
- 📝 [Q9](题库.md#q9) SnowSQL 用途　❌ **小测试第 18 题**错选「监控数据转换」（SnowSQL 是命令行 SQL 客户端：跑 SQL、PUT / GET、加载和卸载数据）
- 📝 [Q17](题库.md#q17) CLI 连接配置优先级（环境变量 > config.toml）　❌ **小测试第 19 题**错选「SYSADMIN 是默认角色，不能被覆盖」（默认角色可以被连接配置覆盖；返回 SYSADMIN 是因为环境变量 SNOWFLAKE_ROLE 盖过了 config.toml）
  - 优先级从高到低：**命令行参数 command-line arguments（如 `--role`）> 环境变量 environment variables（如 `SNOWFLAKE_ROLE`）> config.toml**

- [x] **28. IDE Integrations - Visual Studio Code**
- ⭐ [Snowflake Extension for VS Code](https://docs.snowflake.com/en/user-guide/vscode-ext)
  - `connections.toml` 文件：add and modify connection definitions（添加和修改连接定义）
  - 别和 Snowflake CLI 的 `config.toml` 混
- 📝 [Q107](题库.md#q107) VS Code 扩展配置文件　❌ **小测试第 20 题**错选 connections.config（没有这个文件；是 `connections.toml`）

- [ ] **29. Connectors, Drivers & Partnered Tools**
- ⭐⭐⭐ [Applications & tools for connecting](https://docs.snowflake.com/en/guides-overview-connecting)
- ⭐⭐ [Drivers](https://docs.snowflake.com/en/developer-guide/drivers) — JDBC / ODBC / Python / Node.js / Go / .NET
- ⭐ [Snowflake Ecosystem（合作伙伴工具）](https://docs.snowflake.com/en/user-guide/ecosystem)
- ⭐ [Developer](https://docs.snowflake.com/en/developer) — Snowpark、Streamlit、Native Apps
- 📝 [Q44](题库.md#q44) Git 集成需要的对象 ⚠️（还需 S4）　❌ **小测试第 21 题**错选 storage integration（那是外部 stage 连云存储用的，和 Git 无关；按文档 = secret + API integration）

- [ ] **30. Snowflake Scripting**（考试说明里没有，可跳过）

### 计费 Cost & Billing（31 讲）
- [x] **31. Billing Overview**
- ⭐⭐⭐ [Understanding Overall Cost](https://docs.snowflake.com/en/user-guide/cost-understanding-overall) — 计算 / 存储 / 数据传输；Cloud Services 超过当日计算 10% 才收费
- ⭐⭐ [Cost & Billing](https://docs.snowflake.com/en/guides-overview-cost)
- 📝 [Q37](题库.md#q37) Budgets（还需 S5）
- 📝 [Q38](题库.md#q38) Budget vs Resource Monitor（还需 S5）　❌ **小测试第 23 题**错选「Budget 看历史、resource monitor 做预测」，说反了（能预测的是 Budget，resource monitor 只按已用 credit 的百分比触发；正确答案：Budget 能按 tag 分组，也能管 Snowpipe 等 serverless）

## セクション3: Snowflake AI Data Cloud Features and Architecture (AI Features)

按课程每一讲对应官方文档（32～37 讲）。


### 📌 一句话定义速记（依据官方文档，2026-11 核对）

| 功能 | 一句话定义 | 文档里的关键事实 / 注意 |
|---|---|---|
| **Snowpark** | 在 Snowflake 内大规模查询和处理数据的库（DataFrame API） | 支持 **Java、Python、Scala** 三种语言；计算全在 Snowflake 内完成，无需另建集群 cluster；惰性执行，调用 `collect()` 等 action 时才发送 SQL |
| **Snowflake Notebooks** | Snowsight 里统一的开发界面，单元格式环境，可写 Python、SQL、Markdown | 单元格类型：SQL / Python / Markdown；SQL 和 Snowpark 查询始终在 warehouse 上运行；新一代 Notebooks in Workspaces 2026-02 才 GA，不考 |
| **Streamlit in Snowflake** | 帮开发者在 Snowflake 上安全地构建、部署、分享 Streamlit 应用 | Streamlit 本身是开源 Python 库；底层计算和存储由 Snowflake 管理；代码存在 Snowflake 对象里，用 RBAC 控制访问 |
| **Cortex AI Functions (AISQL)** | 用 SQL（也可用 Python）直接调用 LLM，对文本和图片做非结构化分析 | 需要 `SNOWFLAKE.CORTEX_USER` 数据库角色；为吞吐量优化，适合批处理；旧的 `SNOWFLAKE.CORTEX.*` 函数是旧名 |
| **Document AI / Cortex AI Functions: Documents** | 以 Cortex AI 函数形式提供的文档智能：解析文档、提取结构化信息、分类文档 | 核心函数：`AI_PARSE_DOCUMENT`（解析，保留版面）、`AI_EXTRACT`（按 schema 提取）、`AI_CLASSIFY`（分类）；原 Document AI 链接现在指向这一页 |
| **ML Functions** | 用机器学习给数据提供自动预测和洞察，无需 ML 专业知识 | 文档列出四个：**Forecasting**（预测时间序列未来值）、**Anomaly Detection**（标出异常值）、**Classification**（把行分到两个或多个类别）、**Top Insights**（找出对指标有意外影响的维度和值）；训练出的模型实例会产生存储费用 |
| **Cortex Search** | 对 Snowflake 数据做低延迟、高质量的"模糊"搜索 | 混合搜索：向量搜索 + 关键词搜索 + 语义重排；用 `CREATE CORTEX SEARCH SERVICE` 创建；常用于 RAG |
| **Cortex Analyst** | 全托管的 LLM 功能，让业务人员用自然语言问结构化数据 | 把自然语言问题转成 SQL，在你自己的 warehouse 上执行；以 REST API 提供；依赖 Semantic View（旧的 YAML 语义模型仍兼容）；⚠️ 文档顶部建议迁移到 Cortex Agents |

**一句话区分（对应 Q14 / Q101 / Q102）：**
- 想**写代码**处理数据 → Snowpark
- 想**做界面** → Streamlit
- 想用现成的 **SQL 函数做预测/异常检测** → ML Functions
- 想**调大模型处理文本/图片** → Cortex AI Functions
- 想**搜非结构化文本** → Cortex Search
- 想用**自然语言查结构化表** → Cortex Analyst

> 说明：Analyst、Notebooks 的文档都带有迁移或弃用提示，但考试题库可能仍按旧名称出题，答题时按题目给出的名称作答。

### 总览
- ⭐⭐⭐ [Snowflake AI & ML](https://docs.snowflake.com/en/guides-overview-ai-features) — Cortex AI Functions、Cortex Search、Cortex Analyst、Document AI、ML Functions

### Snowpark 与 Notebooks（32～34 讲）
- [x] **32. Introduction to Snowpark**
- ⭐⭐⭐ [Snowpark API](https://docs.snowflake.com/en/developer-guide/snowpark/index) — 支持 Python / Java / Scala；DataFrame 惰性执行，在 Snowflake 内下推计算
- 📝 [Q15](题库.md#q15) Snowpark 支持语言（S2-29，学完本讲更稳）　❌ **小测试第 24 题**错选 SQL Scripting，漏了 Scala（Snowpark 只支持 Java / Python / Scala；SQL Scripting 是在 SQL 里写变量、循环的过程式 SQL，不是 Snowpark 的语言）
- 📝 [Q21](题库.md#q21) 用 Python 连接 Snowflake（S2-29，学完本讲更稳）　❌ **小测试第 25 题**错选 Snowflake CLI（它是命令行工具，在终端里敲 `snow` 命令，题库不算「用 Python 连」；答案 = Snowpark API + Streamlit in Snowflake）

- [ ] **33. Introduction to Snowflake Notebooks [COF-C03]**
- ⭐⭐⭐ [Snowflake Notebooks](https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks) — Snowsight 内的 SQL / Python 交互式开发环境

- [ ] **34. Executing SQL and Python Snowpark in Notebooks [COF-C03]**
- ⭐⭐ [Develop and run code in Snowflake Notebooks](https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-develop-run) — SQL 单元格、Python 单元格、Snowpark Session

### Cortex AI（35～36 讲）
- [ ] **35. Snowflake Cortex: AISQL, Copilot & Document AI [COF-C03]**（Copilot 不在考试说明里，跳过）
- ⭐⭐⭐ [Cortex AI Functions (AISQL)](https://docs.snowflake.com/en/user-guide/snowflake-cortex/aisql) — 官网现用 AI_ 前缀：AI_COMPLETE / AI_SENTIMENT / AI_TRANSLATE / AI_EXTRACT / AI_CLASSIFY 等（旧名 COMPLETE、SUMMARIZE 等是 SNOWFLAKE.CORTEX.* 旧函数，考试可能用旧名；AI_FILTER 2026-01 才 GA，不考），直接在 SQL 里调 LLM，无需自建模型
- ⭐⭐ [Document AI](https://docs.snowflake.com/en/user-guide/snowflake-cortex/document-ai/overview) — 从文档提取结构化信息（此链接现重定向到 Cortex AI Documents 页，官网主推 AI_EXTRACT 提取文档信息）
- ⭐⭐ [ML Functions](https://docs.snowflake.com/en/guides-overview-ml-functions) — Forecasting、Anomaly Detection、Top Insights（归到本讲为推测）
- 📝 [Q14](题库.md#q14) ML Functions（Top Insights）　❌ **小测试第 26 题**错选 Snowpark（它是写代码的库，分析逻辑要自己写；找出「哪个部门、哪个维度让指标异常」= ML Functions 的 Top Insights）
- 📝 [Q102](题库.md#q102) Snowflake Cortex

- [ ] **36. Snowflake Cortex: Fine-tuning, Search & Analyst [COF-C03]**（Fine-tuning 不在考试说明里，跳过）
- ⭐⭐⭐ [Cortex Search](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search/cortex-search-overview) — 非结构化文本的混合（向量 + 关键词）RAG搜索
- ⭐⭐⭐ [Cortex Analyst](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst) — 业务人员用自然语言问结构化数据，自动生成 SQL（依赖语义模型/semantic view；官网页首提示建议迁移到 Cortex Agents）
- 📝 [Q101](题库.md#q101) Cortex Analyst　❌ **小测试第 28 题**错选 AI_PARSE_DOCUMENT（它解析 PDF 等文档，不查表；数据在表里、业务人员用自然语言问、不写 SQL = Cortex Analyst）

### Streamlit（37 讲）
- [ ] **37. Streamlit**
- ⭐⭐⭐ [Streamlit in Snowflake](https://docs.snowflake.com/en/developer-guide/streamlit/about-streamlit) — 在 Snowflake 内创建和分享数据 / ML 的 Web 应用
- 📝 [Q11](题库.md#q11) Streamlit in Snowflake（S2-29，学完本讲更稳）　❌ **小测试第 29 题**错选 Cortex AI（它是调大模型的函数，不做网页；创建和分享 web 应用 = Streamlit in Snowflake）

## セクション4: Account Access & Security

按课程每一讲对应官方文档（截图显示本章 22 讲约 1 小时 55 分，我只看到 38～58 共 21 讲，第 59 讲未见，需补）。题目按讲次归属为推测，以题库内容为准。

### 📌 知识点速记（按官方文档整理，2026-11 核对）

> 按知识本身分 5 个模块：访问控制 → 认证 → 网络与加密 → 数据保护 → 监控与脉络。每个模块先看"概念定义"，再看"易混对比"。末尾只标出对应的题号，方便你学完回头做题。
> 标 ⚠️ 的是文档页面里没写、靠课程或经验补充的内容，建议复核。

#### 模块 1：访问控制 Access Control（对应 39～43 讲）

**核心模型：** Snowflake 以 RBAC 为主（权限给角色，角色给用户），同时有 DAC（每个对象有 owner，owner 可以授权）。没有"超级用户"，任何访问都需要相应权限，默认拒绝。

| 概念 | 一句话定义 | 要点 |
|---|---|---|
| **Securable object** | 可以被授予访问权限的对象 | 层级：账号 → 数据库 → schema → 表、视图、函数、stage 等 |
| **OWNERSHIP** | 对象的拥有权，可删除、修改、授予或撤销访问 | 一个对象只有一个 owner 角色，默认是创建它的角色；owner 角色**不会**继承它所拥有的角色的权限 |
| **MANAGE GRANTS** | 像 owner 一样对任何对象授予或撤销权限 | 默认只有 SECURITYADMIN 有；有它**不等于能创建对象** |
| **角色层级** | 权限沿层级向上继承（**权限从下往上走**） | Role 3 授给 Role 2，Role 2 授给 Role 1，则 Role 1 拥有三者的权限；`GRANT ROLE X TO ROLE Y`：`TO` 后面的 Y 是上层，拿到 X 的权限，X 拿不到 Y 的 |
| **Primary / Secondary Role** | 一次会话只有 1 个主角色，可同时有多个副角色 | **CREATE 对象只由主角色授权**，新对象的 owner 是主角色；其他操作任一活动角色有权限即可 |
| **USE SECONDARY ROLES** | 设置当前会话的副角色 | `ALL`：每条语句都重新计算，新授予的角色自动生效；`NONE`：只用主角色；指定列表：立即校验，没授予会报错 |
| **Managed Access Schema** | 把授权权限收归 schema owner | 对象 owner **失去**授权能力；只有 schema owner 或有 MANAGE GRANTS 的角色能授权（含 future grants） |
| **Future Grants** | 对将来创建的某类对象预先授权 | 授给**需要访问的角色**；schema 级和 database 级同时存在时，**schema 级优先**，database 级被忽略；`GRANT ... ON ALL TABLES` 只覆盖已有表 |
| **IS_ROLE_IN_SESSION** | 判断某账号角色是否在当前活动的主/副角色层级里 | 会考虑继承；在共享对象里返回 NULL；用于 masking / row access policy 时要求 Enterprise 及以上 |
| **Database Role** | 限定在某个数据库内的角色 | **不能直接在会话中激活**，要授给账号角色；账号角色不能授给 database role；授给 share 后，不能再往它里面授其他 database role |

**系统角色分工：**

| 角色 | 负责什么 |
|---|---|
| *ORGADMIN*（第一层）| 组织层面的操作；文档说将逐步淘汰，推荐 GLOBALORGADMIN |
| **ACCOUNTADMIN（第二层）** | 账号最高角色，包含 SYSADMIN 和 SECURITYADMIN；SNOWFLAKE 库对所有用户可见，但 ACCOUNT_USAGE 等 schema 默认靠 ACCOUNTADMIN 查看，可用 `IMPORTED PRIVILEGES` 或 SNOWFLAKE 数据库角色（如 `USAGE_VIEWER`）下放；只应授给少数人（官方概览页原文）；⚠️ 不要设为默认角色、避免用它创建对象、避免用在自动化脚本中，是通用最佳实践，概览页没有原文 |
| **SYSADMIN（并列第三层）** | 创建仓库、数据库等对象；自定义角色放在它下面时，它才能管理这些角色拥有的对象 |
| **SECURITYADMIN（并列第三层）** | 全局管理授权（有 MANAGE GRANTS privilege） |
| **USERADMIN（SECURITYADMIN 下面）** | 被 SECURITYADMIN 继承（SECURITYADMIN 拥有 USERADMIN 的权限，不是反过来）；创建和管理用户与角色（有 CREATE USER、CREATE ROLE） |
| **PUBLIC** | 自动授予每个用户和每个角色的伪角色，它拥有的对象所有人都能用 |

**谁能管对象的权限（常考表）：**

| 角色 | 普通 schema | Managed access schema |
|---|---|---|
| SYSADMIN | 否 | 否 |
| SECURITYADMIN 及以上 | 是 | 是 |
| Database owner | 否 | 否 |
| Schema owner | 否 | **是** |
| Object owner | **是** | 否 |
| 有 MANAGE GRANTS 的角色 | 是 | 是 |

**易混对比：**
- **CURRENT_ROLE** 只看当前主角色；**IS_ROLE_IN_SESSION** 能判断继承来的角色
- **权限从下往上走**：`GRANT ROLE X TO ROLE Y` 读作"把 X 赋予 Y"，Y 是上层，拥有 X 的全部权限；X（下层）看不到 Y。`IS_ROLE_IN_SESSION` 是从当前角色往下找，上层能看到下层，下层看不到上层
- **Secondary Roles** 是会话里叠加多个角色；**把角色授给父角色** 是改层级，两者不同
- **MANAGE GRANTS** 能授权但不能建对象；建对象还要有对应的 CREATE 权限
- **账号角色** 全账号有效；**Database Role** 只在一个库内，且要通过账号角色激活

📝 本模块的题：[Q28](题库.md#q28)、[Q30](题库.md#q30)、[Q33](题库.md#q33)、[Q35](题库.md#q35)、[Q39](题库.md#q39)

#### 模块 2：认证 Authentication（对应 44～48 讲）

| 概念 | 一句话定义 | 要点 |
|---|---|---|
| **Authentication Policy** | 控制客户端或用户**怎么认证**的策略 | 可设：允许的认证方式、客户端类型、MFA 要求、安全集成；默认全部允许；可设在账号或用户上，**用户级覆盖账号级**；`CLIENT_TYPES` 只是尽力而为，不能当唯一安全边界 |
| **MFA** | 密码之外再加一个验证因子，面向**使用密码的真人用户** | 支持：**Passkey、Authenticator App（TOTP）、Duo**；用户自己注册；管理员用 Authentication Policy 的 `MFA_ENROLLMENT = REQUIRED` 强制；服务账号不能用 MFA，要用别的认证方式 |
| **Federated Auth / SSO** | 由外部 IdP 做认证，Snowflake 是服务提供方（SP） | 支持 **SAML 2.0**（OIDC 方式还是预览，不考）；Okta、Entra ID 有原生支持；SSO 用户默认不要求 MFA，依赖 IdP |
| **Key-pair Authentication** | 用 RSA 公私钥对代替密码认证，公钥存在用户上 | 最小 2048 位 RSA；私钥建议加密（推荐 AES-256-CBC），口令只保护本地私钥、不发给 Snowflake；适合脚本、自动化 |
| **密钥轮换** | 换新密钥而不中断连接 | `RSA_PUBLIC_KEY` 和 `RSA_PUBLIC_KEY_2` 两个槽位，先设空的那个，客户端换新私钥后再清掉旧的（官网新加的 named key pair / `ROTATE KEY PAIR` 2026-07 才发布，不考） |
| **OAuth** | 客户端通过安全集成拿访问令牌 | **Snowflake OAuth**（`TYPE = OAUTH`，需要浏览器）；**External OAuth**（`TYPE = EXTERNAL_OAUTH`，适合程序化客户端） |

**认证检查顺序：** 网络策略 → 认证策略 → 密码策略 → 会话策略。网络策略一旦拦截，后面不会再执行。

**易混对比：**
- **MFA** 面向真人；**Key-pair** 面向服务账号和自动化
- 为什么加密私钥：私钥文件泄露后，没有口令就不能直接冒用

📝 本模块的题：[Q32](题库.md#q32)、[Q40](题库.md#q40)、[Q106](题库.md#q106)、[Q108](题库.md#q108)

#### 模块 3：网络与加密 Network Policies & Encryption（对应 49～50 讲）

| 概念 | 一句话定义 | 要点 |
|---|---|---|
| **Network Policy** | 按请求来源控制对 Snowflake 服务和 **internal stage** 的**入站**访问 | 默认任何地址都能连，直到应用策略；有 allowed 和 blocked 两个列表，**同一标识两边都有时 blocked 优先**；必须激活到账号、用户或安全集成才生效；**越具体越优先：安全集成 > 用户 > 账号** |
| **Network Rule** | 把网络标识分组的 schema 级对象，本身不表示允许或阻止 | 由使用它的功能决定允许还是阻止；`MODE`：`INGRESS`（入站）、`INTERNAL_STAGE`、`EGRESS`（出站，给外部网络访问用）；`TYPE`：`IPV4`、`IPV6`、`AWSVPCEID` 等 |
| **旧 IP 列表** | `ALLOWED_IP_LIST` / `BLOCKED_IP_LIST` | 仍可用，只支持 IPv4（IPv6 需用 network rule，`TYPE=IPV6`，仅 AWS、只管入站、不保护 internal stage）；network rule 更灵活；⚠️ 文档未写"应使用"，原清单的这句话没有核到原文 |
| **E2E Encryption** | 数据静态和传输中全程加密，第三方无法读取 | 传输用 TLS；internal stage 的文件在客户端上传前加密；external stage 推荐客户端加密 |
| **分层密钥模型** | 4 层：根密钥 → 账号主密钥 → 表主密钥 → 文件密钥 | 每个账号有独立密钥层级；AWS 和 Azure 的根密钥在 HSM 里 |
| **自动密钥轮换（rotation）** | 密钥使用超过 **30 天**自动换新 | 旧密钥只用来解密；加密新数据只用活动密钥 |
| **Periodic rekeying** | 退役密钥超过 **1 年**后，用新密钥重新加密数据，旧密钥不再使用 | 需要 **Enterprise 及以上**；在线完成，无停机；Fail-safe 里重加密的文件多收 7 天存储费 |
| **Tri-Secret Secure** | 客户在云 KMS 里管理的密钥，与 Snowflake 密钥组合成复合主密钥 | 客户可随时撤销密钥来切断访问；密钥不可用超过约 10 分钟，账号内所有数据操作停止；⚠️ 版本要求（Business Critical）该页没写，请到 Tri-Secret Secure 页面核对 |

**易混对比：**
- **Network Policy / Rule** 管来源；**Authentication Policy** 管认证方式；**Tri-Secret** 管数据加密的密钥，三者不是一回事
- **Tri-Secret Secure** vs **Key-pair authentication**：都有「客户手里的一把钥匙」，但 Tri-Secret 是**数据加密**（Snowflake 密钥 + 客户在云 KMS 里的 customer-managed key 组成复合主密钥，保护存着的数据；客户撤销自己的密钥，Snowflake 也解不开数据；Business Critical），Key-pair 是**认证**（RSA 公私钥对代替密码登录，只决定这个用户能不能连进来，适合服务账号；各版本都能用）。题干出现 customer-managed key、KMS、composite master key、protect data → Tri-Secret；出现 login、service account、RSA、private key → Key-pair〔[Q24](题库.md#q24)〕
- **Rotation**（30 天，旧钥保留用于解密）vs **Rekeying**（1 年，用新钥重新加密数据，旧钥不再使用）：别把 30 天和 1 年混了
- 想限制 internal stage 访问，需要把 network rule 用在 policy 里，并要求账号参数 `ENFORCE_NETWORK_RULES_FOR_INTERNAL_STAGES = TRUE`（AWS）

📝 本模块的题：[Q24](题库.md#q24)、[Q34](题库.md#q34)

#### 模块 4：数据保护与治理 Data Governance（对应 51～54、56 讲）

| 概念 | 一句话定义 | 要点 |
|---|---|---|
| **Masking Policy（动态数据脱敏）** | 在**查询时**按条件对**列**值脱敏，存储的数据不变 | **Enterprise 及以上**；schema 级对象，输入输出类型必须一致，一个策略可用于多个列；默认 object owner **不能**取消策略、也看不到被脱敏列的数据（职责分离） |
| **External Tokenization** | 数据加载前由第三方先令牌化，查询时通过外部函数还原 | 需要第三方令牌化服务；**不支持 Secure Data Sharing**（动态脱敏支持） |
| **Row Access Policy** | 决定查询能看到表或视图的**哪些行** | Enterprise 及以上；表达式返回 BOOLEAN；用**策略 owner 的角色**执行，所以用户不需要访问映射表；适用于 SELECT，以及 UPDATE、DELETE、MERGE 选中的行，**不阻止 INSERT** |
| **Secure View** | 带 `SECURE` 关键字的视图，用于数据隐私 | 仅授权用户（如 owner 角色）能看到定义；优化器不会重排 WHERE 之前的过滤，防止通过 UDF 泄露数据；**性能可能更慢**；标准视图和物化视图都能设为 secure；共享视图：默认只支持 secure view（"only secure views are supported in shares"，加标准视图会报错）；例外：创建 share 时设 `SECURE_OBJECTS_ONLY = FALSE` 才能共享非 secure 视图（设了就不能改回）；共享场景用 `CURRENT_ACCOUNT` 做按账号授权，`CURRENT_ROLE` / `CURRENT_USER` 在共享视图里返回 NULL（已对照官方 data-sharing 文档） |
| **Object Tag** | 键值对，值总是字符串，是 schema 级对象 | 一个对象最多 **50** 个标签；表上的标签被所有列继承；设置标签所有版本都可用，**标签传播和 tag-based masking 需要 Enterprise 及以上** |
| **Tag-based Masking** | 把 masking policy 绑到 tag 上，凡带该 tag 且类型匹配的列自动脱敏 | 直接绑在列上的策略**优先于**基于 tag 的策略 |

**易混对比：**
- 隐藏**列里的值** → Masking Policy；隐藏**整行** → Row Access Policy
- **一个列只能属于一种策略**：不能同时出现在 masking policy 和 row access policy 的参数里；两种策略都在一张表上时，**先执行 row access policy**
- **Tag** 负责"标记和找到"敏感数据；**Policy** 负责"真正保护"。Tag 本身不脱敏
- **Tag 的对象是元数据**（给表/视图/列分配标签、再查询标签来识别敏感数据，不碰实际数据）；**Tag-based masking** 的对象是**实际数据**（对带标签的列做脱敏）。题干问"识别/分配并查询元数据" → Tags，不是 Tag-based masking（Q23）
- **Masking Policy** vs **Secure View**：文档指出 secure view 没有职责分离，还会造成视图泛滥；masking 不用建一堆视图
- 条件里的角色函数：`CURRENT_ROLE` 看当前角色；`IS_ROLE_IN_SESSION` 会考虑角色层级；共享场景下 `CURRENT_ROLE`、`CURRENT_USER` 返回 NULL
- 策略都**不支持 future grants**，变通办法是把 `APPLY MASKING POLICY` / `APPLY ROW ACCESS POLICY` / `APPLY TAG` 授给自定义角色

📝 本模块的题：[Q23](题库.md#q23)、[Q27](题库.md#q27)、[Q29](题库.md#q29) ⚠️、[Q31](题库.md#q31)、[Q105](题库.md#q105) ⚠️

#### 模块 5：监控与脉络 Monitoring & Data Lineage（对应 55、57、58 讲）

| 概念 | 一句话定义 | 要点 |
|---|---|---|
| **Account Usage** | `SNOWFLAKE` 共享库里的账号级历史和元数据视图 | 延迟：大多数视图约 2 小时，其余 45 分钟到 3 小时；历史视图保留 **1 年（365 天）**；**包含已删除对象**（名称为 NULL 表示已删除）；ACCOUNTADMIN 或有 `IMPORTED PRIVILEGES` 的角色可查 |
| **Information Schema** | 每个数据库自带的只读元数据 schema | **无延迟**；保留 7 天到 6 个月（视图或函数而定）；**不含已删除对象**；范围是单个数据库 |
| **ACCESS_HISTORY** | 记录查询读了哪些数据、语句写了哪些对象 | 在 `ACCOUNT_USAGE`；Enterprise 及以上；延迟约 3 小时，保留 1 年；一条语句一行；`direct_objects_accessed`（语句直接引用的对象和列）vs `base_objects_accessed`（底层源对象，含只用于过滤或 join 的列）；`objects_modified` 支撑**列级脉络**；`policies_referenced` 列出涉及的策略 |
| **Data Lineage（Snowsight）** | 在 Snowsight 里查看数据上下游和列级脉络 | Enterprise 及以上；保留 1 年；两种关系：数据移动（CTAS、INSERT、MERGE）和对象依赖（视图引用表）；需要 `VIEW LINEAGE` 权限（PUBLIC 默认有）加对象上的权限；不支持共享库、SNOWFLAKE 库和 INFORMATION_SCHEMA 里的对象 |
| **Alert** | schema 级对象：条件 + 满足时的动作 + 多久评估一次 | 创建后**默认挂起**，要 `ALTER ALERT ... RESUME`；省略 `WAREHOUSE` 即 serverless；创建需要账号级 `EXECUTE ALERT`（只有 ACCOUNTADMIN 能授予），serverless 还要 `EXECUTE MANAGED ALERT` |
| **Notification** | 把消息发到邮件、云厂商队列、Webhook | 邮件用 `SYSTEM$SEND_EMAIL`，其他用 `SYSTEM$SEND_SNOWFLAKE_NOTIFICATION` ⚠️（此项来自清单原有内容，本轮未重新核对） |

**易混对比：**
- **Account Usage** vs **Information Schema**：

| | Account Usage | Information Schema |
|---|---|---|
| 范围 | 整个账号 | 单个数据库 |
| 延迟 | 45 分钟到 3 小时 | 无 |
| 历史保留 | 1 年 | 7 天到 6 个月 |
| 已删除对象 | 包含 | 不含 |

- **Direct** vs **Base**：direct 是你写在 SQL 里的对象，base 是底层真正的数据来源
- **SHOW GRANTS** 列出"已授予角色/用户/share 的权限"（授权关系）；**谁实际读了数据**看 ACCESS_HISTORY（⚠️ SHOW GRANTS 页没有写"不记录访问"，这是两者用途不同的推论）
- **ACCESS_HISTORY**（SQL 查询，可做影响分析）vs **Data Lineage**（Snowsight 图形界面）：后者的列级脉络建立在前者的基础上
- **Alert**（按条件触发动作）vs **Notification**（只负责发消息）

📝 本模块的题：[Q22](题库.md#q22)、[Q25](题库.md#q25)

#### D2 补充：课程没讲、考试说明有的 3 个考点（2026-12-17 按官方文档写）

**Trust Center**（2.2）— ⭐⭐ [Trust Center](https://docs.snowflake.com/en/user-guide/trust-center/overview)
- 评估、监控、降低账号的安全风险（evaluate, monitor, and reduce potential security risks）
- **Scanner**：在后台定期检查账号安全风险的进程，打包成 **scanner package**
  - **Security Essentials**：默认开启、关不掉，不收 serverless 费用
  - **CIS Benchmarks**、**Threat Intelligence** 等：默认关闭；开了以后按 serverless 计算收费，默认每天跑一次
- 结果分两种：**Violation**（违规，配置改好之前一直在，附修复说明，按 low / medium / high / critical 分级）、**Detection**（一次性的事件）
- 权限：ACCOUNTADMIN 授 **SNOWFLAKE.TRUST_CENTER_VIEWER**（看结果）或 **SNOWFLAKE.TRUST_CENTER_ADMIN**（管 scanner）应用角色；reader account 不支持

**Privacy policies**（2.2）— ⭐⭐ [Differential privacy](https://docs.snowflake.com/en/user-guide/diff-privacy/differential-privacy-overview)
- **Privacy policy**：schema 级对象，把**隐私预算（privacy budget）**和用户关联；挂在表或视图上，表就成了 privacy-protected；一张表或视图只能挂一个
- **Differential privacy**：在查询结果里加**噪声（noise）**，让人没法从结果反推出某一个人；privacy budget 限制累计能承受多少隐私损失
- Enterprise 及以上；2024-10 GA
- 相关、但不是同一个对象：**Aggregation policy**（查询必须聚合，每组至少 MIN_GROUP_SIZE 条，太小的组并进 remainder 组）、**Projection policy**（列不能出现在 SELECT 的结果里，但能用在 WHERE 里）；都要 Enterprise 及以上；文档把这两个和 masking、row access 放在一起，叫 data protection policies

**Logging and tracing**（2.1）— ⭐⭐ [Logging, tracing, and metrics](https://docs.snowflake.com/en/developer-guide/logging-tracing/logging-tracing-overview)
- 收集 UDF、存储过程等 handler 代码的遥测数据：**log messages**、**trace events**、**metrics**（CPU、内存）
- 存进 **event table**：默认是 **SNOWFLAKE.TELEMETRY.EVENTS**；也能自己建，再关联到账号或数据库（数据库上的优先于账号上的；关联到数据库要 Enterprise）
- 级别参数：**LOG_LEVEL**（DEBUG / INFO / WARN / ERROR / FATAL / OFF）、**TRACE_LEVEL**（ALWAYS / ON_EVENT / OFF）、**METRIC_LEVEL**（ALL / NONE）；能设在账号、数据库、schema、函数 / 过程、会话上；几处都设了，用**最详细（most verbose）**的那个
- 费用：serverless 计算，按算力和 cloud services 收费

#### 其他：Git 集成 Git Integration（Q44）

题库答案和官方文档不一致，见 [Q44](题库.md#q44)，以文档为准（Git 集成 = Secret + API Integration）。这部分不在本章视频范围内。

### 按讲次排列的文档清单

### 访问控制 Access Control（38～43 讲）
- [x] **38. Account Access & Security Introduction**（章节介绍，无需文档）

- [x] **39. Access Control Overview**
- ⭐⭐⭐ [Access Control Overview](https://docs.snowflake.com/en/user-guide/security-access-control-overview) — RBAC / DAC、securable object、owner、角色继承
- ⭐⭐ [Managed Access Schema](https://docs.snowflake.com/en/user-guide/security-access-control-configure#creating-managed-access-schemas) — 只有 schema owner / MANAGE GRANTS 能授权
- 📝 [Q30](题库.md#q30) Managed Access Schema

- [x] **40. Roles**
- ⭐⭐⭐ [System-defined roles](https://docs.snowflake.com/en/user-guide/security-access-control-overview#system-defined-roles) — ORGADMIN / ACCOUNTADMIN / SECURITYADMIN / USERADMIN / SYSADMIN / PUBLIC
- ⭐⭐ [Role hierarchy and privilege inheritance](https://docs.snowflake.com/en/user-guide/security-access-control-overview#role-hierarchy-and-privilege-inheritance)
- ⭐⭐ [Secondary roles (USE SECONDARY ROLES)](https://docs.snowflake.com/en/sql-reference/sql/use-secondary-roles)
- ⭐ [IS_ROLE_IN_SESSION](https://docs.snowflake.com/en/sql-reference/functions/is_role_in_session)
- 📝 [Q28](题库.md#q28) Secondary Roles
- 📝 [Q35](题库.md#q35) IS_ROLE_IN_SESSION
- 📝 [Q105](题库.md#q105) Masking Policy + 角色继承（角色继承出处；主归属在第 51 讲）
- 📝 [Q105 变体 1～4](题库.md#q105-variants)（自编练习：IS_ROLE_IN_SESSION、多角色继承与分支顺序、授权方向反了、Secondary Roles）
- 📝 [Q33](题库.md#q33) SYSADMIN 权限范围（还需 S5）

- [x] **41. Role Types: Database Roles [COF-C03]**
- ⭐⭐⭐ [Database roles](https://docs.snowflake.com/en/user-guide/security-access-control-overview#database-roles-and-role-hierarchies) — 限定在某个 database 内；用于 Data Sharing 授权；不能在会话中直接激活，需授给账号角色（账号角色不能授给 database role）；可授给 share 或其他 database role
- ⭐ [Account roles / Instance roles / Application roles](https://docs.snowflake.com/en/user-guide/security-access-control-overview#label-access-control-overview-role-types) — 其他角色类型

- [x] **42. Privileges**
- ⭐⭐⭐ [Access control privileges](https://docs.snowflake.com/en/user-guide/security-access-control-privileges) — USAGE / SELECT / OWNERSHIP / MANAGE GRANTS 等
- ⭐⭐ [Future Grants](https://docs.snowflake.com/en/user-guide/security-access-control-configure#defining-future-grants-on-database-or-schema-objects) — 对未来创建的对象预先授权( SQL文：GRANT SELECT ON FUTURE TABLES IN目標表 TO 目標ROLE )
- 📝 [Q39](题库.md#q39) Future Grants

- [ ] **43. Access Control - Hands-on**（实操：创建角色、授权、继承；复习 39～42 讲文档即可）

### 用户认证 User Authentication（44～48 讲）
- [x] **44. User Authentication**
- ⭐⭐⭐ [Authentication policies](https://docs.snowflake.com/en/user-guide/authentication-policies) — 限制认证方式、客户端类型、MFA 要求
- ⭐⭐ [Authentication overview](https://docs.snowflake.com/en/user-guide/admin-security-fed-auth-overview)

- [x] **45. Multi-factor Authentication (MFA)**
- ⭐⭐⭐ [MFA](https://docs.snowflake.com/en/user-guide/security-mfa) — 第二因子方式：Passkey（官方推荐，私钥）、Authenticator App (验证码TOTP Time-based One-Time Passcode）、Duo App；用户自行注册，管理员可用 Authentication Policy 限制允许的方式、强制注册；不支持邮件验证码/安全问题/社交登录
- 📝 [Q32](题库.md#q32) MFA 第二因子方式

- [ ] **46. Multi-factor Authentication (MFA) - Hands-on**（实操；MFA 文档同上，不用另读）

- [x] **47. Federated Authentication**
- ⭐⭐⭐ [Federated authentication & SSO](https://docs.snowflake.com/en/user-guide/admin-security-fed-auth-overview) — IdP + Snowflake 作为 SP；支持 SAML 2.0（OIDC 方式还是预览，不考）；部分厂商（如 Okta、ADFS）有原生支持
- ⭐ [Configuring Snowflake to use federated authentication](https://docs.snowflake.com/en/user-guide/admin-security-fed-auth-use)

- [ ] **48. Key Pair Authentication, OAuth & SCIM**（SCIM 不在考试说明里，跳过）
- ⭐⭐⭐ [Key-pair authentication](https://docs.snowflake.com/en/user-guide/key-pair-auth) 用户名密码的替代方案；密钥轮换replacement of active keys；RSA_PUBLIC_KEY / RSA_PUBLIC_KEY_2 轮换；私钥可加密；适合服务账号
- ⭐⭐ [OAuth](https://docs.snowflake.com/en/user-guide/oauth) — Snowflake OAuth / External OAuth
- 📝 [Q40](题库.md#q40) Key-pair 密钥轮换
- 📝 [Q106](题库.md#q106) 私钥加密
- 📝 [Q108](题库.md#q108) 服务账号用 Key-pair

### 网络与加密 Network Policies & Encryption（49～50 讲）
- [x] **49. Network Policies**
- ⭐⭐⭐ [Network policies](https://docs.snowflake.com/en/user-guide/network-policies) — 控制谁能访问 Snowflake 服务和 internal stage；allowed 列表 / blocked 列表，同一地址两边都有时 blocked 优先；可应用到账号、security integration、用户，越具体的优先（**integration > 用户 > 账号**，具体的覆盖宽泛的，不合并）；network rule 比旧的 ALLOWED_IP_LIST 更灵活
- ⭐⭐ [Network rules](https://docs.snowflake.com/en/user-guide/network-rules) — 把相关网络标识（IP 地址、AWS VPCE 等）分组，加入 network policy 的 allowed/blocked 列表（也用于出站网络访问）
- 📝 [Q34](题库.md#q34) Network Rules / Network Policies

- [x] **50. Data Encryption**（已勾选）
- ⭐⭐⭐ [End-to-end encryption](https://docs.snowflake.com/en/user-guide/security-encryption-end-to-end) — 数据存储和传输全程加密（AES-256）
- ⭐⭐⭐ [Encryption key management](https://docs.snowflake.com/en/user-guide/security-encryption-manage) — 分层密钥、密钥超过 30 天自动轮换（rotation）；Enterprise 起可开启 periodic rekeying（退役密钥超过 1 年后重新加密数据）、Tri-Secret Secure（客户管理密钥 + Snowflake 密钥，需 Business Critical）  
- ⭐⭐⭐ [Tri-Secret Secure overview](https://docs.snowflake.com/en/user-guide/security-encryption-tss#label-encryption-tss-overview) — 客户管理密钥（CMK，存于云 KMS）与 Snowflake 管理密钥组合成复合主密钥；撤销客户密钥即可使数据不可访问；需 Business Critical 及以上
- 📝 [Q24](题库.md#q24) Tri-Secret Secure（还需 S2-11）

### 数据治理与访问控制 Data Governance（51～54 讲）
- [ ] **51. Column Level Security**
- ⭐⭐⭐ [Dynamic Data Masking / Masking policies](https://docs.snowflake.com/en/user-guide/security-column-intro) — 查询时按角色脱敏（数据本身不变）；External Tokenization；需 Enterprise 及以上
- 📝 [Q31](题库.md#q31) Masking Policy
- 📝 [Q105](题库.md#q105) Masking Policy + 角色继承 ⚠️（还需第 40 讲 Roles 的 Role hierarchy and privilege inheritance，第 39 讲 Overview 也有提及）
- 📝 [Q105 变体 1～4](题库.md#q105-variants)（自编练习：IS_ROLE_IN_SESSION、多角色继承与分支顺序、授权方向反了、Secondary Roles）

- [ ] **52. Row Level Security**
- ⭐⭐⭐ [Row access policies](https://docs.snowflake.com/en/user-guide/security-row-intro) — 按角色/映射表决定能看到哪些行allowed to see a particular record in a table；需 Enterprise 及以上
- 📝 [Q27](题库.md#q27) Row Access Policy

- [ ] **53. Column and Row Level Security - Hands-on**（实操；文档同 51、52 讲）

- [ ] **54. Secure Views**
- ⭐⭐⭐ [Secure views](https://docs.snowflake.com/en/user-guide/views-secure) — 隐藏视图定义（仅 owner 角色可见），防止优化器泄露数据（代价是性能略低）；Data Sharing 必须用 secure view

### 监控与脉络 Monitoring & Data Lineage（55～58 讲）
- [ ] **55. Account Usage & Information Schema**
- ⭐⭐⭐ [Account Usage](https://docs.snowflake.com/en/sql-reference/account-usage) — SNOWFLAKE 共享库；有延迟（最长约 3 小时），保留 365 天
- ⭐⭐⭐ [Information Schema](https://docs.snowflake.com/en/sql-reference/info-schema) — 每个库自带；实时，保留较短（约 7 天～6 个月，视视图而定）
- ⭐⭐ [Access History](https://docs.snowflake.com/en/user-guide/access-history) — 记录谁读/写了哪些列 identify which users, dashboards, reports and processes might be affected，在 ACCOUNT_USAGE 的 ACCESS_HISTORY 视图；延迟约 3 小时，保留 1 年；Enterprise 及以上
- 📝 [Q22](题库.md#q22) ACCESS_HISTORY 影响分析（58 讲脉络也相关）

- [x] **56. Object Tagging Hands-on**
- ⭐⭐⭐ [Object tagging](https://docs.snowflake.com/en/user-guide/object-tagging) — 标签继承（上层对象的标签自动继承给下层，如表→列）；创建/设置标签所有版本可用，tag-based masking 等进阶功能需 Enterprise 及以上
- 📝 [Q23](题库.md#q23) Object Tagging 识别敏感数据
- 📝 [Q29](题库.md#q29) 审计敏感数据访问 ⚠️（答案 D=Object tagging；与 51 讲 tag-based masking 相关）

- [ ] **57. Alerts & Notifications [COF-C03]**
- ⭐⭐⭐ [Alerts](https://docs.snowflake.com/en/user-guide/alerts) — 按计划检查条件，满足时触发动作；使用 serverless 或指定 warehouse；创建后默认挂起，需 ALTER ALERT ... RESUME
- ⭐⭐ [Notifications / Notification integrations](https://docs.snowflake.com/en/user-guide/notifications/about-notifications) — 可发到云厂商队列（SNS / Pub/Sub / Event Grid）、邮件、Webhook；邮件用 SYSTEM$SEND_EMAIL，其他用 SYSTEM$SEND_SNOWFLAKE_NOTIFICATION

- [ ] **58. Data Lineage - Hands-on [COF-C03]**
- ⭐⭐⭐ [Data lineage](https://docs.snowflake.com/en/user-guide/ui-snowsight-lineage) — Snowsight 中查看上下游（upstream/downstream）依赖，含列级脉络（Column lineage）；需 Enterprise 及以上
- 📝 [Q25](题库.md#q25) 列级脉络 ACCESS_HISTORY（答案 ACCESS_HISTORY，55 讲已讲过）
- ⭐ [Aggregation Policies](https://docs.snowflake.com/en/user-guide/aggregation-policies) / [Projection Policies](https://docs.snowflake.com/en/user-guide/projection-policies) — 课程未单列，了解即可

## セクション5: Performance Concepts: Virtual Warehouses

按课程每一讲对应官方文档（59～69 讲，共 11 讲；章节标题写 12 项，多出的 1 项是小测试）。题目按讲次归属为推测，以题库内容为准。

### 📌 学习顺序（先文档 → 做题 → 错了再看视频）

本章内容少、考点集中（9 题，都是看场景选配置），文档短，适合先读文档再做题。

1. **66 Multi-cluster**（Q68 / Q79 / Q83）：Scale up vs scale out、Maximized vs Auto-scale、Standard vs Economy
2. **69 QAS**（Q63 / Q88）：适合哪类查询
3. **60～62 概览 / 大小 / 属性**（61：Q81；62：Q82 还需 S6）
4. **64～65 Resource Monitors / 负载监控**（Q110 / Q71；学完可做 S2-31 的 Q37 / Q38）
5. **67 / 68** 题库无题，但是 C03 新增，各扫一遍文档
6. **可跳过**：59（简介）、63（实操）；65 只看 Resource Monitor 创建部分
7. 学完把 6 组对比写成小表：Scale up/out、Maximized/Auto-scale、Standard/Economy、QAS 适用查询、排队判断、Resource Monitor 动作

### 基础 Overview of Warehouses（59～63 讲）
- [x] **59. Performance Concepts: Virtual Warehouses Introduction**（章节介绍，无需文档）

- [x] **60. Virtual Warehouse Overview**
- ⭐⭐⭐ [Overview of Warehouses](https://docs.snowflake.com/en/user-guide/warehouses-overview) — 虚拟仓库 virtual warehouse = 计算层；尺寸、auto-suspend / auto-resume
  - ❌ **S5 小测试 Q1**：虚拟仓库 virtual warehouse = 一个或多个计算节点的**命名抽象**（named abstraction for one or more compute nodes）。干扰项「用户自己搭建和维护的节点集群 cluster of compute nodes」错在后半句：节点由 Snowflake 全托管。也不是存储层，不是 schema 的归组（那是 database）

- [x] **61. Virtual Warehouse Sizing and Billing**
- ⭐⭐⭐ [Warehouse sizes & credit usage](https://docs.snowflake.com/en/user-guide/warehouses-overview#warehouse-size) — 每升一档 credit 翻倍；按秒计费，每次启动最少 60 秒
- ⭐⭐ [Warehouse Considerations](https://docs.snowflake.com/en/user-guide/warehouses-considerations) — Scale up（变大，提升单条复杂查询）vs Scale out（多集群 multi-cluster，提升并发）
  - 性质相近（homogeneous）的查询放同一仓库，负载不同就用不同仓库（加载 vs 报表 → Q81）
  - 仓库缓存在挂起（suspend）时被清空，所以挂起后第一条查询会变慢；AUTO_SUSPEND 建议设得低（5～10 分钟以内），但要配合查询间隔（Q82 / Q84）
- ⭐⭐ [Queries too large to fit in memory](https://docs.snowflake.com/en/user-guide/performance-query-warehouse-memory) — Spilling 解法：加大仓库 larger warehouse / 分小批处理 in smaller batches（Q70）
  - increase clusters 是高并发相关，非 spilling 内存溢出
- ⭐⭐ [Understanding compute cost](https://docs.snowflake.com/en/user-guide/cost-understanding-compute)
- 📝 [Q70](题库.md#q70) 减少内存溢出 Spilling（主归属 S6-71 SQL Tuning；用「加大仓库」解）
- 📝 [Q81](题库.md#q81) 按负载拆分仓库

- [x] **62. Virtual Warehouse State & Properties**
- ⭐⭐⭐ [Working with Warehouses](https://docs.snowflake.com/en/user-guide/warehouses-tasks) — Started / Resuming / Suspended（文档里没有 Resizing 这个状态，调整尺寸是一个操作）；AUTO_SUSPEND、AUTO_RESUME、STATEMENT_TIMEOUT 等属性
- ⭐⭐ [CREATE WAREHOUSE](https://docs.snowflake.com/en/sql-reference/sql/create-warehouse) — 以下属性的定义和默认值在这页（Working with Warehouses 页不列属性）
  - **状态**：Started（运行中，计费）/ Suspended（已暂停，不计费）/ Resuming（启动中）；运行中调整大小**不影响正在执行的语句**，新资源就绪后用于排队中和之后的语句。❌❌ **S5 小测试 Q7**（12-18 重做又错）：不会中止、不会中止后重跑、不会挂起等待（Udemy 把这题归在 66 讲）
  - **AUTO_SUSPEND**：空闲多少秒后自动暂停（默认 600 秒）；设 0 或 NULL = 永不暂停（官方不推荐）。暂停会清空仓库本地缓存，太短会丢缓存、频繁重启（每次启动最少按 60 秒计费）（Q82）
  - **AUTO_RESUME**：有查询提交时是否自动启动（默认 TRUE）；FALSE 时必须手动 `ALTER WAREHOUSE ... RESUME`。❌❌ **S5 小测试 Q4**（12-18 重做又错）：取值类型是 **BOOLEAN**（TRUE / FALSE），别和 AUTO_SUSPEND（数字，空闲秒数）混
  - **STATEMENT_TIMEOUT_IN_SECONDS**：单条语句最长运行时间，超时自动取消（默认 172800 秒 = 2 天）；可在账户 / 用户 / 会话 / 仓库级设置，仓库和会话都设时取**较小的非零值**
  - **STATEMENT_QUEUED_TIMEOUT_IN_SECONDS**：语句最长排队等待时间，超时取消（默认 0 = 不限制）
  - **INITIALLY_SUSPENDED**：创建后是否直接处于暂停状态（默认 FALSE，即创建后立即启动）。❌ **S5 小测试 Q6**：别和 AUTO_RESUME（提交语句时自动启动）、AUTO_SUSPEND（空闲多少秒后暂停）混
- 📝 [Q82](题库.md#q82) / [Q84](题库.md#q84) / [Q111](题库.md#q111) 仓库缓存（挂起后清空）（还需 S6-72 Caching；Q84、Q111 主归属 S6-72）

- [ ] **63. Virtual Warehouse Overview - Hands-on**（实操：创建、调整仓库；复习 60～62 讲文档即可）

### 监控 Resource Monitors（64～65 讲）
- [ ] **64. Resource Monitors**
- ⭐⭐⭐ [Resource monitors](https://docs.snowflake.com/en/user-guide/resource-monitors) — 设 credit 配额，达到阈值时通知 / 挂起；账号级或仓库级
- 📝 [Q37](题库.md#q37) Budgets（S2-31，学完本讲可做）
- 📝 [Q38](题库.md#q38) Budget vs Resource Monitor（S2-31，学完本讲可做）
- ⭐⭐ [Budgets](https://docs.snowflake.com/en/user-guide/budgets) — 对比 Resource Monitor 用

  **Resource Monitor vs Budget（Account / Custom）**

  | 维度 | Resource Monitor | Budget（Account / Custom） |
  |---|---|---|
  | **监控对象** | **只管用户自建的 warehouse**（user-managed warehouses） | Account budget 管整个账号；**Custom budget 管你指定的一组对象**，可以是 warehouse、database、schema、table、pipe、task、MV、compute pool 等，**也能按 object tag 归组** |
  | **Serverless 功能** | ❌ **不能追踪** Snowpipe、Auto-clustering、MV 维护、Serverless task、Search Optimization 等 | ✅ **包含 serverless 功能的花费** |
  | **作用级别** | 账号级（一个账号最多一个）或仓库级（一个 RM 可以管多个仓库，但一个仓库只能挂一个 RM） | 账号级一个 account budget，另外可以建多个 custom budget |
  | **周期** | 可以选 Daily / Weekly / Monthly / Yearly / Never，也能自定义起止时间 | **只有月度**，每月 1 日 00:00 UTC 重置 |
  | **额度单位** | Credit quota | 每月 spending limit（以 credit 计） |
  | **触发方式** | 按**实际已用量**达到阈值触发（例如用到 80%、100%） | 按**预测值（projected/forecast）**判断，预计会超支时提前通知 |
  | **能做的动作** | Notify；Notify & Suspend（等正在跑的查询完成后挂起）；Notify & Suspend Immediately（取消正在跑的查询并挂起）。**能直接挂起仓库** | 主要是**通知**：邮件、云消息队列（SNS / Event Grid / Pub/Sub）、Webhook（Slack / Teams 等）（官网新加的「调用存储过程做自定义动作」2026-02 才发布，不考） |
  | **谁能创建** | 只有 **ACCOUNTADMIN**（可以把 MONITOR / MODIFY 权限授给其他角色） | Custom budget 可以由拥有相应权限的非 ACCOUNTADMIN 角色创建 |
  | **自身成本** | 不额外收费 | 本身会消耗少量 serverless credit |

  - 记法：**RM 是"刹车"**（只管 warehouse，按实际用量到阈值后能直接挂起仓库）；**Budget 是"预警仪表盘"**（覆盖范围更广，含 serverless、可以按 tag 归组，按月度预测提前通知）
  - 题眼：**Snowpipe / serverless / tag / forecast / projected → Budgets**；**suspend warehouse / credit quota / 阈值后挂起 → Resource Monitor**

- [ ] **65. Compute Monitoring & Resource Monitors - Hands-on**
- ⭐⭐ [Monitoring warehouse load](https://docs.snowflake.com/en/user-guide/warehouses-load-monitoring) — 查看仓库负载、排队；**有查询在排队（Queued）= 仓库过载**（Q71）
  - 对策：负载高或有排队 → 另开仓库分流，或调整多集群 multi-cluster 设置加集群 cluster；负载低但慢 → 加大仓库
- ⭐⭐ [QUERY_HISTORY view](https://docs.snowflake.com/en/sql-reference/account-usage/query_history) — `QUEUED_OVERLOAD_TIME`：因仓库负载（并发）排队的时间
- 📝 [Q110](题库.md#q110) QUEUED_OVERLOAD_TIME
- 📝 [Q71](题库.md#q71) 判断仓库过载（排队）

### 扩展与新仓库类型 Multi-cluster / Gen2 / Snowpark-optimized Warehouses（66～68 讲）
- [x] **66. Multi-cluster Warehouses**
- ⭐⭐⭐ [Multi-cluster Warehouses](https://docs.snowflake.com/en/user-guide/warehouses-multicluster) — 需 Enterprise 及以上
  - 用途：提升并发 concurrency（并发用户和查询多、出现排队）；单条慢查询、数据加载靠加大仓库

  | 项目 | 选项 | 说明 |
  |---|---|---|
  | **集群数量 number of clusters 参数** | `MIN_CLUSTER_COUNT` / `MAX_CLUSTER_COUNT` | 设置集群数量 number of clusters 的下限和上限 |
  | **模式** | Maximized Mode | MIN = MAX，所有集群 cluster 一直运行 |
  | | Auto-scale Mode | MIN < MAX，根据负载自动增减集群 cluster |
  | **扩展策略 Scaling Policy**（`SCALING_POLICY`，只在 Auto-scale 模式下生效） | Standard scaling policy（默认） | 一出现排队就加集群 cluster，优先避免排队 |
  | | Economy scaling policy | 预计新集群 new cluster 能忙满 6 分钟才启动；剩余工作不足 6 分钟就关闭。省 credit，但可能排队 |

  **速记：看场景选配置**（Q79）
  - 并发高、有高峰低谷 → Auto-scale mode + Standard scaling policy
  - 省 credit、可以接受一些排队 → Auto-scale mode + Economy scaling policy（🎯 官方样题 3：「等几秒可以接受」「集群越少越好」→ Economy；干扰项是 Standard，或者 Economy 配上错的理由，比如扯到 MIN_CLUSTER_COUNT）
  - 并发高而且一直稳定（MIN = MAX）→ Maximized Mode
  - 单个查询慢、数据加载 → Scale up（加大仓库规格）

  **❌ S5 小测试错题**
  - Q9：`MIN_CLUSTER_COUNT` = 多集群仓库 multi-cluster warehouse **最少由几个集群 cluster 组成**（默认 1），`MAX_CLUSTER_COUNT` = 最多几个。管的是集群数 number of clusters，不是节点数，也不是「排队多少条才扩展」
  - Q7（调整尺寸不影响正在跑的查询）Udemy 归在本讲，知识点记在 62 讲「状态」那一行

- 📝 [Q68](题库.md#q68) Economy 扩展策略
- 📝 [Q79](题库.md#q79) 多集群 multi-cluster Auto-scale + Standard
- 📝 [Q83](题库.md#q83) MIN/MAX_CLUSTER_COUNT

- [x] **67. Warehouse Generation [COF-C03]**
- ⭐⭐ [Gen2 standard warehouses](https://docs.snowflake.com/en/user-guide/warehouses-gen2) — Gen2 是标准仓库的升级版（更快的硬件 + DELETE/UPDATE/MERGE、表扫描优化）；Gen1 ⇄ Gen2 可用 ALTER WAREHOUSE 互转；仅标准仓库，不适用 Snowpark-optimized
  - 官网现在写的「不指定就默认 Gen2」「新建仓库默认开启 QAS」都是 2026-06 起的行为变更，GA 不满 6 个月，不考

- [x] **68. Snowpark Optimized Warehouses [COF-C03]**
- ⭐⭐ [Snowpark-optimized warehouses](https://docs.snowflake.com/en/user-guide/warehouses-snowpark-optimized) — 单节点内存更大（默认是标准仓库的 16 倍），适合 ML 训练等内存密集型 Snowpark 工作负载，或依赖特定 CPU 架构（x86）的负载
  - `RESOURCE_CONSTRAINT`是对内存和CPU架构做进一步控制：MEMORY_1X（16GB，最小 XS）/ **MEMORY_16X（256GB，默认，最小 M）**；每种都有 `_x86` 版本（MEMORY_64X 还是预览，不考）
  - 创建和恢复比标准仓库慢
  - ❌❌ **S5 小测试 Q5**（12-18 重做又错）：和标准仓库的区别 = **More memory**（每个节点内存更大）。不是更便宜（Service Consumption Table：默认 MEMORY_16X 是同尺寸 Gen1 标准仓库的 1.5 倍，M 是 6 对 4；MEMORY_1X 和标准仓库一样），不是 SQL 更快，也不是并发更高（并发靠多集群 multi-cluster）

### 加速 Query Acceleration Service（69 讲）
- [x] **69. Query Acceleration Service (QAS)**
- ⭐⭐⭐ [Query Acceleration Service](https://docs.snowflake.com/en/user-guide/query-acceleration-service) — 给单个很耗资源的查询临时加算力。把部分扫描、过滤卸载到 serverless 计算，减轻离群查询（outlier）影响
  - 适合：大扫描 + 选择性过滤（selective filter）/ 聚合（aggregation）；大扫描 + 插入/复制大量新行（INSERT、COPY）（Q63）
  - 常见不适用：分区（partitions）太少、过滤选择性不够、GROUP BY 基数过高、阻止加速的 LIMIT 子句（LIMIT clause，系统自动判断）、SEQ/RANDOM 等非确定性函数
  - `ENABLE_QUERY_ACCELERATION = TRUE`；`QUERY_ACCELERATION_MAX_SCALE_FACTOR`：仓库大小倍数，默认 8，0 = 无上限
  - Enterprise+；按秒计 serverless credit，与仓库分开计费
  - 判断适用：`SYSTEM$ESTIMATE_QUERY_ACCELERATION`、`QUERY_ACCELERATION_ELIGIBLE` 视图
- 📝 [Q63](题库.md#q63) Query Acceleration Service 适用查询
- 📝 [Q88](题库.md#q88) Query Acceleration Service

### 小测试
- [x] **S5 小测试**（10 题，题目和解析在 [小测试.md](小测试.md)）：第一次 4/10。错的 Q1 / Q4 / Q5 / Q6 / Q7 / Q9 已在 60 / 62 / 66 / 68 讲标 ❌

### 其他
- 📝 [Q33](题库.md#q33) SYSADMIN 权限范围（S4，还需 S5：SYSADMIN 创建仓库）

## セクション6: Performance Concepts: Query Optimisation

按课程每一讲对应官方文档（70～78 讲共 9 讲 + 小测试 4）。题目按讲次归属是根据课程标题和文档内容推测的（没看视频），看完如发现不符再调整。本章 21 题已逐题对照官方文档核对（2026-11-25），讨论版 PDF 里这些题都没有争议票。

### 📌 考试说明对照

依据 [SnowProCoreStudyGuideC03.pdf](SnowProCoreStudyGuideC03.pdf)（官方 Exam Study Guide，Last Updated: July 8, 2026）。本章对应 **Domain 4.0 Performance Optimization, Querying, and Transformation**（占 21%）的 4.1～4.3。下面的内容都按官方文档核对过（2026-11-26，2026-12-01 又逐条核对一遍），没有题的考点也写了。

| 考点（考试说明原文） | 本章位置 |
|---|---|
| **4.1 Evaluate query performance** | |
| Query Performance Tuning → Query Profile/Query insights：Bytes spilled to storage、Inefficient pruning、Exploding joins、Queuing | 70～71 讲（Queuing 另见 S5-65） |
| SNOWFLAKE.ACCOUNT_USAGE views：Query attribution、Query history | 70 讲 |
| Workload management best practices：Grouping similar workloads | S5-61（Q81） |
| **4.2 Optimize query performance** | |
| Query acceleration service | S5-69 |
| Search optimization service | 78 讲 |
| Clustering keys | 75～77 讲 |
| Materialized views | 74 讲 |
| **4.3 Use Snowflake caching**：Query result cache、Metadata cache、Warehouse cache | 72～73 讲 |

- 4.4 Perform data transformation techniques（Structured / Semi-structured / Unstructured、Aggregate functions、Applying SQL for query optimization、Window functions）：Semi-structured 在 S7 的 90～94 讲，其余归 S8
- Domain 1.5 里的 Micro-partitions、Data clustering、Materialized 视图，本章 74～75 讲也会讲到

### 📌 速记：看题眼选功能

| 题眼 | 选 | 题 |
|---|---|---|
| 找出最耗时的操作（operator） | Query Profile（Most Expensive Nodes） | Q65 |
| 验证剪枝效果 | Query Profile 的 Statistics（Partitions scanned / total） | Q69 |
| 找慢查询的优化建议（ACCOUNT_USAGE 视图） | QUERY_INSIGHTS | Q61 |
| ACCOUNT_USAGE 查不到刚跑完的查询 | 有延迟（QUERY_HISTORY 最长 45 分钟） | Q36 |
| Join 输出行数远多于输入 | Exploding join / 笛卡尔积 → 检查 join 条件 | Q73 / Q90 |
| 内存溢出（spilling） | 加大仓库 larger warehouse / 分小批处理 in smaller batches | Q70 |
| 查询在仓库队列里排队（Queuing） | 仓库过载（QUEUED_OVERLOAD_TIME；Query insight 也会提示排队太久）→ 多集群 multi-cluster 加集群 cluster 或另开仓库分流（S5-65） | Q71 / Q110 |
| `SELECT COUNT(*)` | 元数据（Metadata-based Result，不用仓库） | Q89 |
| 同一查询，换用户、换仓库再跑 | Result cache + 元数据 | Q87 |
| 数据不变、定期重跑，什么时候变慢 | 数据一变 result cache 就作废 | Q109 |
| 仓库挂起后第一条查询慢 | 仓库缓存被清空 | Q84；对策调大 AUTO_SUSPEND → Q82 |
| 没挂起、隔几分钟重跑变快 | 仓库缓存还在 | Q111 |
| 结果小、计算重、基表少变、只用一张表 | Materialized View | Q76 |
| 聚合查询快速取结果 | Materialized View + Dynamic Table | Q64 |
| 按某列过滤或排序（ORDER BY / GROUP BY） | Clustering（clustering key） | Q92 |
| 优化"存储"（数据物理排列） | Automatic Clustering | Q66 |
| 大表、高基数列上的点查（point lookup） | Search Optimization Service | Q72 / Q93 |
| 单个复杂查询要临时加算力 | QAS（S5-69） | Q88 |
| 范围查询、不等式过滤 | Automatic Clustering | — |
| 每条查询花了多少 compute credit、按用户 / 部门分摊 | QUERY_ATTRIBUTION_HISTORY（+ QUERY_TAG / object tag） | — |

**版本：** Materialized View、Search Optimization Service、QAS 都要 **Enterprise 及以上**；Automatic Clustering **Standard 版就有**（Optimizing storage 页："Available in Standard Edition of Snowflake."）。

### 总览
- ⭐⭐⭐ [Performance Optimization 总览](https://docs.snowflake.com/en/guides-overview-performance) — 下面分 Exploring execution times、Optimizing query performance、Optimizing warehouses、Optimizing storage 等几块

### 分析工具与 SQL 调优 Query Profile / Optimizing Query Performance（70～71 讲）
- [x] **70. Query performance analysis tools - Hands-on**
- ⭐⭐⭐ [Monitor query activity with Query History](https://docs.snowflake.com/en/user-guide/ui-snowsight-activity) — Snowsight 的 Query History 和 Query Profile 说明都在这一页
  - **Query Profile**：一条查询的执行计划和每个 operator 的统计
    - **Query Insights**：问题和建议
    - **Most Expensive Nodes**：最耗时的 operator，从高到低排
    - **Profile Overview**：时间花在哪类处理（processing / operation）上（CPU、磁盘 IO、网络等）
    - **Statistics**：扫描量、缓存比例、Pruning（Partitions scanned / total）、Spilling（溢出到本地 / 远程）
    - **Attributes**：所选 operator 的详情
  - Q65 干扰项：QUERY_HISTORY 视图只到"整条查询"这一级，看不到 operator；WAREHOUSE_LOAD_HISTORY 看的是仓库负载
- ⭐⭐ [Exploring execution times](https://docs.snowflake.com/en/user-guide/performance-query-exploring) — ACCOUNT_USAGE 视图不会在查询跑完后马上更新：QUERY_HISTORY 最长 45 分钟、WAREHOUSE_LOAD_HISTORY 最长 3 小时；Information Schema 比 ACCOUNT_USAGE 更新得快（Q36）
- ⭐⭐ [Query insights](https://docs.snowflake.com/en/user-guide/query-insights) / [QUERY_INSIGHTS view](https://docs.snowflake.com/en/sql-reference/account-usage/query_insights) — 有影响性能的情况时，Snowflake 自动给出说明和改进建议；Snowsight 里能看，也能查 ACCOUNT_USAGE.QUERY_INSIGHTS（Q61）
  - 例：exploding join、溢出到远程存储、在仓库队列里排太久
  - 也有**正面的** insight：过滤用到了 clustering key、查询受益于 search optimization
  - Q61 干扰项：QUERY_ATTRIBUTION_HISTORY = 单条查询花了多少计算成本；QUERY_ACCELERATION_HISTORY = 被 QAS 加速过的查询和消耗的 credit；ACCESS_HISTORY = 谁读写了哪些数据（S4-55）
- ⭐⭐ [QUERY_HISTORY view](https://docs.snowflake.com/en/sql-reference/account-usage/query_history) — 每条查询一行，保留 365 天（Information Schema 的 QUERY_HISTORY 表函数只能查最近 7 天）。能看到溢出量、扫描分区数 / 总分区数（剪枝）、从仓库缓存读的比例、排队时间（分三种：仓库过载、等仓库启动或调整大小、等仓库修复）等性能信息
- ⭐⭐ [QUERY_ATTRIBUTION_HISTORY view](https://docs.snowflake.com/en/sql-reference/account-usage/query_attribution_history) / [Attributing cost](https://docs.snowflake.com/en/user-guide/cost-attributing) — 每条查询在仓库上花了多少 compute credit（C03 新增考点）
  - **不含**：仓库空闲时间（idle time）、Cloud Services、存储、数据传输、serverless 功能、AI 服务的费用
  - 按部门 / 项目分摊成本：**object tag** 打在仓库、用户上；同一个应用替多个部门跑查询时，用 **query tag**（QUERY_TAG 会话参数）区分
- 📝 [Q36](题库.md#q36) ACCOUNT_USAGE 延迟（S4-55 也讲过延迟）
- 📝 [Q61](题库.md#q61) QUERY_INSIGHTS
- 📝 [Q65](题库.md#q65) Query Profile 找最耗时操作　❌ **小测试第 59 题**错选 QUERY_HISTORY

- [x] **71. SQL Tuning SQL 调优**
- ⭐⭐⭐ Query Profile 的 **Common query problems identified by Query Profile** 一节（在上面 Query History 那一页）— 考试说明点名的 Exploding joins、Bytes spilled、Inefficient pruning 都在这里：

  | 问题 | Query Profile 里的表现 | 对策 |
  |---|---|---|
  | **Exploding joins** | Join operator 输出的行数比输入多很多（常差几个数量级），通常 **Join operator 也很耗时**（consuming a lot of time）。原因：没写 join 条件，变成笛卡尔积（Cartesian product）；或一条记录匹配到另一张表的多条记录 | 补上或改正 join 条件（Q73 / Q90） |
  | **Queries too large to fit in memory** | 内存不够，先溢出到本地磁盘，还不够再溢出到远程存储（更慢） | 加大仓库 larger warehouse / 分小批处理 in smaller batches（Q70） |
  | **Inefficient pruning** | TableScan 的 Partitions scanned 接近 Partitions total | 见 75～77 讲 Clustering（Q69） |

- ⭐⭐⭐ [Queries too large to fit in memory](https://docs.snowflake.com/en/user-guide/performance-query-warehouse-memory) — 文档给的对策只有两条：用更大的仓库（内存和本地存储更多）、分小批处理数据
  - Q70 干扰项 C 容易混：increase clusters 是高并发相关，非 spilling 内存溢出（多集群 multi-cluster 加的是集群数量 number of clusters，不会给单条查询更多内存）；挂起再恢复、加 clustering key 文档都没提
- 📝 [Q73](题库.md#q73) / [Q90](题库.md#q90) Exploding Join：都是缺 join 条件造成的笛卡尔积
- 📝 [Q70](题库.md#q70) 减少内存溢出 Spilling（还需 S5-61）　❌ **小测试第 60 题**错选加集群（加集群管并发，不给单条查询更多内存；正确做法：加大仓库或分小批）

### 缓存 Caching（72～73 讲）
- [x] **72. Caching**

  **三种缓存**

  **Cloud Services 层**

  | 缓存 | 存什么 | 有效期 / 失效 | 题 |
  |---|---|---|---|
  | **元数据（课程和考试说明都叫 Metadata cache）** | 微分区（micro-partition）元数据：range of values（每列值的范围）、number of distinct values（不同值的个数）、properties for optimization and efficient query processing（用于优化和高效查询的其他属性） | 一直可用 | `SELECT COUNT(*)` 直接由元数据算出，Query Profile 显示 **Metadata-based Result** operator，不经过仓库（Q89） |
  | **Result cache**（Persisted query results） | 查询结果（有严格的复用条件） | 保留 24 小时；每被复用一次就重新计 24 小时，最长到首次执行后 31 天；基础数据一变就不能再用 | Q87 / Q109 |

  **Query Processing 层**（计算层 / 虚拟仓库 virtual warehouse）

  | 缓存 | 存什么 | 有效期 / 失效 | 题 |
  |---|---|---|---|
  | **Warehouse cache**（本地磁盘缓存） | 从存储读进来的表数据 | 只给同一个仓库上的查询用；仓库挂起（suspend）就清空 | Q84 / Q111 / Q82 |

  - "所在层"是课程的讲法。文档能核到的是：元数据由 Cloud Services 管理；result cache 的复用条件里没有"同一仓库"这一条；仓库缓存只给同一仓库的查询用
  - "Metadata cache"是课程和考试说明（4.3）的叫法，官方文档里没有这个词。文档的说法是 Metadata-based Result："A query whose result is computed based purely on metadata, without accessing any data. These queries are not processed by a virtual warehouse."

  **Result cache 复用条件**（文档写明满足了也不保证一定复用）
  - 新查询和之前的**完全一样**：大小写不同、用了表别名都不行
  - 查询涉及的表数据没有变 table data has not changed；表的微分区 micro-partitions 也没有变（比如因为别的数据变动被重新聚类 reclustered 或合并 consolidated）
  - 之前的结果还在（没过期）
  - 当前角色有需要的权限：SELECT 要对用到的所有表有权限（所以换个用户也能用，只要角色有权限）
  - 影响结果的配置选项没有变
  - 不含非确定性函数（如 RANDOM、UUID_STRING、RANDSTR）和外部函数
  - 开关：`USE_CACHED_RESULT` 参数，默认开启，可在账号 / 用户 / 会话级关掉（测某张表性能时用）

  **Q87 推理**：换了仓库 → 仓库缓存用不上；换了用户但角色有权限 → result cache 能用；元数据始终能用。
  **Q109 推理**：每 8 小时跑一次 → 每次复用都把 24 小时重新计，结果一直有效；第 30 天加载新数据 → 数据变了，结果作废，查询变慢。31 天上限这里用不到，因为数据先变了。

  **仓库缓存与 AUTO_SUSPEND**
  - 缓存大小由仓库的计算资源决定；挂起时清空，恢复后头几条查询会慢一些，跑得越多缓存越完整（Q84）
  - 取舍：挂起省 credit vs 保住缓存。Optimizing the warehouse cache 页建议 BI / SELECT 类仓库的 auto-suspend **至少 10 分钟**；Warehouse Considerations 页又说一般设低一点（5 或 10 分钟以下）。两页都是官方说法，做题看场景：查询间隔比 AUTO_SUSPEND 长、挂起后第一条慢 → 调大 AUTO_SUSPEND（Q82）
  - Q111：AUTO_SUSPEND = 1800（30 分钟），10 分钟后重跑时仓库还没挂起，第一次读的数据还在仓库缓存里

- ⭐⭐⭐ [Using Persisted Query Results](https://docs.snowflake.com/en/user-guide/querying-persisted-results) — 结果缓存：24 小时、最长 31 天、复用条件、USE_CACHED_RESULT
- ⭐⭐⭐ [Optimizing the warehouse cache](https://docs.snowflake.com/en/user-guide/performance-query-warehouse-cache) — 仓库缓存、挂起清空、AUTO_SUSPEND 建议
- ⭐⭐ [Monitor query activity with Query History](https://docs.snowflake.com/en/user-guide/ui-snowsight-activity) — 里面 Query Profile 的 Metadata operators 有 Metadata-based Result（例子就是 `SELECT COUNT(*)`）
- ⭐ [Warehouse Considerations](https://docs.snowflake.com/en/user-guide/warehouses-considerations) — 缓存那一节（S5-61 已列）
- 📝 [Q89](题库.md#q89) Metadata Cache（COUNT(*)）　❌ **小测试第 65 题**错选全表扫描
- 📝 [Q87](题库.md#q87) 三种缓存
- 📝 [Q109](题库.md#q109) Result Cache 失效时机　❌ **小测试第 66 题**错选 24 小时（每 8 小时复用一次就续期，到第 30 天数据变了才失效）
  - ❌ **S6 小测试 Q9**（12-09）：Result cache **最少**保留 **24 小时**（时长不能改）。和 Q109 别混：Q109 问一直复用时什么时候失效，这题问最少多久
- 📝 [Q84](题库.md#q84) / [Q82](题库.md#q82) / [Q111](题库.md#q111) 仓库缓存（挂起后清空）：Q84 挂起后第一条查询慢；Q82 对策是调大 AUTO_SUSPEND（主归属 S5-62）；Q111 还没挂起，缓存还在
  - ❌ **小测试第 63 题**（Q84）错选"预编译版本"：缓存只有三种，没有这个说法

- [x] **73. Caching - Hands-on**（实操；文档同 72 讲）

### Optimizing storage for performance①物化视图 Materialized Views（74 讲）
- [x] **74. Materialized Views**
- ⭐⭐⭐ [Working with Materialized Views](https://docs.snowflake.com/en/user-guide/views-materialized) — 需 **Enterprise**
  - **Materialized view 定义**：用视图定义里的 SELECT 从**基表 base table** 预先算好、存起来备用的数据集（"a pre-computed data set derived from a query specification ... and stored for later use"）。因为结果是预先算好的，查 MV 比直接查 base table 快
    - **Base table**：定义 MV 的那张表（"the table on which the view is defined"）。MV 只能有一张 base table；base table 一变，Snowflake 就在后台更新 MV
  - **特别适合**（Q76 题干的几条就出自这里）：结果的行或列比基表少很多；结果需要大量计算；查询的是外部表；基表不常变
  - **该建 MV 而不是普通视图**：结果不常变 + 经常被用 + 查询很耗资源（三条都满足）
  - **该用普通视图**（任一条成立）：结果经常变；结果不常用（相对变化的频率）；查询不耗资源，重跑不贵
  - **限制**（文档说是 current limitations，以后可能放宽）
    - 只能查**一张表**，不能 join（包括 self-join）。❌ **S6 小测试 Q2**：MV 定义里最多引用 **1** 张表（选 Unlimited 是把它当成普通视图了）
    - **不能查**另一个 materialized view 或普通视图（non-materialized view）；外部表可以查，而且是适合场景
    - **定义里不能有**：UDF、window functions、HAVING、ORDER BY、LIMIT 等
    - 函数必须是确定性的（deterministic），比如不能用 CURRENT_TIMESTAMP
  - **维护**：Snowflake 在后台自动维护，用的是 Snowflake 提供的计算资源（按 serverless 费率，按秒计费），所以会有额外费用；结果本身也占存储
  - **数据总是最新的**：不管基表有多少 DML，查到的都是最新数据，后台维护没跟上时由 Snowflake 在查询时补上
  - 能加速昂贵的聚合、投影、选择操作；优化器会自动改写查询去用 MV，SQL 里不用写 MV 的名字
  - MV 可以有自己的 clustering key（想要多个 cluster key，可以建多个 MV）；MV 也可以是 secure view
- ⭐⭐ [Decision guide for dynamic tables](https://docs.snowflake.com/en/user-guide/dynamic-tables/decision-guide) — MV、Dynamic Table、Streams + Tasks 怎么选（文档 Decision table 里的首选 Preferred）：

  | 首选 | 一句话（文档的 "If you need X, use Y"） | 场景 |
  |---|---|---|
  | **Dynamic Table** | 要**声明式** SQL 管道（只写要什么结果） | 带 join / 聚合的 SQL 管道；多步管道（bronze / silver / gold） |
  | **Streams + Tasks** | 要**过程式**逻辑（自己写每一步）或自定义编排 | 存储过程、IF/ELSE、循环；MERGE / upsert；API 集成；自定义调度；UDF / UDTF / Snowpark |
  | **Materialized View** | 要**单表查询加速**：目的是读得快，不是建管道 | 数据一直最新、没有延迟；优化器自动改写查询去用 MV |

  - 增量处理变化的数据：声明式选 Dynamic Table，过程式选 Streams + Tasks（文档两个都标首选）

- 📝 [Q76](题库.md#q76) Materialized View 适用场景（还需 S2-15）　❌ **小测试第 69 题**错选普通视图（每次重算，不加速）
- 📝 [Q64](题库.md#q64) MV / Dynamic Table 加速聚合（还需 S2-15、S2-26）
  - MV 那一项文档有原话；Dynamic Table 那一项文档没有直接说"能加速聚合查询"，依据是 DT 存的是预先算好的结果，决策指南也把它列为"带聚合的管道"首选

### Optimizing storage for performance②Automatic Clustering 自动聚类（75～77 讲）
- [x] **75. Clustering 聚类**
- ⭐⭐⭐ [Micro-partitions & Data Clustering](https://docs.snowflake.com/en/user-guide/tables-clustering-micropartitions)
  - **微分区 Micro-partitions**：每个 50～500 MB（未压缩），列式存储，各列分开存
    - 自动划分，用户不能定义、不能改大小；不可变（immutable），数据修改时只重写受影响的微分区，旧的留给 Time Travel 和 Fail-safe（S2-8）
    - 别和重新聚类 reclustering 混：两者都是生成新的微分区替换旧的。数据修改是因为内容变了；reclustering 是按 clustering key 把相似数据重排到一起，为了改善剪枝 pruning（76 讲）
  - **每个微分区 micro-partition 存的元数据**：每列值的范围（range of values，即每列的最小值 / 最大值）、不同值的个数（number of distinct values），以及其他用于优化的属性（Q91）
  - **Pruning（剪枝）**：查询时根据元数据跳过不需要的微分区 micro-partitions
  - **微分区和聚类的关系**：微分区是存数据的单位；聚类 data clustering 说的是相近的值是不是集中在少数几个微分区里
    - 微分区按数据插入/加载的顺序自动切分（"using the ordering of the data as it is inserted/loaded"）。数据通常本来就按日期、地区这类自然维度有序（natural dimensions），按这个顺序加载，聚类自然就好
      - ❌❌ **S6 小测试 Q3**（两次都错，12-01 / 12-09）：natural clustering = **数据在微分区之间的分布**（distribution of data among micro-partitions），由加载顺序决定。不是微分区大小、加载频率，也不是一个值在一个微分区里出现几次
    - 加载时每个微分区都会记下聚类元数据 clustering metadata，查询时靠它剪枝 pruning。聚类好 → 每个微分区的值范围窄、互相重叠少 → 能跳过的微分区多
      - Snowflake 按**每张表**维护的聚类元数据（"clustering metadata for the micro-partitions in a table"）：微分区总数、互相重叠的微分区数、重叠深度
      - ❌❌ **S6 小测试 Q4**（两次都错）：**不维护**「跨表 across tables 的平均重叠」。聚类元数据都是一张表内部的，看到 across tables 就排除
    - 乱序加载或 DML 多了，相近的值会散到很多微分区，重叠变多 → clustering depth 变大、剪枝变差 → 这时才考虑定义 clustering key（76 讲）
  - **Clustering depth**：指定列上重叠微分区 overlapping micro-partitions 的平均深度（≥1）。**越小越好**：重叠少，剪枝效率高；空表为 0；完全没有重叠叫 constant state（Q80）
    - 可以直接理解成：**查一个值，平均要扫几个微分区**。所以越小越好
    - Clustering depth 不是判断聚类好坏 well-clustered 的绝对或精确标准（not an absolute or precise measure），**查询性能才是最好的判断依据**（query performance is the best indicator）
    - 真实的大表里，所有微分区都达到 constant state 既不太可能，也不必要（neither likely nor required）
  - 用途：判断一张大表要不要定义 clustering key
- ⭐⭐ [SYSTEM$CLUSTERING_INFORMATION](https://docs.snowflake.com/en/sql-reference/functions/system_clustering_information) — 看整张表的聚类情况 clustering information（包括 clustering depth）
- ⭐ [SYSTEM$CLUSTERING_DEPTH](https://docs.snowflake.com/en/sql-reference/functions/system_clustering_depth) — 只返回平均深度
- 📝 [Q80](题库.md#q80) Clustering Depth
- 📝 [Q91](题库.md#q91) 微分区元数据（主归属 S2-8，本讲补全）

- [x] **76. Automatic Clustering**
- ⭐⭐⭐ [Clustering Keys & Clustered Tables](https://docs.snowflake.com/en/user-guide/tables-clustering-keys)
  - **Clustering key 定义**：表里明确指定的几列（或基于列的表达式），让数据集中放在相同的微分区 micro-partitions 里（"explicitly designated to co-locate the data in the table in the same micro-partitions"）。定义了 clustering key 的表叫 **clustered table**
    - ❌❌ **S6 小测试 Q7**（两次都错，12-01 / 12-09）：可以是**一列或多列 / 表达式**（"one or more table columns/expressions"）。手动按关键列排序再重新插入又麻烦又贵，定义 clustering key 后由 Snowflake 自动做
  - **好处**（对很大的表）：剪枝 pruning 跳过不符合过滤条件的数据，扫描更快；列的压缩效果比没聚类的表 tables with no clustering 好
  - **哪些查询受益**：按 clustering key 过滤或排序的查询；排序包括 ORDER BY、GROUP BY 和部分 join（Q92）
  - **什么时候定义**：查询比预期慢或越来越慢、clustering depth 很大
  - **适合的表**（要同时满足）：表很大（通常几个 TB）；查询是 selective 的或要排序；大部分查询能用上同一个 key。查询多、变动少的表最划算（queried frequently and do not change frequently）。clustering key 不是所有表都适合（not intended for all tables），因为初次聚类 initially clustering 和之后维护都有成本
    - ❌ **S6 小测试 Q6**：课程说推荐用于 **1TB 以上**的表（文档写的是 multiple terabytes，按数据量算，不按行数）
  - **怎么选 key**：一般最多 3～4 列（或表达式）；优先选 selective 过滤最常用的列（如日期），其次是 join 列
  - **基数**：要适中。太低（如布尔值）剪枝效果小；太高（如纳秒级时间戳）也不适合直接用，可以用表达式降低基数（如时间戳转成日期）。多列时按基数**从低到高**排
  - **Reclustering**：DML 会让表的聚类程度变差 less clustered，需要定期重新聚类 reclustering：删掉受影响的行，再按 key 分组重新插入
  - **成本**：重新聚类 reclustering 消耗 credit；旧微分区要留给 Time Travel 和 Fail-safe，所以存储费也会增加
- ⭐⭐⭐ [Automatic Clustering](https://docs.snowflake.com/en/user-guide/tables-auto-reclustering)
  - **是什么**：Snowflake 自动管理 clustered table 重新聚类 reclustering 的服务，在后台持续进行。给表定义 clustering key 就自动开启，不用别的操作。Standard 版就有
  - **Serverless**：消耗 credit，但不需要指定仓库；resource monitor 管不了这部分 credit
  - **只在有好处时才做**：定义 key 后不一定马上开始重新聚类 reclustering
  - **不阻塞 DML**（non-blocking DML）：重新聚类 reclustering 期间照常执行 DML
  - **暂停 / 恢复**：可以随时暂停，暂停期间不产生费用；**克隆**出来的表一开始是暂停的，要手动恢复（S9-107）
- ⭐⭐ [Optimizing storage](https://docs.snowflake.com/en/user-guide/performance-query-storage) — 在 Automatic Clustering、Search Optimization Service、Materialized View 之间怎么选，见 78 讲后面的对比表
- 📝 [Q92](题库.md#q92) Clustering 受益场景
- 📝 [Q66](题库.md#q66) Automatic Clustering
  - 表本身的数据怎么存

- [x] **77. Clustering & Pruning - Hands-on**
  - 看一条查询剪枝 pruning 好不好：Query Profile → TableScan operator → Statistics 面板的 **Partitions scanned** 和 **Partitions total**，扫描的比总数少得越多，剪枝 pruning 越好（Q69）
  - Q69 干扰项：`SYSTEM$CLUSTERING_INFORMATION` 看的是整张表的聚类情况 clustering information，不是某条查询实际扫了多少分区
- 📝 [Q69](题库.md#q69) Query Profile 看剪枝（Query Profile 在 70 讲已介绍）

### Optimizing storage for performance③搜索优化 Search Optimization Service（78 讲）
- [x] **78. Search Optimization Service**
- ⭐⭐⭐ [Search Optimization Service](https://docs.snowflake.com/en/user-guide/search-optimization-service) — 需 **Enterprise 及以上**
  - **适合**：大表上选择性很强的点查（selective point lookup）；还支持子串和正则、半结构化数据、地理空间等查询
  - **Search access path（搜索访问路径）**：SOS 建立并维护的持久数据结构，记录表中各列的值可能出现在哪些微分区里（Q93）。访问路径完全建好之前，查询不会变快
  - 开启：可以对整张表开，也可以只对指定列开，文档建议一般只对特定列开
  - 权限：开启要有表的 OWNERSHIP + 所在 schema 的 ADD SEARCH OPTIMIZATION；查询只要 SELECT
  - **成本**：存储（访问路径通常约为原表的 1/4）+ 计算（首次构建，加上数据变动后的维护，维护量大致和新增或修改的数据量成正比），按秒计费
- ⭐⭐ [Queries that benefit from search optimization](https://docs.snowflake.com/en/user-guide/search-optimization/queries-that-benefit) — 高基数的标准：过滤用到的列里至少有一列约 10 万个不同值以上；不支持 MV、外部表、临时表
- 📝 [Q72](题库.md#q72) Search Optimization Service（Clustering 不对：基数很高的列不适合直接做 clustering key）　❌ **小测试第 74 题**错选 Clustering
- 📝 [Q93](题库.md#q93) SOS Search Access Path

**Clustering / SOS / MV 怎么选**（[Optimizing storage for performance](https://docs.snowflake.com/en/user-guide/performance-query-storage)）

**一句话记**：Automatic Clustering 重排数据 → **少扫微分区**；SOS 另建 search access path → **少扫微分区**；MV 结果提前算好 → **少算**（MV 本身也存在微分区里，也能有自己的 clustering key，只是加速不靠剪枝）

| | Automatic Clustering 自动聚类 | Search Optimization | Materialized View |
|---|---|---|---|
| 做法 | 重排表本身的数据，不另建存储。即把相似数据存在一起，生成新的微分区 | 另建 search access path。即建优化过的数据结构 | 另存预先算好的结果 |
| 适合 | 按 cluster key 列过滤；**范围查询、不等式过滤** | 只返回少量行的**点查**（返回行多就改用 clustering）；子串 / 正则、半结构化字段、地理空间 | 频繁的重计算（聚合、分析半结构化数据）；查外部表 |
| 额外存储 | 基本没有（只可能多出 Fail-safe 存储） | 有 | 有 |
| 版本 | **Standard** 就有 | Enterprise+ | Enterprise+ |
| 个数 | 一张表只能有一个 cluster key | — | 可以建多个 MV，各自有 cluster key |

- 可以在同一张表上组合使用；但给已经聚类的表 clustered table 再加 SOS 或 MV，重新聚类 reclustering 会带动它们的维护，成本会更高
- 几种都可能有用时，文档建议先从 Automatic Clustering 或 SOS 开始；Automatic Clustering 范围最广，适合很多查询都按同几列过滤、join 或聚合

- [x] **小测试4: Performance Concepts: Query Optimization Quiz**（10 题，题目和解析在 [小测试.md](小测试.md)）：第一次 5/10（S5 是 4/10）。错的 Q2 / Q3 / Q4 / Q6 / Q7 已在 74 / 75 / 76 讲标 ❌；第二次（12-02）Q4 又错，标 ❌❌；第三次（12-09）7/10，Q3 / Q7 又错（❌❌），Q9 新错（❌，在 72 讲）

## セクション7: Data Loading & Unloading

按课程每一讲对应官方文档（79～94 讲共 16 讲 + 小测试5）。笔记是 Claude 按官方文档预写的草稿（2026-12-08 核对），看完每讲视频对照着改。题目按讲次归属是根据课程标题和文档内容推测的，看完如发现不符再调整。

### 📌 考试说明对照

依据 [SnowProCoreStudyGuideC03.pdf](SnowProCoreStudyGuideC03.pdf)。本章对应 **Domain 3.0 Data Loading, Unloading, and Connectivity**（占 18%）的 3.1、3.2，加上 Domain 4.4 的半结构化数据。

| 考点（考试说明原文） | 本章位置 |
|---|---|
| **3.1 Perform data loading and unloading** | |
| File formats | 84 讲（半结构化格式 90～91 讲） |
| Create and use stages：Internal stages、External stages、Server-side encryption、Directory tables | 81～82 讲（Directory tables 课程放在 S8-100 讲） |
| COPY INTO command | 83、85 讲（卸载 89 讲） |
| Error handling options | 83 讲 |
| **3.2 Perform automated data ingestion** | |
| Snowpipe | 86 讲 |
| Snowpipe streaming | 87～88 讲 |
| Streams、Tasks、Dynamic tables | S2-25/26 |
| Openflow | 考试说明写明全面 GA 前不考 |
| **3.3 Connectors and integrations** | |
| Storage integration | 81 讲 |
| Snowflake drivers、connectors | S2-29（Kafka connector 见 87 讲） |
| API integration、Git integration | S4 的 Git 笔记（Q44） |
| **4.4 Using data：Semi-structured** | 90～94 讲（Structured、Unstructured、聚合函数、窗口函数归 S8） |

### 📌 速记：看题眼选功能

| 题眼 | 选 | 题 |
|---|---|---|
| 文件只给一个用户用 | User stage `@~` | — |
| 文件只进一张表，但多人要用 | Table stage `@%表名` | — |
| 定期加载、多用户 / 多张表 | Named stage | — |
| 外部 stage 不想写云的密钥 | Storage integration | — |
| 本地 → 内部 stage / 内部 stage → 本地 | PUT / GET | — |
| 加载指定的几个文件，最快 | FILES | Q48 |
| 按文件名规律挑文件 | PATTERN（正则） | Q43 |
| 每天跑同一条 COPY，旧文件会怎样 | 跳过（load metadata 64 天） | Q47 |
| 已加载过的文件还要再加载 | FORCE = TRUE | — |
| 先检查文件有没有错，不加载 | VALIDATION_MODE | — |
| 加载之后查某次 COPY 的所有错误 | VALIDATE 函数 | Q41 |
| 单个超大文件加载慢 | 拆成 100～250 MB（压缩后）的小文件 | Q45 |
| 把某个字符串当成 NULL | NULL_IF | Q53 |
| 经常加载 / 卸载同一种格式 | Named file format | Q59 |
| 文件一到外部 stage 就自动加载 | Auto-ingest Snowpipe | Q54 |
| 行级、几秒内可查、不落文件 | Snowpipe Streaming | Q42 |
| 卸载成一个文件 | SINGLE = TRUE | Q51 |
| 卸载时带列名 | HEADER = TRUE | Q49 |
| 卸载 Parquet 时指定列类型 | SELECT 里 CAST / `::` | Q57 |
| JSON 文件外层是一个大数组 | STRIP_OUTER_ARRAY = TRUE | — |
| 把数组 / 嵌套对象展开成多行 | FLATTEN（+ LATERAL） | — |
| 按路径取值 | GET_PATH（`:` 是它的简写） | Q75 |
| 用键值对构造 JSON 对象 | OBJECT_CONSTRUCT | Q78 |

### 总览
- ⭐⭐⭐ [Load data into Snowflake](https://docs.snowflake.com/en/guides-overview-loading-data) — 加载相关文档的入口页
- ⭐⭐⭐ [Overview of data loading](https://docs.snowflake.com/en/user-guide/data-load-overview) — 几种加载方式（视频没有专门讲这张对比，各方式分散在 83 / 86 / 87 讲；考试 3.1、3.2 要）：

  | 方式 | 数据 | 算力 |
  |---|---|---|
  | **Bulk loading**（COPY INTO） | stage 里的一批文件 | 自己的仓库（COPY 时用当前仓库） |
  | **Snowpipe** | 文件一到 stage 就加载（持续加载） | serverless（Snowflake 提供） |
  | **Snowpipe Streaming** | 行（rows），不用先落成文件 | serverless |
  | **Kafka connector** | 读 Kafka topic 写进表 | 用 Snowpipe Streaming |

  - 格式：CSV / TSV 等分隔文件 + 半结构化的 JSON、Avro、ORC、Parquet、XML；压缩文件可以直接加载
  - 加载时能做简单转换（列重排、省略列、类型转换、截断，见 83 讲）；加载后再加工用 Dynamic Table 或 Stream + Task
  - 不加载、直接查外部存储里的文件：External table（S2-14）

### 导入和简单加载（79～80 讲）
- [ ] **79. Data Loading and Unloading Introduction**
- 视频只是本章目录，列了 6 个主题（Snowflake stages、Data loading methods、Data unloading methods、Semi-structured data loading 等），没有新知识点
- [ ] **80. Simple Data Loading Methods: INSERT & UI - Hands-on**
- ⭐⭐ [Load data using the web interface](https://docs.snowflake.com/en/user-guide/data-load-web-ui) — Snowsight 的加载向导：从本地电脑或已有 stage 加载；每个文件最大 **250 MB**，一次最多 **250 个文件**（更大更多用 Snowflake CLI）；要选一个仓库
- INSERT：用 SQL 一行行插入，适合少量数据；大批量用 COPY（83 讲）

### Stage（81～82 讲）
- [ ] **81. Stages**
- ⭐⭐⭐ [Choosing an internal stage for local files](https://docs.snowflake.com/en/user-guide/data-load-local-file-system-create-stage) — 三种Internal stage：

  | | 写法 | 特点 | 适合 |
  |---|---|---|---|
  | **User stage** | `@~` | 每个用户自动有一个；不能改、不能删；不能设 file format；不能授权 | 文件只给一个用户用 |
  | **Table stage** | `@%表名` | 每张表自动有一个，不是单独的对象；不能改、不能删；不能授权 | 文件只进一张表，但多人要用 |
  | **Named stage** | `@名字` | schema 里的数据库对象；可以授权给角色；可以设 file format | 定期加载、多用户 / 多张表（最灵活） |

- ⭐⭐⭐ [CREATE STAGE](https://docs.snowflake.com/en/sql-reference/sql/create-stage)
  - **External stage**：指向 S3 / GCS / Azure，不管账号在哪个云都能用；归档存储（如 Glacier）读不了
  - **Storage integration**：认证信息存在 integration 里，stage 不用写云的密钥或 token（3.3 考点）；公开的 bucket 不需要认证
  - Stage 上可以设 file format（默认 CSV）；copy options 不要写在 stage 上，写在 COPY 语句里
  - **Server-side encryption**：
    - 内部 stage：**SNOWFLAKE_FULL**（默认，客户端 + 服务端加密；Tri-Secret Secure 要用它）/ **SNOWFLAKE_SSE**（只有服务端加密；要用 pre-signed URL 访问文件时选它）；**建好以后不能改**
    - 外部 stage：S3 用 AWS_SSE_S3 / AWS_SSE_KMS / AWS_CSE，GCS 用 GCS_SSE_KMS，Azure 用 AZURE_CSE
- Directory tables 本讲没讲，在 S8-100 讲

- [ ] **82. Stages - Hands-on**
- ⭐⭐ [PUT](https://docs.snowflake.com/en/sql-reference/sql/put) / [GET](https://docs.snowflake.com/en/sql-reference/sql/get) / [LIST](https://docs.snowflake.com/en/sql-reference/sql/list) / [REMOVE](https://docs.snowflake.com/en/sql-reference/sql/remove)

  | 命令 | 作用 | 要点 |
  |---|---|---|
  | **PUT** | 本地文件 → **内部** stage | 不能传到外部 stage；**不能在 Snowsight Worksheets 里跑**（用 Snowflake CLI、驱动）；默认自动 gzip 压缩；上传时自动加密 |
  | **GET** | 内部 stage → 本地 | 不能从外部 stage 下载；也不能在 Worksheets 里跑；下载时自动解密 |
  | **LIST**（LS） | 列出 stage 里的文件 | 内部、外部 stage 都行 |
  | **REMOVE**（RM） | 删 stage 里的文件 | 内部、外部 stage 都行 |

### 批量加载 Bulk Loading（83～85 讲）
- [ ] **83. Bulk Loading - COPY INTO TABLE command**
- ⭐⭐⭐ [COPY INTO &lt;table&gt;](https://docs.snowflake.com/en/sql-reference/sql/copy-into-table) — 把 stage（或外部位置）里的文件加载进表；用自己的仓库，一条 COPY 是一个事务
  - 选文件（[Loading considerations](https://docs.snowflake.com/en/user-guide/data-load-considerations-load)）：stage 里只想加载一部分文件时，有三种挑法

    | 方法 | 写法 | 怎么挑 | 速度（文档原话） |
    |---|---|---|---|
    | **FILES** | `FILES = ('a.csv', 'b.csv')` | 直接写出文件名；最多 **1,000** 个，所以一条 COPY 最多加载 1,000 个文件 | 一般**最快** |
    | 路径前缀 | `FROM @stg/2024/` | 只加载这个路径下的文件 | 文档没有排名 |
    | **PATTERN** | `PATTERN = '.*2024.*[.]csv'` | 正则；批量 COPY 时匹配 FROM 里的**整个路径**，所以前面一般要加 `.*` | 一般**最慢** |

    - FILES 可以和路径一起用，比如 `FROM @stg/2024/ FILES = ('a.csv')`
    - PATTERN 虽然慢，但文件是按名字顺序导出的、想按同样顺序批量加载时好用
    - 文档的建议：PATTERN 不要用来过滤大量文件
    - Snowpipe 里 PATTERN 的匹配方式不同：先去掉 stage 定义里的路径，再匹配剩下的路径和文件名
  - **Load metadata**：表记住加载过哪些文件，保留 **64 天**；同一个文件再跑 COPY 会**跳过**，防止重复
    - FORCE = TRUE：不管加载过没有都加载（会重复）
    - LOAD_UNCERTAIN_FILES = TRUE：元数据过期、状态不确定的文件也加载（默认跳过）
    - [TRUNCATE TABLE](https://docs.snowflake.com/en/sql-reference/sql/truncate-table) 会把表的 load metadata 一起删掉，之后同一批文件可以再加载；**DELETE 不删** load metadata，文件不改就加载不了。两者删掉的行都留在 Time Travel 里（保留期内）；TRUNCATE 保留表本身、权限和约束
      - 想重新装同一批文件，比如发现第一次装错了、想重做 → 用 **TRUNCATE**
    - 🎯 官方样题 4：每晚清空 staging 表，DELETE 越来越慢，retention = 0、不需要 Time Travel → 换成 **TRUNCATE TABLE**（DROP + CREATE 要重建权限；clustering key、分批 DELETE 都还是在 DELETE）
  - 🎯 官方样题 5：给现有的 COPY 加**一个**选项，不让已加载的文件堆在 stage 里，不改错误处理、不重复加载 → **PURGE = TRUE**（AUTO_INGEST 是 pipe 的参数；ON_ERROR 会改错误处理；FORCE 会重复加载）
  - 其他 copy options：PURGE（加载成功后删掉 stage 里的文件）、SIZE_LIMIT（一条 COPY 加载的数据量上限）、MATCH_BY_COLUMN_NAME（按列名对应到表的列）、TRUNCATECOLUMNS / ENFORCE_LENGTH（字符串太长时截断 / 报错）
- ⭐⭐⭐ **Error handling options**（3.1 考点）

  | | 作用 |
  |---|---|
  | **ON_ERROR** | 遇到错误怎么办：**ABORT_STATEMENT**（批量 COPY 默认，整条停下）/ CONTINUE（跳过出错的行）/ **SKIP_FILE**（跳过整个文件，Snowpipe 默认）/ SKIP_FILE_n、'SKIP_FILE_n%'（错误达到 n 行 / n% 才跳过文件） |
  | **VALIDATION_MODE** | 只检查、**不加载**：返回前 n 行（RETURN_n_ROWS）、或返回错误（RETURN_ERRORS / RETURN_ALL_ERRORS）；COPY 里有转换时不能用 |
  | **VALIDATE** 函数 | 加载**之后**，返回某次 COPY（query ID 或 `_last`）的**所有错误**；ON_ERROR = ABORT_STATEMENT 时没有结果 |

- ⭐⭐ [Transforming data during a load](https://docs.snowflake.com/en/user-guide/data-load-transform) — COPY 里可以写 SELECT：列重排、省略列、类型转换、用标量函数；**不支持** WHERE 过滤、FLATTEN、JOIN、GROUP BY
- ⭐⭐⭐ [Preparing your data files](https://docs.snowflake.com/en/user-guide/data-load-considerations-prepare) — 文件大小建议 **100～250 MB（压缩后）**；100 GB 以上的大文件不推荐，**拆成小文件**（按行拆）；并行加载的数量不会超过文件数，所以单个大文件没法并行
- 📝 [Q41](题库.md#q41) VALIDATE 函数（干扰项：COPY_HISTORY 是文件级的加载记录；LIST 列 stage 文件；RESULT_SCAN 读之前查询的结果）
- 📝 [Q43](题库.md#q43) PATTERN 挑出 2024 年的文件
- 📝 [Q45](题库.md#q45) 大文件拆小（干扰项 B 加大仓库：一个文件没法并行）
- 📝 [Q46](题库.md#q46) COPY 加载非结构化数据 → **C. FILE_PROCESSOR**（⚠️ 社区 C / D 各半）
  - [8.30 release note](https://docs.snowflake.com/en/release-notes/2024/8_30)（2024-08）：以**预览**发布，COPY INTO 加上 copy option `file_processor`，用 Document AI 把 PDF 等非结构化文件加载进表
  - 现在的 [COPY INTO 文档](https://docs.snowflake.com/en/sql-reference/sql/copy-into-table)参数列表里没有它；但 [CREATE STAGE 文档](https://docs.snowflake.com/en/sql-reference/sql/create-stage)还提到：file format TYPE = **CUSTOM** 表示 stage 里放的是非结构化数据，只能配合 FILE_PROCESSOR 这个 copy option 用（2026-12-10 核对）。没查到 GA 公告，认得就行
  - 干扰项：FORCE 不管加载过没有都再加载；LOAD_UNCERTAIN_FILES 加载状态不明的文件也加载；LOAD_MODE（FULL_INGEST / ADD_FILES_COPY）是 Parquet 加载进 Iceberg 表用的，和非结构化数据无关
- 📝 [Q47](题库.md#q47) 每天跑同一条 COPY，数据怎么加载 → **B. 只加载新文件，加载过的跳过**
  - 题里的命令：每天从 S3（storage integration 认证）加载名字符合 `sales….csv` 的文件
  - 原因：表的 **load metadata** 记着加载过哪些文件（保留 64 天）。同一条 COPY 每天跑，以前装过的文件都跳过，只装新放进来的，所以不会重复
  - 想把装过的文件再装一次：FORCE = TRUE、先 TRUNCATE 表、或者修改文件后重新放进 stage（见上面 load metadata 那几行）
  - 这题考的是 load metadata，不用管题里 PATTERN 的写法
- 📝 [Q48](题库.md#q48) 只加载指定的几个文件，最快 → **C. FILES**（见上面「选文件」的表）
  - 题目写的是 COPY INTO &lt;location&gt;，那是**卸载**命令，没有 FILES 和 PATTERN 参数；应该是加载用的 COPY INTO &lt;table&gt;（原题的笔误，不影响选 C）

- [ ] **84. File Formats**
- ⭐⭐⭐ [CREATE FILE FORMAT](https://docs.snowflake.com/en/sql-reference/sql/create-file-format)
  - TYPE：**CSV**（默认）、JSON、AVRO、ORC、PARQUET、XML；加载和卸载都用它
  - 可以写在 COPY 语句、named stage、表定义里，或建成 **named file format** 对象反复用（经常加载同一种格式时推荐）
  - 优先级：**COPY 语句 > stage 定义 > 表定义**；不叠加，只用优先级最高那处的设置
  - 常考的 CSV 选项：
    - SKIP_HEADER（跳过开头几行，默认 0）/ PARSE_HEADER（把第一行当列名，配合 INFER_SCHEMA）
    - FIELD_DELIMITER（默认逗号）、FIELD_OPTIONALLY_ENCLOSED_BY（字段外面的引号）
    - **NULL_IF**：加载时把指定字符串转成 SQL NULL（默认 `\N`）；卸载时反过来，把 NULL 写成这个字符串
    - EMPTY_FIELD_AS_NULL（空字段当 NULL，默认 TRUE）、ERROR_ON_COLUMN_COUNT_MISMATCH（列数对不上就报错，默认 TRUE）
    - COMPRESSION = AUTO（自动识别 gzip、bzip2、Zstandard 等；Brotli 要手动指定）、ENCODING 默认 UTF-8
  - JSON / Parquet 的选项见 91 讲
- ⭐⭐ [Preparing to load data](https://docs.snowflake.com/en/user-guide/data-load-prepare) — 没压缩的文件 PUT 时自动 gzip；半结构化文件只支持 UTF-8
- 📝 [Q53](题库.md#q53) NULL_IF
- 📝 [Q59](题库.md#q59) 经常卸载同样格式的半结构化数据（regularly unloading similarly formatted semi-structured data）→ named file format

- [ ] **85. Bulk Loading - Hands-on** — 实操（PUT → COPY INTO → 查结果），考点见 82～84 讲

### 持续加载 Snowpipe / Snowpipe Streaming（86～88 讲）
- [ ] **86. Snowpipe**
- ⭐⭐⭐ [Snowpipe](https://docs.snowflake.com/en/user-guide/data-load-snowpipe-intro) — 文件一到 stage 就自动加载，一般 **1 分钟内**
  - **Pipe**：装一条 COPY INTO 的 schema 对象
  - 触发：**Auto-ingest**（云存储的事件通知，如 S3 的 SQS；外部 stage）；**REST API**（内部 stage 用这个）
  - 和批量 COPY 比：

    | | Snowpipe | 批量 COPY |
    |---|---|---|
    | 用途 | 持续加载**大量小文件** | 一次性 / 定时的大批量 |
    | 算力 | **serverless**（后台自动扩缩） | 自己的仓库 |
    | 加载记录 | pipe 上 **14 天** | 表上 **64 天** |
    | ON_ERROR 默认 | **SKIP_FILE** | **ABORT_STATEMENT** |
    | 费用 | 按加载的 GB 收 credit | 仓库运行时间 |

  - 防重复：14 天内同路径同名的文件不再加载（文件改过也不加载）
  - 暂停：**PIPE_EXECUTION_PAUSED** = TRUE；新文件照样排队，最多留 14 天；超过 14 天变 **stale**，要用 **SYSTEM$PIPE_FORCE_RESUME** 恢复
  - 补加载：ALTER PIPE … REFRESH，只补 **7 天**内放进 stage 的文件
  - 权限：建 pipe 要 schema 上的 **CREATE PIPE**；暂停 / 恢复 / REFRESH 要 pipe 上的 **OPERATE**；看状态（SYSTEM$PIPE_STATUS）要 **MONITOR**
  - 计费：Resource monitor 管不了，用 Budget（Q38）；以前按计算时间 + 每 1000 个文件收费，老题可能还这么说
  - Best practice：文件压缩后 100～250 MB，或大约每分钟一个
  - 不保证加载顺序；错误看 COPY_HISTORY、VALIDATE_PIPE_LOAD
- 📝 [Q54](题库.md#q54) Auto-ingest Snowpipe（干扰项：Task 定时跑 COPY 不是"一到就加载"；Kafka connector 读的是 Kafka；External table 不加载数据）

- [ ] **87. Snowpipe Streaming [COF-C03]**
- ⭐⭐⭐ [Snowpipe Streaming](https://docs.snowflake.com/en/user-guide/snowpipe-streaming/data-load-snowpipe-streaming-overview) — 把**行**直接写进表，**不用先在 stage 里落成文件**，所以适合上游数据**不是文件、而是一行一行单独发来的行**（rows，如应用、IoT 设备、Kafka）
  - 数据流向：**client application** →（**channel**）→ **pipe** → **table**，整条路线叫 Snowpipe Streaming

    | 环节 | 是什么 |
    |---|---|
    | client application | 你自己的程序，四种写法：**Java SDK**、**Python SDK**、**Kafka connector**、**REST API**（直接发 HTTP 请求，适合 IoT 设备这类跑不了 Java / Python SDK 的地方） |
    | channel | 客户端和 pipe 之间的逻辑通道；**offset token** 记录写到了哪里：打开 channel → 拿到上次提交成功的 offset token → 从下一条接着写，所以断了重连**不丢也不重复**，即 **exactly-once delivery**；channel 闲置 **30 天**会被自动删除，offset token 也一起没了 |
    | pipe | 和 86 讲 Snowpipe 是同一种 **PIPE 对象**，区别是收的是行、不是 stage 里的文件 |
    | table | 标准表、Snowflake 管理的 Iceberg 表 |

  - 怎么选：文件、分钟级可以接受 → Snowpipe；行、要低延迟 → Snowpipe Streaming
  - Snowpipe Streaming 的核心性能：
    - 低延迟：最快约 **5 秒**能查到
    - 高吞吐：每张表最高 **10 GB/秒**
    - 有序：同一个 channel 内按**提交顺序**（submission order）写入，适合时间序列；跨 channel 不保证（Snowpipe 不保证顺序）
    - 断点续传：客户端崩溃了，也能靠 **offset token** 从断的地方接着写（见上表 channel）
    - **Schema evolution**：数据里出现新列，Snowflake 会自动加到目标表里；**只支持标准表，不支持 Apache Iceberg 表**
  - 两种架构：

    | | Classic | High-performance（2025-09 GA） |
    |---|---|---|
    | SDK | snowflake-ingest-java（只有 Java） | 新 SDK（Java、Python）+ REST API |
    | PIPE 对象 | 不用，channel 直接对表 | **必须有 PIPE 对象**（可以在 pipe 里做转换） |
    | 计费 | serverless 计算 + 活跃客户端的时间 | 按写入的**未压缩 GB** |

  - **Kafka connector**（v4）用的是 high-performance 架构的 Snowpipe Streaming
- 📝 [Q42](题库.md#q42) 近实时、几乎马上能分析 → Snowpipe Streaming
  - 干扰项：Snowpipe 要先落成文件，分钟级；COPY INTO 是批量加载；Streams 记录的是表的变化（CDC），不负责加载

- [ ] **88. Snowpipe Streaming - Hands-on [COF-C03]** — 实操，考点见 87 讲

### 卸载 Data Unloading（89 讲）
- [ ] **89. Data Unloading**
- ⭐⭐⭐ [Overview of data unloading](https://docs.snowflake.com/en/user-guide/data-unload-overview) — 就是**加载倒过来走**：
  - Loading: local file → (**PUT**) → stage → (**COPY INTO &lt;table&gt;**) → table
  - Unloading: table → (**COPY INTO &lt;location&gt;**) → stage → (**GET**) → local file
  - 方向看 INTO 后面：INTO table = 进来（加载进表），INTO stage / 外部位置 = 出去（从表卸载成文件）
  - GET 只能从 **internal stage** 下载（named / table / user stage 都可以）；external stage 用云厂商自己的工具取
  - COPY INTO &lt;location&gt; 要用运行中的仓库（写文件要算力）
- ⭐⭐⭐ [COPY INTO &lt;location&gt;](https://docs.snowflake.com/en/sql-reference/sql/copy-into-location) / [Unloading considerations](https://docs.snowflake.com/en/user-guide/data-unload-considerations)
  - 格式只有 **CSV、JSON、Parquet**；JSON 只能从 VARIANT 列卸载
  - 数据来源可以是任意 SELECT（包括 JOIN）
  - **几个文件、每个多大**：SINGLE + MAX_FILE_SIZE
    - **SINGLE**：默认 FALSE = **并行写成多个文件**（文件名默认以 data_ 开头，后面加编号，例如 data_0_1_0）；**TRUE** = 写成一个文件（可能更慢）
    - **MAX_FILE_SIZE**：每个文件的大小上限，默认 **16 MB**，最大 **5 GB**；只是目标值，文件可能稍微超过一点；SINGLE = TRUE 时一般要调大
  - **文件名撞了怎么办**：OVERWRITE + INCLUDE_QUERY_ID（二选一）
    - **OVERWRITE**：默认 FALSE；TRUE = **覆盖同名文件**，名字不同的旧文件不会删
      - 别和 [INSERT](https://docs.snowflake.com/en/sql-reference/sql/insert) 的 **OVERWRITE** 混：那个作用在**表**上，先 **truncate（截断）整张表**再插入新值（"truncated before inserting"），表上的权限保留；在当前事务里执行，不像单独的 TRUNCATE 会自动提交（80 讲）❌ **S7 小测试第 5 题**错选「覆盖表的最新版本」
    - **INCLUDE_QUERY_ID**：默认 FALSE；TRUE = 文件名里加上这条 COPY 的 **query ID**，名字不会重复，几条 COPY 同时跑也不会互相覆盖
    - 不能一起用：INCLUDE_QUERY_ID = TRUE 不能和 **OVERWRITE = TRUE** 一起用，也不能和 **SINGLE = TRUE** 一起用
  - **HEADER = TRUE**：文件里带列名；Parquet 会保留表的列名（FALSE 时是 col1、col2…）
  - Parquet 的列类型：在 COPY 的 SELECT 里用 **CAST / `::`** 指定；VARIANT 里的嵌套数据写成 JSON 字符串
  - 默认压缩：CSV、JSON 用 gzip，Parquet 用 Snappy
  - 其他：NULL_IF（把 SQL NULL 写成指定字符串）、PARTITION BY（按表达式分到不同路径的文件）
- 📝 [Q49](题库.md#q49) HEADER = TRUE（干扰项：PARSE_HEADER、SKIP_HEADER 是加载 CSV 用的）
- 📝 [Q51](题库.md#q51) SINGLE = TRUE
- 📝 [Q52](题库.md#q52) 卸载在 Query History 里显示什么 → COPY（列表里显示 SQL 原文 COPY INTO …）；Unload 是 Query Profile 里的算子名，INSERT 是加载那边的
- 📝 [Q57](题库.md#q57) CAST / `::` 指定 Parquet 列类型（干扰项：BINARY_AS_TEXT 是加载 Parquet 的选项；EMPTY_FIELD_AS_NULL 管空字段）

### 半结构化数据 Semi-structured Data（90～94 讲）
- [ ] **90. Semi-structured Overview**
- ⭐⭐⭐ [Semi-structured data types](https://docs.snowflake.com/en/sql-reference/data-types-semistructured)
  - **VARIANT**：能装任何类型的值（包括 OBJECT、ARRAY）；一个值最大 **128 MB**（未压缩；2025-06 起，以前是 16 MB，老题可能还写 16 MB）
  - **OBJECT**：键值对，像 JSON 的对象；键是字符串
  - **ARRAY**：0 个或多个元素，像 JSON 的数组；下标从 0 开始
- ⭐⭐ [Supported formats for semi-structured data](https://docs.snowflake.com/en/user-guide/semistructured-data-formats) — JSON、Avro、ORC、Parquet、XML；默认整条加载进一个 VARIANT 列

- [ ] **91. Loading and Unloading Semi-structured Data**
- ⭐⭐⭐ [Considerations for semi-structured data stored in VARIANT](https://docs.snowflake.com/en/user-guide/semistructured-considerations)
  - Snowflake 会把 VARIANT 里常见的元素**抽成列**存，查询能像普通列一样剪枝；含 JSON null 的元素、类型不统一的元素不抽，查它们要扫整个结构
  - 这几种最好**拆成单独的列**，放在 VARIANT 里查询更慢、更占空间：**Dates and timestamps**（as strings）、**Numbers within strings**、**Arrays**
  - SQL NULL（值缺失）≠ JSON null（VARIANT 里存成字符串 "null"）
- ⭐⭐⭐ 加载半结构化数据（文件格式选项见 [CREATE FILE FORMAT](https://docs.snowflake.com/en/sql-reference/sql/create-file-format)）
  - 默认整个对象进**一个 VARIANT 列**，每个顶层对象一行
  - **STRIP_OUTER_ARRAY = TRUE**：JSON 外层是一个大数组时去掉外层括号，每个元素各占一行
  - **STRIP_NULL_VALUES = TRUE**：去掉值为 null 的元素
  - **MATCH_BY_COLUMN_NAME**：按字段名加载进对应的列
  - **INFER_SCHEMA** + CREATE TABLE … USING TEMPLATE：自动检测文件的列定义来建表（Parquet、Avro、ORC、JSON、CSV，**不支持 XML**）
- 卸载：JSON 只能从 VARIANT 列卸载；写成 Parquet 时嵌套数据变成 JSON 字符串（见 89 讲）
- 📝 [Q74](题库.md#q74) VARIANT 里影响性能的值 ⚠️ 题库给 AE，社区 CE 100%；按上面文档列的三种，选 **CE**

- [ ] **92. Accessing Semi-structured Data**
- ⭐⭐⭐ [Querying semi-structured data](https://docs.snowflake.com/en/user-guide/querying-semistructured)
  - 取值：`列:键` 取第一层，往下用 `.键` 或 `['键']`，数组用 `[下标]`
    - 例：VARIANT 列 `v` 里存着 `{"name": "Tom", "address": {"city": "Tokyo"}, "tags": ["vip", "new"]}`
    - `v:name` → "Tom"；`v:address.city` 或 `v:address['city']` → "Tokyo"；`v:tags[0]` → "vip"（下标从 0 开始）
  - **列名不区分大小写，键名区分大小写**：键名 = 冒号左边，上面例子里是 **name、address、city、tags**
  - 取出来的是 VARIANT，字符串带双引号；用 **`::类型`** 转换（如 `::VARCHAR`）
  - **GET_PATH** 按路径取值，`:` 就是它的简写；**GET** 取一层；路径不存在返回 NULL
  - **FLATTEN**：把 VARIANT / OBJECT / ARRAY 展开成多行的表函数，常和 **LATERAL** 一起用；输出列 SEQ、KEY、PATH、INDEX、VALUE、THIS；RECURSIVE = TRUE 展开所有层，OUTER = TRUE 空的也保留一行
  - 课上讲的函数（取值的例子用上面的 `v`）：

    | 函数 | 例子 | 结果 |
    |---|---|---|
    | **PARSE_JSON** | `PARSE_JSON('{"name": "Tom"}')` | 字符串 → VARIANT |
    | **ARRAY_CONSTRUCT** | `ARRAY_CONSTRUCT('vip', 'new')` | ["vip", "new"] |
    | **OBJECT_CONSTRUCT** | `OBJECT_CONSTRUCT('name', 'Tom')` | {"name": "Tom"} |
    | **FLATTEN** | `SELECT f.value FROM t, LATERAL FLATTEN(input => v:tags) f` | 两行："vip"、"new" |
    | **GET** | `GET(v, 'name')`；数组 `GET(v:tags, 0)` | "Tom"；"vip" |
    | **AS VARCHAR** | `CAST(v:name AS VARCHAR)`（= `v:name::VARCHAR`） | Tom（不带双引号） |
    | GET_PATH（Q75） | `GET_PATH(v, 'address.city')`（= `v:address.city`） | "Tokyo" |
  - 文档里还有：GET_IGNORE_CASE（键名不区分大小写）、ARRAY_SIZE（数组长度）、OBJECT_KEYS（所有键名）、TYPEOF（值的类型）
- 📝 [Q75](题库.md#q75) GET_PATH（干扰项：OBJECT_KEYS 返回键的数组；OBJECT_PICK 挑出部分键值对组成新对象；XMLGET 取 XML 元素）

- [ ] **93. Semi-structured Functions**
- ⭐⭐ [Semi-structured and structured data functions](https://docs.snowflake.com/en/sql-reference/functions-semistructured) — 按用途分类：

  | 类别 | 函数 |
  |---|---|
  | 解析 | **PARSE_JSON**（字符串 → VARIANT）、TRY_PARSE_JSON、CHECK_JSON、PARSE_XML |
  | 构造 / 修改 | **OBJECT_CONSTRUCT**、ARRAY_CONSTRUCT、**ARRAY_AGG** / OBJECT_AGG（多行聚合成数组 / 对象）、OBJECT_INSERT、OBJECT_PICK、OBJECT_DELETE、ARRAY_SIZE、ARRAY_CONTAINS |
  | 取值 | FLATTEN、GET、GET_PATH、OBJECT_KEYS、XMLGET |
  | 转换 | TO_VARIANT、TO_OBJECT、TO_ARRAY、TO_JSON |
  | 判断类型 | TYPEOF、IS_ARRAY、IS_OBJECT |

  - **OBJECT_CONSTRUCT**：用键值对构造 OBJECT；键或值是 SQL NULL 的那一对会被省略；`OBJECT_CONSTRUCT(*)` 把整行变成一个对象
  - OBJECT 常量 `{'键': 值}` 也能构造对象
- 📝 [Q78](题库.md#q78) OBJECT_CONSTRUCT（干扰项：TO_OBJECT 只接受一个参数；OBJECT_INSERT 往已有对象里加键；A 的 `{…}` 其实也是合法写法，单选按函数选 D）

- [ ] **94. Semi-structured Data - Hands-on** — 实操，考点见 91～93 讲

- [x] **小测试5: Data Loading and Unloading Quiz**（12/15 做完，第 5 题错）

## セクション8: Data Transformations

按课程每一讲对应官方文档（95～101 讲共 7 讲 + 小测试6，共 26 分钟）。笔记是 Claude 按官方文档写的（2026-12-09 核对，2026-12-17 按考试说明再查一遍）。12/17 定：S8 不看视频，读笔记 + 做题。题目按讲次归属是根据课程标题和文档内容推测的，看完如发现不符再调整。

### 📌 考试说明对照

依据 [SnowProCoreStudyGuideC03.pdf](SnowProCoreStudyGuideC03.pdf)。本章对应 **Domain 4.0 Performance Optimization, Querying, and Transformation**（占 21%）的 4.4。

| 考点（考试说明原文） | 本章位置 |
|---|---|
| **4.4 Perform data transformation techniques** | |
| Using data：Structured | 下面「总览」的三类数据对比 |
| Using data：Semi-structured | S7 的 90～94 讲 |
| Using data：Unstructured | 99～101 讲 |
| 3.1 Create and use stages 里的 Directory tables（D3） | 100 讲 |
| Aggregate functions | 96～97 讲 |
| Applying SQL for query optimization | 97～98 讲（估算、抽样）；剪枝、缓存等见 S6 |
| Window functions | 96 讲 |

### 📌 速记：看题眼选功能

| 题眼 | 选 | 题 |
|---|---|---|
| 转换失败返回 NULL，不报错 | TRY_ 函数（TRY_TO_DATE、TRY_CAST…） | Q77 |
| 每行都要一个结果的排名 / 累计 / 移动平均 | 窗口函数（OVER） | — |
| 按窗口函数的结果过滤 | QUALIFY | — |
| 并列名次后面不跳号 | DENSE_RANK | — |
| 大表去重计数，允许一点误差、要快 | APPROX_COUNT_DISTINCT（HyperLogLog） | — |
| 两个集合有多相似 | MINHASH + APPROXIMATE_SIMILARITY | — |
| 出现次数最多的前 k 个值 | APPROX_TOP_K | — |
| 大表的百分位数 / 中位数近似值 | APPROX_PERCENTILE | — |
| 每天算好中间结果，月底合起来算 | _ACCUMULATE → _COMBINE → _ESTIMATE | — |
| 随机取表的一部分行 | SAMPLE / TABLESAMPLE | — |
| 每次抽到同样的样本 | SEED / REPEATABLE（只能 SYSTEM / BLOCK） | — |
| 固定抽 N 行 | N ROWS（只能 BERNOULLI / ROW） | — |
| 只有生成链接的人能用，24 小时有效 | Scoped URL | — |
| 永久链接，有 stage 权限的角色都能用 | File URL | — |
| 不用登录就能下载（BI 工具） | Pre-signed URL | — |
| 通过 secure view 共享 stage 里的文件 | Scoped URL（或 pre-signed），不能用 file URL | — |
| 列出 stage 里的文件 / 文件元数据和表 join | Directory table | Q50 / Q58 |
| stage 有新文件就自动处理 | Stream on directory table + Task | — |
| 用 REST 下载 stage 里的文件 | GET /api/files/ | — |

### 总览
- ⭐⭐⭐ 考试说明 4.4 的「Using data」分三类数据：

  | | 是什么 | 在 Snowflake 里怎么存、怎么用 | 本课程 |
  |---|---|---|---|
  | **Structured** | 固定的行和列，每列有数据类型 | 普通表，用标准 SQL 查 | 下面的函数（96～98 讲） |
  | **Semi-structured** | 自带结构但不固定，如 JSON、Avro、Parquet、ORC、XML | VARIANT / OBJECT / ARRAY 列，用 `:` 路径和 FLATTEN 查 | S7 的 90～94 讲 |
  | **Unstructured** | 没有固定结构，如图片、PDF、音频、视频 | 文件放在 stage，用 URL、directory table、UDF 处理 | 99～101 讲 |

- ⭐ [Structured data types](https://docs.snowflake.com/en/sql-reference/data-types-structured)（区分即可）— ARRAY、OBJECT、MAP 声明了元素 / 键 / 值的类型（如 ARRAY(NUMBER)）；半结构化的 OBJECT / ARRAY 不声明类型。取不存在的键：structured 报错，半结构化返回 NULL

### 导入（95 讲）
- [ ] **95. Data Transformations Introduction** — 本章目录

### 函数 Functions（96～97 讲）
- [ ] **96. Summary of Snowflake Functions**
- ⭐⭐⭐ [Summary of functions](https://docs.snowflake.com/en/sql-reference/intro-summary-operators-functions) — 按输入输出分类：

  | 类别 | 输入 → 输出 | 例 |
  |---|---|---|
  | **Scalar** | 一行 → 一个值 | UPPER、TO_DATE |
  | **Aggregate** | 多行 → 一行 | SUM、COUNT、APPROX_COUNT_DISTINCT |
  | **Window** | 每行看它所在的窗口 → **每行一个结果** | ROW_NUMBER、RANK、LAG、SUM() OVER |
  | **Table** | 返回一组行，在 FROM 里用 **TABLE(…)** 包起来 | FLATTEN、VALIDATE、INFER_SCHEMA |
  | **System** | 控制 / 信息，多数以 **SYSTEM$** 开头 | SYSTEM$CANCEL_QUERY、SYSTEM$CLUSTERING_DEPTH |

  - 另外还有自己写的 UDF / UDTF（S2-21）；按用途还分 conversion、string、date & time、semi-structured（S7-93）、file（99 讲）等
- ⭐⭐⭐ [Aggregate functions](https://docs.snowflake.com/en/sql-reference/functions-aggregation) — 多行进、一行出；输入 0 行也返回一行（一般是 NULL）；忽略 NULL；大多数聚合函数加上 OVER 就能当窗口函数用
- ⭐⭐⭐ [Window functions](https://docs.snowflake.com/en/sql-reference/functions-window) — 和 GROUP BY 不同，**不合并行**，每一行都有结果；用来算累计（running total）、移动平均、排名
  - **OVER**（PARTITION BY 分组、ORDER BY 窗口内排序、window frame 行范围），三部分都可选
  - Window frame：cumulative（从分区开头到当前行）/ sliding（当前行前后固定几行）
  - 排名：

    | 分数 130、120、110、110、100 | 结果 |
    |---|---|
    | **RANK** | 1、2、3、3、**5**（并列后跳号） |
    | **DENSE_RANK** | 1、2、3、3、**4**（不跳号） |
    | **ROW_NUMBER** | 1、2、3、4、5（不并列） |

- ⭐⭐ [QUALIFY](https://docs.snowflake.com/en/sql-reference/constructs/qualify) — 按窗口函数的结果过滤，就像 HAVING 之于 GROUP BY（窗口函数算完才能过滤，所以 WHERE 里不能用窗口函数）
- ⭐⭐ [Conversion functions](https://docs.snowflake.com/en/sql-reference/functions-conversion)
  - 显式转换三种写法：CAST、`::`、TO_类型 函数（如 TO_DATE；DATE() 和 TO_DATE 一样）；转不了就**报错**
  - **TRY_** 版本（TRY_CAST、TRY_TO_DATE、TRY_TO_NUMBER…）：转不了返回 **NULL**，不报错；只接受**字符串**输入
- 📝 [Q77](题库.md#q77) TRY_TO_DATE（干扰项：DATE()、`::DATE`、TO_DATE 转不了都报错）

- [ ] **97. Estimation Functions**
- ⭐⭐⭐ [Estimating the number of distinct values](https://docs.snowflake.com/en/user-guide/querying-approximate-cardinality) 等 4 页 — 大数据上用近似算法，**更快、更省内存**，结果有一点误差：

  | 估算什么 | 算法 | 函数 | 对应的精确算法 |
  |---|---|---|---|
  | 不同值的个数 | **HyperLogLog** | **APPROX_COUNT_DISTINCT**（= HLL） | COUNT(DISTINCT) |
  | 两个集合的相似度 | **MinHash** | **MINHASH** + **APPROXIMATE_SIMILARITY**（= APPROXIMATE_JACCARD_INDEX） | Jaccard 指数 |
  | 出现最多的值 | **Space-Saving** | **APPROX_TOP_K** | — |
  | 百分位数 | **t-Digest** | **APPROX_PERCENTILE** | — |

  - 都是聚合函数
  - **State 函数**：_ACCUMULATE 存中间状态 → _COMBINE 合并多个状态 → _ESTIMATE 从状态算结果（HLL、APPROX_TOP_K、APPROX_PERCENTILE 都有；MinHash 是 MINHASH + MINHASH_COMBINE）；用于增量数据，比如每天存一份状态，月底合起来算整月的去重数

### 抽样 Sampling（98 讲）
- [ ] **98. Table Sampling**
- ⭐⭐⭐ [SAMPLE / TABLESAMPLE](https://docs.snowflake.com/en/sql-reference/constructs/sample) — 从表里随机取一部分行；SAMPLE 和 TABLESAMPLE 是同义词

  | 方法 | 怎么抽 | 特点 |
  |---|---|---|
  | **BERNOULLI**（= ROW，**默认**） | 每一**行**按 p% 的概率入选 | 可以指定固定行数 |
  | **SYSTEM**（= BLOCK） | 每一**块**（通常是一个 micro-partition）按 p% 的概率入选 | 通常**更快**；小表上可能有偏差；可以用 SEED |

  - 两种指定方式：
    - 比例 p（0～100）：行数**接近** p%，不是正好
    - 固定行数 `N ROWS`（0～**1,000,000**）：表比 N 大就正好 N 行，比 N 小就返回整张表；只能用 BERNOULLI / ROW，不能用 SYSTEM / BLOCK 和 SEED
  - **SEED**（= REPEATABLE）：同样的 seed、表数据没变 → 每次抽到同样的样本；**只能用于 SYSTEM / BLOCK**；不能用在 view、子查询上
  - 不用 SEED 时每次结果都不一样
  - SAMPLE 只作用于它前面紧跟的那张表；对 join 的结果抽样只能用 BERNOULLI、不带 seed，而且是 join 做完再抽，**不会减少 join 的开销**

### 非结构化数据 Unstructured Data（99～101 讲）
- [ ] **99. Unstructured File Functions**
- ⭐⭐⭐ [Introduction to unstructured data](https://docs.snowflake.com/en/user-guide/unstructured-intro) — 没有固定结构的数据，如图片、音频、视频、PDF
  - 放在内部或外部 stage；用 URL 访问；用 directory table 管理文件清单（100 讲）
  - 处理：Java / Python / Scala 的 UDF、UDTF、存储过程（SnowflakeFile 类读文件）；AI 函数如 AI_PARSE_DOCUMENT（S3）
  - 内部 stage 的文件要用 URL 访问，建 stage 时设 **SNOWFLAKE_SSE**（服务端加密；默认的 SNOWFLAKE_FULL 有客户端加密，URL 读不了；见 S7-81）
- ⭐⭐⭐ 三种 URL：

  | | **Scoped URL** | **File URL** | **Pre-signed URL** |
  |---|---|---|---|
  | 函数 | BUILD_SCOPED_FILE_URL | BUILD_STAGE_FILE_URL | GET_PRESIGNED_URL |
  | 有效期 | **24 小时**（跟结果缓存一样长） | **永久** | 自己设（默认 1 小时，最长 7 天） |
  | 谁能用 | **只有生成它的用户** | 对 stage 有权限的角色（外部 stage USAGE / 内部 stage READ） | **拿到链接的任何人，不用登录** |
  | 用途 | 临时给人访问；通过 secure view 共享 | 自建应用要永久链接 | BI 工具、报表 |
  | 指向 / 怎么下载 | Snowflake 的 `/api/files/` 地址；要用 **REST API** 认证后下载（101 讲） | 同左 | 自带**访问令牌**（pre-signed access token），浏览器**直接打开**就能下载，**不走 REST API** |

  - **调用这三个函数生成 URL 都需要对 stage 有权限**：外部 stage 要 **USAGE**，内部 stage 要 **READ**
  - 通过 share 的 secure view 共享文件：用 scoped URL（或 pre-signed URL），**不能用 file URL**；consumer 查 view 时才生成 URL
  - 把文件位置传给 UDF 时，文档建议总是用 scoped URL
- ⭐⭐ [File functions](https://docs.snowflake.com/en/sql-reference/functions-file) — 除了上面三个 URL 函数，还有 GET_STAGE_LOCATION（stage 的 URL）、GET_RELATIVE_PATH（绝对路径 → 相对路径）、GET_ABSOLUTE_PATH（相对路径 → 绝对路径）

- [ ] **100. Directory Tables**
- ⭐⭐⭐ [Directory tables](https://docs.snowflake.com/en/user-guide/data-load-dirtables) — 叠在 stage 上的隐式对象（不是单独的数据库对象，没有自己的权限），记录 stage 里的**文件清单**；内部、外部 stage 都支持（考试说明归在 3.1「Create and use stages」）
  - 建 stage 时或之后用 DIRECTORY = (ENABLE = TRUE) 开启
  - 用 `DIRECTORY(@stage)` 查：每个文件一行，有相对路径、大小、最后修改时间、MD5、FILE_URL 等
  - 刷新：手动 ALTER STAGE … REFRESH；外部 stage 可以 AUTO_REFRESH（靠云的事件通知）；内部 stage 只能手动（内部 stage 自动刷新是预览，不考）
  - 用途：查 stage 里有哪些文件（Q50）；和 Snowflake 表 join，做非结构化数据的 view（Q58）；配合 Snowpark 做文件处理 pipeline
  - 费用：自动刷新按 Snowpipe 计费，手动刷新算 cloud services
- ⭐⭐ [Stream on directory table](https://docs.snowflake.com/en/user-guide/data-load-dirtables-pipeline) — 在 stage 上建 stream（CREATE STREAM … ON STAGE），记录 directory table 的变化（新增的文件）；配合 Task + UDF 做文件处理 pipeline，新文件一到就处理
- 📝 [Q50](题库.md#q50) Directory Table（干扰项：Information Schema 里没有 stage 文件清单）
- 📝 [Q58](题库.md#q58) Directory Table 用途（干扰项 A 查外部的结构化数据是 External table；D 目录表没有自己的权限）

- [ ] **101. File Support REST API**
- ⭐⭐ [REST API for unstructured data](https://docs.snowflake.com/en/user-guide/data-load-unstructured-rest-api) — **GET /api/files/**：从内部或外部 stage 下载文件
  - 请求里放 scoped URL 或 file URL（pre-signed URL 不用这个 API，直接打开就能下载）
  - 认证：OAuth 或 key pair（JWT）
  - 权限：scoped URL 只有生成它的用户能用；file URL 要求角色对 stage 有权限（外部 stage USAGE / 内部 stage READ）

- [x] **小测试6: Data Transformations Quiz**（10 题，题目和解析在 [小测试.md](小测试.md)）：第一次（12-17，没看视频、只读笔记）10/10

### 📝 本章题目（题库）

| 讲次 | 题号 | 知识点 | 还需 |
|---|---|---|---|
| S8-96 | [Q77](题库.md#q77) | TRY_TO_DATE |  |
| S8-100 | [Q50](题库.md#q50) | Directory Table |  |
| S8-100 | [Q58](题库.md#q58) | Directory Table 用途 |  |

- Q74 / Q75 / Q78（半结构化）在 S7 的 91～93 讲。
- [Q85](题库.md#q85)（SCD Type 2）标签里有 S8，但 S8 各讲都没讲 MERGE，S2-25 学完就能做。

## セクション9: Storage, Data Protection & Data Sharing

按课程每一讲对应官方文档（102～116 讲共 15 讲 + 小测试7）。笔记是 Claude 按官方文档预写的草稿（2026-12-09 核对），看完每讲视频对照着改。题目按讲次归属是根据课程标题和文档内容推测的，看完如发现不符再调整。

### 📌 考试说明对照

依据 [SnowProCoreStudyGuideC03.pdf](SnowProCoreStudyGuideC03.pdf)。本章对应 **Domain 5.0 Data Collaboration**（占 10%）全部，加上 2.2 的 Data replication and failover、1.5 的 Micro-partitions。

| 考点（考试说明原文） | 本章位置 |
|---|---|
| **5.1 Explain data collaboration and protection** | |
| Data replication and failover（2.2 也有） | 109 讲 |
| Secure data sharing features | 111 讲 |
| Cloning | 107～108 讲 |
| Time Travel、Fail-safe | 105～106 讲 |
| **5.2 Explain Snowflake's data sharing capabilities** | |
| Accounts：Provider、Consumer、Reader accounts | 111 讲 |
| Secure Data Sharing、Sharing and resharing、Direct shares | 111～112 讲 |
| Data clean rooms | 115 讲 |
| **5.3 Share data using the Snowflake Marketplace and listings** | |
| Snowflake Marketplace、Listings（Private、Public） | 113 讲 |
| Native Apps | 114 讲 |
| **1.5 Micro-partitions、Table types** | 103～104 讲（S2-8、S6-75 已写过）；表类型的 Time Travel / Fail-safe 天数见 105 讲（S2-14 已写过） |
| **2.3 ACCOUNT_USAGE schema**（存储用量视图） | 110 讲 |

Data Exchange（116 讲）考试说明里没有。

### 📌 速记：看题眼选功能

| 题眼 | 选 | 题 |
|---|---|---|
| 误删的表 / schema / 数据库要找回 | UNDROP（Time Travel 期内） | Q5 |
| 查某个时间点之前的数据 | AT / BEFORE（TIMESTAMP / OFFSET / STATEMENT） | — |
| 90 天 Time Travel 最低版本 | Enterprise | Q4 |
| 表没设保留期，schema 5 天、数据库 10 天 | 继承最近的上层：5 天 | Q16 |
| Time Travel 过期了还想恢复 | Fail-safe：7 天，只能找 Snowflake Support | — |
| 降低 CDP（Time Travel + Fail-safe）存储费，还要保留一点保护 | Transient 表（没有 Fail-safe） | Q19 |
| 复制一份环境，不想多花存储 | Zero-copy clone | — |
| 克隆后改了一部分数据，存储怎么算 | 只有改过的部分另占存储 | Q10 |
| 克隆出来的 task | 默认 suspended | Q86 |
| 克隆出来的 stream 查不到记录 | 克隆里的未消费记录读不到 | 考试说明样题 2 |
| 整个云厂商出故障也要能切换 | Failover group 到另一个区域 + 另一个云 | Q20 / Q104 |
| 故障切换后客户端不用改连接地址 | Client Redirect（connection 对象） | — |
| 一张表最详细的存储信息（含 Time Travel / Fail-safe 字节） | TABLE_STORAGE_METRICS | Q26 |
| 只共享表的一部分行 / 列 | Secure view | Q97 |
| 共享的 secure view 引用了别的数据库 | 给 share 授 REFERENCE_USAGE | Q113 / Q98 |
| 共享非 secure 的 view | SECURE_OBJECTS_ONLY = FALSE | Q94 |
| 同区域两个账号之间给数据 | Direct share | Q100 |
| 对方没有 Snowflake 账号 | Reader account（provider 付算力） | — |
| consumer 查共享数据付什么钱 | 只付自己仓库的算力，不付存储 | Q116 |
| 共享给别的区域 / 别的云 | 先 replication，或用 listing（Cross-Cloud Auto-Fulfillment） | — |
| 让所有账号都能拿到 | Public listing（Snowflake Marketplace） | Q96 |
| 只给指定的几个账号 | Private listing（Who can access 里填组织名和账号名） | Q115 |
| 一段时间内先试用一部分数据 | Limited trial listing | Q114 |
| 把数据 + 代码逻辑打包，装进别人的账号 | Native App | — |
| 双方合起来分析，但都不让对方看原始数据 | Data clean room | — |

### 存储层 Storage Layer（102～104 讲）
- [x] **102. Storage, Data Protection & Data Sharing Introduction** — 本章目录
- [x] **103. Storage Layer Overview**
- ⭐⭐ [Key Concepts & Architecture](https://docs.snowflake.com/en/user-guide/intro-key-concepts)（Database storage 一节）— 数据加载进表时，Snowflake 把它整理成内部优化的、**压缩的、列式**格式，存在云存储里；自动切成微分区（S2-8 已写）
- 存储按**压缩后**的大小计费（110 讲）

- [x] **104. Micro-partitions**
- ⭐⭐⭐ [Micro-partitions & Data Clustering](https://docs.snowflake.com/en/user-guide/tables-clustering-micropartitions) — 要点在 S2-8、S6-75 写过：50～500 MB（未压缩）、列式、自动划分、不可变、每个微分区记着元数据（值的范围、不同值的个数）
  - **值的范围 range of values = 每列在这个微分区里的最小值和最大值（min / max）**：查询的过滤条件落在某个微分区的 min～max 之外，就直接跳过它 → 剪枝 pruning（S6-75）；`SELECT COUNT(*)` 这类查询直接用元数据算，不用仓库（Q89）
  - **DML 也靠元数据**：DELETE、UPDATE、MERGE 都利用微分区元数据（"take advantage of the underlying micro-partition metadata"），先看每个微分区的 min / max，找出要改的那些微分区，再只重写它们；**删除整张表的所有行**是只改元数据的操作（metadata-only operation）
  - ❌ **S9 小测试 Q1 / Q2**（12-23，跳过算错）：这种文件就叫**微分区（micro-partitions）**（不是 partitions、segments）；大小 **50～500 MB（未压缩）**
  - ❌ **S9 小测试 Q4**（12-23）：INSERT 只**加新的**微分区，**不锁**已有的 → True。[文档](https://docs.snowflake.com/en/sql-reference/transactions)："Most INSERT and COPY statements write only new partitions"，能和别的 INSERT / COPY 并行；UPDATE / DELETE / MERGE 要重写已有微分区，会加锁
- 和本章的关系：微分区不可变，改数据 = 写新的微分区，旧的留给 **Time Travel → Fail-safe**（105 讲）；克隆就是共用同一批微分区（107 讲）

### 数据保护 Time Travel / Fail-safe / Cloning（105～108 讲）
- [x] **105. Time Travel & Fail-Safe**
- ⭐⭐⭐ [Understanding & using Time Travel](https://docs.snowflake.com/en/user-guide/data-time-travel)
  - 用途：恢复误删的对象；拷贝 / 备份过去某个时间点的数据；分析一段时间内数据怎么变的
  - **AT / BEFORE**：写在 SELECT、CREATE … CLONE 的对象名后面；三种参数 **TIMESTAMP**、**OFFSET**（距现在多少秒，写负数）、**STATEMENT**（query ID）；BEFORE(STATEMENT => id) = 那条语句执行之前；超出保留期就报错
  - **保留期 DATA_RETENTION_TIME_IN_DAYS**：默认 **1 天**；设成 0 = 关掉 Time Travel

    | | Standard | Enterprise 及以上 |
    |---|---|---|
    | Permanent 表 | 0 或 1 天 | **0～90 天** |
    | Transient / Temporary 表 | 0 或 1 天 | 0 或 1 天 |

  - 账号、数据库、schema、表上都能设；**数据库 / schema 上设了，里面新建的对象默认继承**（最近的上层优先，Q16）；账号默认值由 ACCOUNTADMIN 设；**MIN_DATA_RETENTION_TIME_IN_DAYS**（账号级）设下限，实际保留期 = 两者取大
  - 改保留期：调长 → 还在 Time Travel 里的数据留得更久；调短 → 超出新期限的数据移进 Fail-safe
  - 删数据库 / schema 时，子对象自己设的保留期**不算数**，跟父对象一样
  - **UNDROP**：恢复 Time Travel 期内删掉的对象，常考 **TABLE / SCHEMA / DATABASE**（还有 dynamic table、Iceberg 表、tag 等）；**view、materialized view 不在 UNDROP 的列表里**；同名对象已经存在会失败，要先改名；保留期是 0 的对象恢复不了
- ⭐⭐⭐ [Understanding & viewing Fail-safe](https://docs.snowflake.com/en/user-guide/data-failsafe)
  - Time Travel 结束后紧接着的 **7 天**，**不能配置**；只有 **Permanent 表**有（Transient、Temporary 没有）
  - ❌ **S9 小测试 Q8**（12-23）：Fail-safe 固定 **7** 天；题里 "non-configurable" = Fail-safe（1 是 Time Travel 默认，90 是 Time Travel 最大）
  - 只能**找 Snowflake Support** 恢复；best effort，要几小时到几天；不是给用户查历史数据用的
- ⭐⭐ [Continuous Data Protection](https://docs.snowflake.com/en/user-guide/data-cdp) — Time Travel 和 Fail-safe 都要额外的存储费（110 讲）；Transient 表没有 Fail-safe，就没有 Fail-safe 费用
- 📝 [Q4](题库.md#q4) 90 天 Time Travel → Enterprise（主归属 S2-11）
- 📝 [Q5](题库.md#q5) 能 UNDROP 的：Permanent 表、Transient 表（干扰项：view、MV 不能 UNDROP；Temporary 表会话结束就没了）
- 📝 [Q16](题库.md#q16) schema 5 天、数据库 10 天 → 新表继承 schema 的 5 天（主归属 S2-19）
- 📝 [Q19](题库.md#q19) Transient：还有 Time Travel，但没有 Fail-safe 费用（干扰项：Temporary 会话结束就没了，谈不上保护；External 表的数据不在 Snowflake 里）（主归属 S2-14）

- [ ] **106. Time Travel - Hands-on** — 实操（AT / BEFORE 查历史数据、UNDROP），考点见 105 讲

- [x] **107. Cloning**
- ⭐⭐⭐ [CREATE … CLONE](https://docs.snowflake.com/en/sql-reference/sql/create-clone) / [Cloning considerations](https://docs.snowflake.com/en/user-guide/object-clone)
  - **原理**：克隆只复制元数据，**指向源表当时已有的微分区**；之后哪边改数据，就写新的微分区，归那一边（[文档](https://docs.snowflake.com/en/user-guide/tables-storage-considerations)）
  - **由原理推出**：
    - 只复制元数据 → 刚克隆完**不占额外存储**；克隆很快，但不是瞬间完成，不锁源对象，克隆过程中源对象上的 DML 不会进克隆
    - 改数据 = 写新的微分区 → **只有改过的部分另算存储**（Q10）
    - 各写各的新微分区 → 克隆可写，和源对象**互相独立**：改一边，另一边不变
    - 旧微分区还在 Time Travel 里 → 能克隆过去某个时间点：`CREATE … CLONE … AT / BEFORE (…)`
    - 克隆还指着旧微分区 → 源表删了数据，克隆里还在，这部分照样收费（记在源表的 RETAINED_FOR_CLONE_BYTES，见 110 讲）
    - 克隆表的历史从克隆那一刻开始 → 克隆 database / schema 时，克隆里 **stream 的未消费记录读不到**（考试说明样题 2）；单独克隆 stream 则**继承原来的 offset**（[文档](https://docs.snowflake.com/en/user-guide/object-clone)）
  - **由特点推出应用场景**：
    - 快、不多占存储、可写、和源对象互相独立 → **开发 / 测试环境**：从生产库克隆一份随便改，不影响生产
    - 同上 → 高风险变更前**留一份快照**：改坏了，克隆还是原来的样子
    - 能克隆过去某个时间点 → 把误删 / 改坏**之前**的数据取回来
    - 只能在同一个账号里 → **不是异地备份**：区域或云出故障，克隆跟着一起挂（Q20 干扰项 D）
  - **推不出来、要背的规则**：
    - 克隆后的状态：会自动跑的都**暂停**——**Task** 默认 suspended（Q86）、**Automatic Clustering** 默认暂停（S6-76）、AUTO_INGEST = FALSE 的 **Pipe** 默认暂停；**Load metadata** 不跟着克隆（源表加载过的文件，克隆表还能再加载一次）
    - 能克隆：数据库、schema、表（含 dynamic table）、stream、task、stage、file format、sequence、alert 等；克隆数据库 / schema 会**连里面的对象一起克隆**
    - 不克隆：**external table**；**内部 named stage**（默认不克隆）；引用内部 stage 的 pipe
    - 权限：克隆数据库 / schema 时，**子对象**的授权跟着过去，数据库 / schema 本身的授权不带；单独克隆一张表默认不带授权（加 **COPY GRANTS** 才带，OWNERSHIP 除外）
- 📝 [Q10](题库.md#q10) 克隆后改 10% → 只有改过的数据另占存储（干扰项 A「只存元数据」是刚克隆完、还没改的时候）
- 📝 [Q86](题库.md#q86) 克隆的 task → Suspended

- [x] **108. Cloning - Hands-on** — 实操，考点见 107 讲

### 复制 Replication（109 讲）
- [x] **109. Replication**
- ⭐⭐⭐ [Introduction to replication and failover](https://docs.snowflake.com/en/user-guide/account-replication-intro)
  - 把源账号的对象复制到**同一个组织**的其他账号；**能跨区域、跨云**
  - 两种组：

    | | Replication group | Failover group |
    |---|---|---|
    | 是什么 | 一组对象作为整体复制到目标账号 | 能**故障切换**的 replication group |
    | 目标账号里 | 只读 | 只读；**提升（promote）**成 primary 后可读写 |
    | 版本 | 数据库、share 的复制：所有版本 | **Business Critical 及以上** |

  - 复制账号级对象（用户、角色、仓库、resource monitor、network policy、integration 等）也要 **Business Critical 及以上**
  - Secondary 对象**只读**；用 **REPLICATION_SCHEDULE** 定时刷新（也能手动刷新）；同一个组里的对象保证是同一时间点的
  - 不复制：temporary 表、external table；**从 share 建的数据库**（imported database）不能复制；Time Travel / Fail-safe 数据两边各管各的
  - 费用：**数据传输 + 刷新用的算力**，都算在**目标账号**上；目标账号还付副本的存储费
  - **由特点推出应用场景**：
    - 能跨区域、跨云 + failover group 能提升成 primary → **容灾 / 业务连续性**：区域或云出故障时 failover，恢复后 failback（Q20）
    - 能跨区域、跨云 → **跨区域 / 跨云共享**的前一步（direct share 只能给同区域，见下）；**账号迁移**（换区域 / 换云）
    - secondary 靠 refresh 和 primary 保持一致 → **不是备份**：primary 上误删、改坏，下次 refresh 也会同步过去；防误操作靠 Time Travel / Fail-safe（105 讲）
- ⭐⭐ [Client Redirect](https://docs.snowflake.com/en/user-guide/client-redirect) — **Business Critical 及以上**；用 **connection** 对象生成一个不带账号名的 URL；故障切换时把另一个区域的 connection 提升为 primary，客户端还用同一个 URL，自动连过去
- 跨区域共享数据也要靠复制：direct share 只能给同区域的账号（111 讲）
- 📝 [Q20](题库.md#q20) 云厂商出故障 → failover group 到另一个区域 + 另一个云（干扰项 C 同区域同云挡不住云厂商故障；D 克隆还在同一个账号里）
- 📝 [Q104](题库.md#q104) Replication and failover groups（干扰项：Snowgrid 是 Snowflake 跨云跨区域技术的名字，不是要配置的功能；Data clean rooms 是合作分析用的）
- 🆚 **COPY INTO / Replication / Clone / Data Sharing 别混**（2026-12-21 整理）

  | | 在什么之间 | 跨区域 / 跨云 | 结果 | 主要应用场景 | 题眼 |
  |---|---|---|---|---|---|
  | **COPY INTO**（79～89 讲） | stage 里的**文件** ↔ **表**：`COPY INTO <table>` 加载，`COPY INTO <location>` 卸载 | 不涉及 | 表里的普通数据，可读写；用自己的仓库 | 外部文件批量加载进表；表导出成文件 | 文件、stage、load / unload |
  | **Replication**（本讲） | **账号 ↔ 账号**（同一个组织） | ✅ 就是为这个设计的 | secondary **只读**，要 refresh 才同步；付数据传输 + 刷新算力 | **容灾**、跨区域共享、账号迁移；**不是备份**（推导见上） | 别的区域 / 别的云、DR、failover、secondary |
  | **Clone**（107 讲） | **同一个账号**里 | ❌ | 只复制 metadata，可读写；改了的部分才另占存储 | **开发 / 测试环境**、留快照、取回过去的数据；**不是异地备份**（推导见 107 讲） | 同账号快速复制一份、不多花存储 |
  | **Data Sharing**（111 讲） | provider 账号 → consumer 账号 | ❌ 只限同区域；跨区域要先 replication 或用 listing | 不复制数据，consumer 只读 | 给合作方、客户、其他部门**实时看**同一份数据 | 给别的账号看数据、不复制 |

### 存储计费 Storage Billing（110 讲）
- [x] **110. Storage Billing**
- ⭐⭐⭐ [Understanding storage cost](https://docs.snowflake.com/en/user-guide/cost-understanding-data-storage)
  - 收费的存储：stage 里的文件（加载 / 卸载用的）、表的数据（含 **Time Travel** 历史数据）、**Fail-safe** 数据、克隆还在引用的已删数据
  - 按每天**压缩后**的存储量算**月平均**，每 TB 固定单价（Capacity / On Demand、地区不同，单价不同）
  - Time Travel / Fail-safe 一般只存改过的部分；**表被 DROP 或 TRUNCATE 时才存整张表**
  - 内部 stage 里的文件只收普通存储费，没有 Time Travel / Fail-safe 费用
- ⭐⭐⭐ [Data storage considerations](https://docs.snowflake.com/en/user-guide/tables-storage-considerations)
  - 克隆的存储：**字节归最初写入它的那张表**，也算在那张表上；源表删掉、克隆还在用的部分记为 RETAINED_FOR_CLONE_BYTES
  - 频繁更新的表，Time Travel + Fail-safe 的存储可能比活跃数据大很多倍
  - 短命的表（不到 1 天，如 ETL 中间表）建成 **transient**，省掉 Fail-safe 费用；长期用的表（如事实表）要用 permanent
- 查存储用量（ACCOUNT_USAGE 里）：

  | 视图 | 粒度 | 内容 |
  |---|---|---|
  | **ACCOUNT_USAGE.TABLE_STORAGE_METRICS** | **每张表** | ACTIVE_BYTES、TIME_TRAVEL_BYTES、FAILSAFE_BYTES、RETAINED_FOR_CLONE_BYTES；**已经删了、还在收费的表也在里面**；Information Schema 里也有 |
  | ACCOUNT_USAGE.DATABASE_STORAGE_USAGE_HISTORY | 每个数据库，每天 | 数据（含 Time Travel）、Fail-safe 的平均字节数 |
  | ACCOUNT_USAGE.STORAGE_USAGE | 整个账号，每天 | 表、内部 stage、Fail-safe 的平均字节数 |

- 📝 [Q26](题库.md#q26) 一张表最详细的存储信息 → TABLE_STORAGE_METRICS（干扰项：STORAGE_USAGE 是整个账号的；SHOW TABLES、DESC TABLE 看不到 Time Travel、Fail-safe 的字节数）

### 数据共享 Secure Data Sharing（111～112 讲）
- [x] **111. Secure Data Sharing**
- ⭐⭐⭐ [About Secure Data Sharing](https://docs.snowflake.com/en/user-guide/data-sharing-intro)
  - **不复制、不移动数据**：consumer 直接读 provider 的数据，provider 一改 consumer 马上看到
  - **Provider**：建 share，付**存储费**；**Consumer**：从 share 建数据库，**只付自己仓库的算力**，不占存储
  - 共享出去的对象全部**只读**
  - 四种共享方式：

    | | 是什么 |
    |---|---|
    | **Direct share** | 把 share 直接给**同区域**的指定账号 |
    | **Listing** | share + 元数据（描述、样例查询等）做成数据产品；能跨区域、上 Marketplace、收费（113 讲） |
    | Data Exchange | 自己拉一组账号，在组里发布（116 讲，不考） |
    | Data clean room | 合起来分析，看不到对方的原始数据（115 讲） |

- ⭐⭐⭐ [Provider：建 share](https://docs.snowflake.com/en/user-guide/data-sharing-provider)
  - **Share** 是一个有名字的对象，装着：数据库 / schema / 对象上的权限 + 能访问的 consumer 账号
  - 只有 **ACCOUNTADMIN** 或有 **CREATE SHARE** 权限的角色能建 share
  - 能共享：table、dynamic table、external table、Iceberg table、**secure view**、secure MV、UDF 等；官方**强烈推荐共享 secure view / secure UDF，不要直接共享表**（Q97）
  - **SECURE_OBJECTS_ONLY**：默认 TRUE，只能放 secure 对象；设成 FALSE 才能放**非 secure 的 view、UDF**；设了 FALSE 就改不回来（S4 secure view 笔记也写了）
  - **多个数据库**：一个 share 只能对**一个**数据库授 USAGE；secure view 引用了别的数据库时，给 share 授那些数据库的 **REFERENCE_USAGE**（[文档](https://docs.snowflake.com/en/user-guide/data-sharing-multiple-db)，Q113）
  - 也能通过 **database role** 把权限授给 share（S4 已写）
- ⭐⭐⭐ [Consumer：用共享的数据](https://docs.snowflake.com/en/user-guide/data-share-consumers)
  - `CREATE DATABASE … FROM SHARE` 建一个**只读**的 imported database；**一个 share 在一个账号里只能建一个数据库**（"A share can only be consumed once per account."）
  - ❌ **S9 小测试 Q10**（12-23）：consumer 从 share 建的是 **database**（不是 schema / table / view；那些都在这个数据库里面）
  - 建几个 share、每个 share 加几个账号：**没有硬性上限**（S9 小测试 Q9 ✔）
  - 不能：增删改数据、在里面建对象、克隆、Time Travel、复制
  - 要让本账号的其他角色能查：授 **IMPORTED PRIVILEGES**
  - **Resharing**：provider 允许的话，consumer 可以在自己的库里建 secure view，把数据再共享给**同一组织**的账号；组织外不行
- ⭐⭐⭐ [Reader accounts](https://docs.snowflake.com/en/user-guide/data-sharing-reader-create)
  - 给**没有 Snowflake 账号**的 consumer 用；provider 建（CREATE MANAGED ACCOUNT … TYPE = READER）、拥有、管理
  - **provider 付 reader account 里仓库的全部算力**（可以用 resource monitor 限制）
  - 只能读建它的那个 provider 的数据；不能加载、修改数据（INSERT、UPDATE、COPY INTO 表都不行）
- 跨区域 / 跨云：direct share **只能给同区域**的账号；别的区域要先用 **replication** 把数据库和 share 复制过去（109 讲），或者用带 **Cross-Cloud Auto-Fulfillment** 的 listing（113 讲）
- 📝 [Q94](题库.md#q94) SECURE_OBJECTS_ONLY = FALSE ⚠️ 单选题却给了 ABD；文档：FALSE 以后能放非 secure 的 view 和 UDF，stored procedure、storage integration 都共享不了 → 单选选 **A**（文档举的例子就是 non-secure views）
- 📝 [Q97](题库.md#q97) 共享一部分数据 → secure view（干扰项：dynamic table、external table 都不是用来限定共享范围的）
- 📝 [Q98](题库.md#q98) 跨两个数据库的 share → A（share 是账号级对象）⚠️ 文档：一个 share 只能对一个数据库授 USAGE，另一个库授 REFERENCE_USAGE，所以 A「两个库都授 USAGE」不完全对；B / C / D 更不对，按排除选 A
- 📝 [Q100](题库.md#q100) 同区域两个账号 → data share（干扰项 A 克隆不能跨账号；D reader account 是给没有 Snowflake 账号的人用的）
- 📝 [Q113](题库.md#q113) REFERENCE_USAGE
- 📝 [Q116](题库.md#q116) consumer 只付算力（干扰项 D：数据不会复制到 consumer 的账号，不占存储）（还需 S2-31）

- [x] **112. Secure Data Sharing - Hands-on** — 实操（建 share → 授权 → 加账号、reader account），考点见 111 讲

### Marketplace / Native Apps / Clean Rooms / Data Exchange（113～116 讲）
- [x] **113. Data Marketplace Hands-on**
- **Snowflake Marketplace**：Snowsight 里的数据市场；第三方 provider 把数据（还有 Native App）做成 **listing** 发上去，consumer 浏览、拿来直接用
- ⭐⭐⭐ Consumer：从 Marketplace 拿数据（[文档](https://docs.snowflake.com/en/collaboration/consumer-listings-access)）
  - 权限：**ACCOUNTADMIN**，或有 **CREATE DATABASE + IMPORT SHARE** 的角色
  - **Get**：listing 已经在自己的区域 → 马上拿到；可以起数据库名、选哪些角色能用
  - **Request**：向 provider 申请——数据还没复制到自己的区域，或 limited trial 想要完整数据（Q99）
  - 拿到后：自己账号里多一个从 listing 建的**只读数据库**（底层就是 share：不复制数据，不付存储）；用**自己的仓库**查，能和自己的数据 join（Q95）；给别的角色用，授 **IMPORTED PRIVILEGES**
  - Consumer 不能：发布 listing、拿它再做成 listing、改 provider 的结构、设访问的安全参数——这些都是 provider 的事
- ⭐⭐⭐ Provider：发 listing（[About listings](https://docs.snowflake.com/en/collaboration/collaboration-listings-about)）
  - **Listing** = share（或 Native App）+ 标题、描述、样例 SQL 等元数据；比 direct share 多：能**跨区域 / 跨云**、能**收费**、能上 Marketplace 让人搜到
  - 两种：

    | | 谁能看到 | 要点 |
    |---|---|---|
    | **Private listing** | 只有**指定的账号**；**不出现在 Marketplace 搜索里** | 在 **Who can access** 里填 consumer 的**组织名和账号名**（Q115） |
    | **Public listing** | 发在 **Snowflake Marketplace** 上，**所有账号**都能搜到、都能拿（Q96） | 先建 **provider profile**；要经过 Snowflake 审核 |

  - 访问方式：**Free**（private / public 都行）/ **Limited trial**（只在 Marketplace；先用一部分或用一段时间，1～90 天，完整的要 Request；Q114）/ **Paid**（private / public 都行）
  - **Cross-Cloud Auto-Fulfillment**：自动把数据复制到 consumer 所在的区域，provider 不用自己做 replication；要先由 **ORGADMIN 给账号开启**，否则设不了复制计划；复制的费用 provider 付
- 📝 [Q95](题库.md#q95) Marketplace 的数据能和自己的环境集成（干扰项：不能再发布、不能改 provider 的结构）
- 📝 [Q96](题库.md#q96) 同区域「任何账号」都能拿 → public listing ⚠️ 社区 B 100%；但 direct share 要 provider 一个个加账号，做不到「任何账号」；public listing 发在 Marketplace 上谁都能拿 → 按文档倾向题库给的 **A**
- 📝 [Q99](题库.md#q99) consumer 能 request 数据（干扰项：发布 listing、拿它再做 listing、设访问的安全参数，都是 provider 的事）
- 📝 [Q114](题库.md#q114) Limited trial listing
- 📝 [Q115](题库.md#q115) 发布 private listing 前，在 Who can access 里填 consumer 的组织名和账号名
- 📝 新题库 第 109 题 ✔（收费 + 所有区域 + 很多客户 → listing）
- ❌ **新题库 第 50 题**：设不了 listing 的复制计划 → 账号还没开 auto-fulfillment，请 **ORGADMIN** 开启（错选「找出并修改不兼容的数据库引用」）
- ❌ **新题库 第 65 题**：收费、只给**几个**合作方 → **private listing**；private listing 也能收费（错选 public listing：所有人都能搜到）
- ❌ **新题库 第 113 题**：不进 Marketplace 搜索、只有受邀的能看 → **private listing**（错选「Personalized Data Exchange」：不是 listing 的类型）
- 🆚 **Direct share / Listing 别混**（2026-12-23 整理）
  - 关系：**Secure Data Sharing** 是底层技术（不复制数据、只读、provider 付存储、consumer 付算力）；direct share 和 listing 都用它，**listing 里装的还是 share**（或 Native App）

    | | **Direct share**（111 讲） | **Listing**（本讲） |
    |---|---|---|
    | 给谁 | provider 一个个加的**指定账号** | private：指定账号；public：Marketplace 上**所有账号** |
    | 跨区域 / 跨云 | ❌ 只能**同区域**（要跨就先自己做 replication） | ✅ **auto-fulfillment** 自动复制（ORGADMIN 先开启） |
    | 收费 | ❌ | ✅ private、public 都能收费；还有 limited trial |
    | 元数据 | 没有 | 标题、描述、样例 SQL 等 |
    | 能搜到吗 | 不能 | public 能在 Marketplace 搜到；private 搜不到 |
    | Consumer 怎么拿 | `CREATE DATABASE … FROM SHARE` | **Get**，或向 provider **Request** |
    | 能装什么 | 数据 | 数据，或 **Native App** |

  - 题眼：同区域、给某个账号、不收费 → direct share（Q100）；要**收费** / **别的区域** / 很多客户 → listing（新 65、新 109）；**任何账号** → public listing（Q96）；只给**几个**、**搜不到** → private listing（新 65、新 113、Q115）
  - ⚠️ 选项里的「Secure Data Sharing」「direct share」= 不能收费、只能同区域的直接共享；题目有收费、别的区域、Marketplace 就不选它

- [x] **114. Native App Framework [COF-C03]**
- ⭐⭐⭐ [About the Snowflake Native App Framework](https://docs.snowflake.com/en/developer-guide/native-apps/native-apps-about) — 把**数据 + 业务逻辑**（Streamlit 界面、stored procedure、函数）打包成应用，分享给别的 Snowflake 账号
  - **Application package**（provider 这边）：装着数据内容、应用逻辑、元数据、setup script，还有版本（versions / patches）
    - **Manifest file**：应用的配置（setup script 在哪、版本等）
    - **Setup script**：consumer 安装、升级时执行的 SQL
  - **Application 对象**（consumer 这边）：装在 **consumer 账号**里的数据库对象（考试说明 1.3 的 Applications）
  - 发布：通过 **Snowflake Marketplace** 或 **private listing**；可以免费也可以收费
  - provider 发新版本 / 补丁，逐步推给 consumer

- [x] **115. Data Clean Rooms [COF-C03]**
- ⭐⭐⭐ [Snowflake Data Clean Rooms](https://docs.snowflake.com/en/user-guide/cleanrooms/about) — 多方的数据放在一起分析，但**谁都看不到对方的原始数据**，只能拿到**聚合结果**
  - 能跑哪些分析由**模板（template）**事先定好
  - 用法：Snowsight 里的界面（点选），或者开发者 API
  - 版本：提供数据的一方要 **Enterprise**；只跑分析的一方 Standard 也行
  - 费用：跑分析的一方付
  - 文档里的角色：owner（建 clean room）、data provider（提供数据）、analysis runner（跑分析）

- [x] **116. Data Exchange**（Data Exchange 不在考试说明里，跳过）
- ⭐ [Data Exchange](https://docs.snowflake.com/en/user-guide/data-exchange) — 自己建的数据中心，只有**邀请进来的成员**能用，管理员决定谁当 provider、谁当 consumer；不是所有账号都开通（只用来排除 Q96 的干扰项 C）

- [x] **小测试7: Storage, Data Protection & Data Sharing**（10 题，题目和解析在 [小测试.md](小测试.md)）：第一次（12-23）5/10。错 Q4 / Q8 / Q10，跳过 Q1 / Q2（算错），已在 104 / 105 / 111 讲标 ❌
