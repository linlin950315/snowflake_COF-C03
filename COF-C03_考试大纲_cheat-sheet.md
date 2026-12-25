# COF-C03 考试大纲 Cheat Sheet（按 Domain）

依据 [SnowProCoreStudyGuideC03.pdf](SnowProCoreStudyGuideC03.pdf)（Last Updated: July 8, 2026）的 objectives 顺序，内容来自 [S_2](S_2_串成一条线.md) / [S4](S4_必背清单.md) / [S_5](S_5_串成一条线.md) / [S_6](S_6_串成一条线.md) 串成一条线和 [学习清单](COF-C03_学习清单.md)（都按官方文档核对过）。
**粗体英文** = 考试说明或官方文档的原词。〔❌模1 Qn〕 = [模拟第 1 套](模拟第1套.md)的错题（12/24，20 / 40），〔❌小测试 n〕〔❌Udemy Sx Qn〕〔❌新题库 n〕同理，❌❌ = 至少错过两次；错得最多的两类见文末附 3；**所有错题（82 题）都在附 4**。🧠 = 口诀 / 规律，先背这一行，再看下面的英文原词。只考 GA 6 个月以上的功能：考试说明写明 **Default warehouse for Notebooks**、**Openflow** 不考。

| Domain（Weighting） | 一条线 |
|---|---|
| 1.0 Snowflake AI Data Cloud Features and Architecture（**31%**） | 3 roots：storage / compute 分离、micro-partition 只换不改、object hierarchy 往下继承 |
| 2.0 Account Management and Data Governance（**20%**） | 一个请求过关：network → authentication → access control → governance → encryption → monitoring |
| 3.0 Data Loading, Unloading, and Connectivity（**18%**） | files → stage → table（倒过来就是 unload）；batch / file arrival / rows 三种加载 |
| 4.0 Performance Optimization, Querying, and Transformation（**21%**） | 一条查询：cache → queue → read（pruning）→ compute → diagnose |
| 5.0 Data Collaboration（**10%**） | micro-partition 不复制 → clone / Time Travel / sharing；跨区域靠 replication / listing |

---

## 总纲：3 个 roots（Domain 1、4、5 都从这里推）

```
【Cloud services】the "brain"：管入口（authentication, access control）、管元数据（metadata management）、管优化（query parsing and optimization）
        │                 → billed only for the portion exceeding 10% of daily warehouse usage
【Compute】出力干活：virtual warehouses = MPP compute clusters，各自独立 → per-second billing, 60-second minimum
        │                 （所有仓库读同一份数据）
【Database storage】只管存：micro-partitions（compressed, columnar） → billed on average daily storage, per TB per month
```

1. **Separation of storage and compute** → 仓库能 resize dynamically、auto-suspend / auto-resume、互不影响；Resource monitors "work for warehouses only" → serverless 的花费用 **Budgets**。
2. **Micro-partitions 只换不改**（改一行，含它的 micro-partitions 都要 recreated）→ 旧版本留着 = **Time Travel** → 再 7 天 = **Fail-safe**；**zero-copy cloning** 指向同一批 micro-partitions；**stream offset** "is located between two table versions"。
3. **Organization → Account → Database → Schema → objects**：parameters 往下继承、下层 **override** 上层；**editions** 往上叠。

### 跨 Domain 的规律（先背这张）

| 规律 | 能推出什么 |
|---|---|
| **越具体越优先** | parameters：下层 > 上层；network policy：integration > user > account；future grants：schema > database；file format：COPY > stage > table；masking：直接绑列 > tag |
| **serverless = 不用你的仓库** | Resource monitor 管不到 → 用 **Budget**。成员：Snowpipe、Automatic Clustering、MV 维护、Search Optimization、QAS |
| **谁的仓库跑，谁付 compute** | share：consumer 付；例外 = **reader account**，provider 付；replication：**target account** 付 |
| **task 和 alert，新建时是停的** | 都是 suspended，要 `RESUME`；克隆出来的 task 也是停的。仓库相反：建好默认就启动 |
| **原件在别处，只能读** | share 来的数据库、replication 的 secondary、external table → **read-only**；**clone** 是同账号里独立的对象 → 可读写 |
| **一条慢加大，很多条排队加集群** | spilling → **scale up**；queuing → **scale out**；读太多 → **clustering** |
| **看名字分前后** | **VALIDATION_MODE** = 加载前检查，不加载；**VALIDATE** = 加载后查错；**SKIP_HEADER** = 加载时跳过表头；**HEADER** = 卸载时写表头 |

---

## Domain 1.0: Snowflake AI Data Cloud Features and Architecture（31%）

### 1.1 Describe and use the Snowflake architecture

> 🧠 三层：Cloud Services **动脑**，Compute **动手**，Storage **存着**。
> 收费也是三样：**算**（compute）、**存**（storage）、**传出去**（egress）；传进来免费。

- 架构名：**hybrid of shared-disk and shared-nothing**。shared-disk = 中央存储所有仓库都能读；shared-nothing = 每个 MPP cluster 在本地存一部分数据来算。
  - shared-disk 的问题：shared storage 是 **single point of failure**；shared-nothing 的问题：storage 和 compute 绑在一起，不能单独扩。
- **SaaS / cloud native**：no hardware to select, install, configure, or manage；maintenance and upgrades by Snowflake；**不能 SSH**；不能跑在 on-premises / hosted 私有环境。Cloud platforms：**AWS / Azure / GCP**。
- **Cloud Services layer**：管入口（**authentication**、**access control**）、管元数据（**metadata management**）、管优化（**query parsing and optimization**）、管基础设施（**infrastructure management**）。⚠️ metadata 描述 storage 里的数据，但归 **Cloud Services** 管。
- **Compute layer**（课程 / 题库叫 **Query Processing layer**）："Warehouses are required for queries, as well as all **DML operations, including loading data into tables**"。判断法：用 CPU 处理数据的 → Compute；管理、记账、认人 → Cloud Services。特征：仓库大小**随时能调**、启停**能自动**；按**秒**计费，不按小时 〔❌❌小测试 2〕
- **Database storage layer**：structured / semi-structured / unstructured 都存成 **compressed, columnar** 格式；用户看不到、不能直接访问。
- Billing 三类：**compute**（warehouses + serverless features + cloud services 超过 10% 的部分）/ **storage**（compressed, average daily, per TB per month）/ **data transfer**（ingress 免费，**egress** 收费）。

**Compare and contrast the different Snowflake editions**（高版本包含低版本全部功能）

> 🧠 Enterprise = **多·久·快·藏·查·换**；Business Critical = **钥匙·专线·合规·切换**；VPS = **独占**。
> 题目说「性能、治理」→ Enterprise；说「自己的 key、private connectivity、failover」→ Business Critical。

| Edition | 记住 |
|---|---|
| **Standard** | Time Travel **up to 1 day**；Automatic Clustering 也能用 |
| **Enterprise** | 多 = **multi-cluster warehouses**；久 = **up to 90 days** Time Travel；快 = **materialized views / Search Optimization / Query Acceleration**；藏 = **column-level security**（masking）、row access policies、tag-based masking、privacy policies；查 = ACCESS_HISTORY、data lineage；换 = **periodic rekeying** |
| **Business Critical** | 钥匙 = **Tri-Secret Secure**；专线 = **PrivateLink**；合规 = HIPAA / PCI DSS；切换 = **failover groups**、**Client Redirect**、account object replication |
| **Virtual Private Snowflake (VPS)** | 最高版本；"do not share any type of **hardware resources** with accounts outside the VPS"；**dedicated metadata store and pool of compute resources** |

- Edition 决定 **unit costs for the credits and the data storage**；另外影响单价的是 **region** 和 **On Demand / Capacity**。版本不限存储容量、不限 credit 用量 〔❌模1 Q38〕

### 1.2 Use Snowflake interfaces and tools

> 🧠 网页 = **Snowsight**；新命令行、管 app = **Snowflake CLI**；老命令行 = **SnowSQL**；写代码 = **VS Code**。
> PUT / GET 要碰本地文件 → 用命令行，不能在 Snowsight worksheets 里跑。

| 工具 | 原文要点 |
|---|---|
| **Snowsight** | web interface；worksheets、加载向导（每个文件最大 **250 MB**、一次最多 **250 files**）；**PUT / GET 不能在 Snowsight worksheets 里跑**；取消正在跑的查询 → 回到**运行它的那个 worksheet** 取消 〔❌模1 Q20〕；共享 worksheet：**Link with View + Run** 只能看内容，View + Run 要运行或看结果得有 **worksheet role** 〔❌模1 Q29〕 |
| **Snowflake CLI**（`snow`） | **create, manage, update, and view apps**：Streamlit、Native Apps、Snowpark；也能跑 SQL；新工作首选。Templating：**STANDARD** `<% var %>` + **LEGACY** `&var` 默认启用，**JINJA** `{{ var }}` 要手动开 ⚠️ 题库答案记 **LEGACY + JINJA** 〔❌❌小测试 17〕。连接写在 `config.toml` / `connections.toml`；环境变量 **SNOWFLAKE_ROLE** 盖过 config.toml 的 role（题库答案） 〔❌小测试 19〕；Linux / macOS / Windows |
| **SnowSQL** | "**a legacy command-line client**"；跑 SQL、PUT / GET、load / unload |
| **IDE integrations (Visual Studio Code)** | VS Code extension 读 **`connections.toml`** 〔❌小测试 20〕 |
| Workspaces + Git | **edit, commit, and push files**（Streamlit、notebook 文件也行）；只克隆进来的 Git repository 对象不能 commit |

### 1.3 Differentiate Snowflake object hierarchy and types

> 🧠 Account 级 = 管人（user、role）、管算力和钱（warehouse、resource monitor）、管门（network policy、integration）、最大的容器（database、share）。
> 其余装数据、处理数据的基本都在 **schema** 级。

- **Organization and account objects**：Organization（**ORGADMIN**，文档说之后改用 **GLOBALORGADMIN**）→ Account。**Account identifier** 推荐 **`orgname-accountname`**，旧写法 **account locator**。Account 是**最强的 isolation boundary**（部门要隔离 + 统一管理 → 一个 Organization 下多个 Account）。
- **Account-level**：user、role、warehouse、database、share、resource monitor、network policy、integration。
- **Schema-level**（要写成 `db.schema.object`）：table、view、stage、file format、sequence、UDF、stored procedure、pipe、stream、task。
- **Securable object** = "An entity to which access can be granted"；授权时 role / user 是**接受**权限的一方（grantee）。
- 标准表上的 **PRIMARY KEY / UNIQUE / FOREIGN KEY** 只在元数据上标出来，**不强制**（只有 **NOT NULL** 强制；CHECK 也强制，但 2026-04 才 GA，不考） 〔❌模1 Q4〕

| Database object | 原文要点 |
|---|---|
| **Stages** | 文件存放位置：internal / external（详见 3.1） |
| **Tables / Views** | 见 1.5 |
| **User-Defined Functions (UDFs)** | **scalar**（一行 → 一个值）、**UDTF**（一行 → 多行，`TABLE(...)`）、**UDAF**（多行 → 一个值，只有 Python）；必须 return a value，不能 DDL / DML；SQL UDF 可引用 **table, view, or other function**（选项里选 **View** 〔❌❌小测试 10〕）；handler：SQL、JavaScript、Python、Java、Scala |
| **Stored procedures** | 用 `CALL`，能 DDL / DML；默认 **owner's rights**，可改 **caller's rights**（`EXECUTE AS CALLER`） |
| **File formats** | 见 3.1 |
| **Pipes** | 装一条 COPY INTO 的对象（Snowpipe，见 3.2） |
| **Shares** | 见 5.2 |
| **Sequences** | 生成 unique numbers，**not gap-free** |
| **ML models** | Snowflake ML / ML Functions 训练出的模型实例，产生存储费用 |
| **Applications** | **Native App** 装进 consumer 账号后的对象（见 5.3） |

**Session and context variables / Parameter hierarchy / Parameter precedence**
- 三类 parameters：**Account**（只能在账号级设）/ **Session**（Account → User → Session）/ **Object**（Account → Database → Schema → Table）。
- 🧠 离对象最近的说了算。**lower level overrides higher level**：database `DATA_RETENTION_TIME_IN_DAYS = 10`、schema `= 5` → 新表 **5 天**。
- Context functions：`CURRENT_ROLE()` 只返回 **primary role**；`IS_ROLE_IN_SESSION()` 看 role hierarchy 和 secondary roles；share 里 `CURRENT_ROLE` / `CURRENT_USER` 返回 NULL，用 `CURRENT_ACCOUNT`。

### 1.4 Configure virtual warehouses

> 🧠 **一条慢 → 加大（up）；很多条排队 → 加集群（out）；互相抢 → 拆仓库；吃内存的 ML → Snowpark-optimized**。
> Credits 每大一号 ×2；Standard policy 怕排队，Economy 怕花钱。

**Types**
- 虚拟仓库 = **named abstraction for one or more compute nodes**，节点由 Snowflake 管，不用自己搭 〔❌Udemy S5 Q1〕
- **Standard (Gen 1 and Gen 2)**：Gen2 = 更快的硬件，只用于 standard warehouse。
- **Snowpark-optimized**：每个节点 **more memory**（默认 **16x**），适合 **memory-intensive** 的 Snowpark / ML training。不是更便宜，也不是并发更高。ML 训练太慢 → 它 〔❌模1 Q9〕
- 1 size up = 资源和 credits **翻倍**：XS 1 / S 2 / M 4 / L 8 / XL 16 credits per hour。L × 4 h = 32；3 个 M cluster × 1 h = 12。
- **Resizing**：正在跑的查询**不受影响**；新资源只给 queued 和之后的查询。

**Scaling policies**（multi-cluster，**Enterprise**）

```
MIN_CLUSTER_COUNT = MAX → Maximized mode：一开就全开，没有 scaling policy
MIN < MAX              → Auto-scale mode：
   ├ Standard（default）：一有 queuing 就加 cluster → "Prevents/minimizes queuing"
   └ Economy：预计新 cluster 能忙满 6 minutes 才加 → "Conserves credits"，可以排一会儿队
```

- **mode** 回答「会不会变」，**policy** 回答「什么时候加」。
- **MIN_CLUSTER_COUNT** = **最少几个 cluster**（仓库 > cluster > node）；不是 node 数，也不是排队的查询数 〔❌Udemy S5 Q9〕

**Warehouse type and configurations based on use cases / Best practices**

| 症状 / workload | 选 | 别选 |
|---|---|---|
| **Complex queries**：一条查询慢、**bytes spilled** | **Scale up**（size up）或分小批 〔❌模1 Q28〕 | scale out |
| **High concurrency**：BI and reporting 用户多、**queuing** | **Scale out**（multi-cluster, Auto-scale + Standard） | scale up、QAS |
| **Data loading** + **Ad-hoc queries** + BI 挤在一个仓库 | **separate warehouses per workload**（**Different teams** 也各用各的） | 改 multi-cluster |
| 挂起后第一条查询慢 | 调长 **AUTO_SUSPEND**（warehouse cache 被清空了） | 变大、加 cluster |
| 负载下降 | **Scale down / Scale in**，空闲就 **Auto-Suspend** | — |

- 默认值：**AUTO_SUSPEND 600** 秒、**AUTO_RESUME TRUE**、**INITIALLY_SUSPENDED FALSE**、**MAX_CONCURRENCY_LEVEL 8**、**STATEMENT_TIMEOUT_IN_SECONDS 172800**（2 天）。
- AUTO_SUSPEND 太短也浪费：每次 resume 至少收 60 秒。性质相近（**homogeneous**）的查询放同一个仓库。

### 1.5 Explain Snowflake storage concepts

> 🧠 表：**只有 Permanent 有 Fail-safe**；Temporary 跟 session 走，Transient 留到 drop。
> View：Standard 存**查询**，Materialized 存**结果**，Secure 藏**定义**。
> Clustering：先看 WHERE，再看 JOIN；depth 越小越好；**改数据才重排，SELECT 不会**。

**Micro-partitions**
- **50–500 MB uncompressed**；columnar；"**derived automatically**"，用户不能定义。 〔❌Udemy S9 Q1 / Q2〕
- 每个记着每列的 **range of values (min / max)** 和 **number of distinct values** → **pruning**、`COUNT(*)` 不用仓库（**Metadata-based Result**） 〔❌小测试 65〕；DML 也 "take advantage of the underlying micro-partition metadata"。

**Data clustering（聚类）**
- **Natural clustering**：数据在 micro-partitions 之间的分布，由**加载顺序**决定。
- **Clustering depth**：查一个值平均要扫几个重叠的 micro-partitions；**越小越好**；空表 = 0。
- **Clustering key**：**one or more columns or expressions** 〔❌❌Udemy S6 Q7〕；适合 **multi-terabyte** 的大表（选项里选 **1 TB** 〔❌Udemy S6 Q6〕）、按 key 过滤 / 排序的查询。**Automatic Clustering** 是 serverless，Standard 就有；clustering metadata 按**每张表**记录，看到 **across tables** = 没有这种 metadata 〔❌❌Udemy S6 Q4〕
- Clustering key 选哪种列：**selective filters**（WHERE）里最常用的列，其次是 **join predicates** 里最常用的列；基数太高、太低都不好 〔❌模1 Q16 / Q19〕
- 改了数据的 DML（INSERT / UPDATE / DELETE / **MERGE** / **COPY**）才会触发 Automatic Clustering 重新聚类；SELECT 只是受益 〔❌模1 Q7〕

**Table types**

| Table | Time Travel | Fail-safe | 要点 |
|---|---|---|---|
| **Permanent** | 0–1 天（Standard）/ **0–90 天**（Enterprise） | **7 天** | `SHOW TABLES` 的 kind 显示 **TABLE** |
| **Temporary** | 0–1 天 | 无 | 只活在 **session** 里（JP：仮テーブル） |
| **Transient** | 0–1 天 | **无** | 跨 session 存在到被 drop；省 CDP 存储费（JP：一時テーブル）；大而常变的表 → transient + 定期复制到 permanent 〔❌模1 Q24〕 |

- **Apache Iceberg™**：**open table format**：**ACID transactions**、**schema evolution**、**hidden partitioning**、**table snapshots**；数据通常在你的云存储（**external volume**）；catalog = Snowflake 或 external（Glue、**Snowflake Open Catalog** = "a managed service for **Apache Polaris**"）。
- **External**：数据在 external stage 的文件里；Snowflake **只存 file-level metadata**；read-only 〔❌❌小测试 5〕。
- **Dynamic**：写一条查询，Snowflake 按 **TARGET_LAG** 自动刷新（见 3.2）。

**View types**
- **Standard**：只存查询，每次现算。
- **Materialized**：存结果、Snowflake 后台维护（serverless，花 credit）；**只能查一张表**（不能 join、不能 window function） 〔❌Udemy S6 Q2〕；**Enterprise**。
- **Secure**：藏起 view definition，**可能更慢**；standard 和 materialized view 都能设成 secure；share 默认只能放 secure object。

### 1.6 Explain AI/ML and application development features

> 🧠 **Search 搜文本，Analyst 查表，AI SQL 处理内容，ML 预测数字**。
> **Notebooks 写和试，Streamlit 做界面，Snowpark 写代码处理数据**。
> 用 **Python** 连 Snowflake = **Snowpark API + Streamlit in Snowflake** 〔❌❌小测试 25〕

| Feature | 原文一句话 | 题眼 |
|---|---|---|
| **Snowflake Notebooks** | Snowsight 里的 cell-based 开发环境：**SQL / Python / Markdown** cells | 交互式写 SQL + Python |
| **Streamlit in Snowflake** | "securely **build, deploy, and share** Streamlit apps" | 做 web app / 界面 |
| **Snowpark** | DataFrame API；**Java, Python, Scala**；**lazy evaluation**，计算 pushdown 到 Snowflake，不用另建 cluster | 写代码处理数据（不是 SQL Scripting） 〔❌小测试 24〕 |
| **Snowflake Cortex – AI SQL functions** | 在 SQL 里调 LLM：**AI_COMPLETE、AI_SENTIMENT、AI_TRANSLATE、AI_EXTRACT、AI_CLASSIFY**、**AI_PARSE_DOCUMENT**（旧名 `SNOWFLAKE.CORTEX.*`）；要 **SNOWFLAKE.CORTEX_USER** database role | 调大模型处理文本 / 图片 / 文档 |
| **Cortex Search** | "low-latency, high-quality **fuzzy search**"；**hybrid**（vector + keyword + semantic reranking）；`CREATE CORTEX SEARCH SERVICE`；常用于 **RAG** | 搜非结构化文本 |
| **Cortex Analyst** | fully managed，业务用户用 **natural language** 问 **structured data**；生成 SQL；**REST API**；依赖 **semantic view** | 自然语言查表 |
| **Snowflake ML**（ML Functions） | **Forecasting**、**Anomaly Detection**、**Classification**、**Top Insights** | 不写代码做预测 / 找异常原因 |

---

## Domain 2.0: Account Management and Data Governance（20%）

一个请求从外往里过关（S4 主线）：

```
① Network policy      从哪来？                ← 2.1
② Authentication      你是谁？                ← 2.1
③ RBAC + DAC          能碰哪些对象？          ← 2.1
④ Governance policies 对象里能看到哪些数据？  ← 2.2
⑤ Encryption          存放时一直加密          ← 2.2
⑥ Monitoring          事后谁做了什么、花了多少 ← 2.2 / 2.3
```
检查顺序：**network policy → authentication policy → password policy → session policy**。

### 2.1 Explain Snowflake security model and principles

> 🧠 Role：**SYS 管东西，USER 管人，SECURITY 管授权，ACCOUNT 全管，ORG 管多个账号，PUBLIC 人人有**。
> 登录：**真人 MFA，公司 SSO，应用 OAuth，脚本 key-pair**。

**Role-Based Access Control (RBAC) + Discretionary access control (DAC)**
- RBAC：privileges 授给 **roles**，roles 授给 users。DAC：每个对象有 **owner**，owner 可以 grant access。
- `GRANT ROLE X TO ROLE Y` → Y 是上层，**继承** X 的权限。
- **Securable object hierarchy**：Organization → Account → Database → Schema → schema objects。
- **Managed access schema**：对象 owner 失去 grant 能力，只有 **schema owner** 或有 **MANAGE GRANTS** 的角色能授权。
- **Future grants**：授给需要访问的角色；schema 级和 database 级都有时 **schema-level 优先**；`ON ALL TABLES` 只管已有的。

**System-defined roles**

| Role | 原文要点 |
|---|---|
| **ORGADMIN** | organization-level operations |
| **ACCOUNTADMIN** | top-level；包含 SYSADMIN + SECURITYADMIN；只给少数人；ACCOUNT_USAGE 默认只有它能查 |
| **SECURITYADMIN** | **MANAGE GRANTS**，全局管授权 |
| **USERADMIN** | **CREATE USER / CREATE ROLE** |
| **SYSADMIN** | 建 warehouses、databases；**custom roles 要授给 SYSADMIN** |
| **PUBLIC** | 自动授给所有 users 和 roles |

**Functional roles**
- **Account roles**：普通角色，可在 session 里激活。
- **Database roles**：作用范围是一个数据库；**不能直接在 session 激活**，要授给 account role；可授给 share。
- **Custom roles**：自己建，挂到 SYSADMIN 下。
- **Secondary roles**：**1 primary role + 多个 secondary roles**，不用切换就能同时用多个角色的权限 〔❌小测试 31〕；**CREATE 只看 primary role**，新对象 owner = primary role。

**Network Policies**
- 管 **inbound** 访问（Snowflake service 和 internal stage）；激活到 account / user / security integration 才生效。
- **allowed list / blocked list**，冲突时 **blocked 优先**。优先级 **security integration > user > account**（越具体越优先，不合并）。
- **Network rules** 只是把地址分组，放进 policy 才生效。考试答 **IPv4**。

**Authentication**

| 谁 | 用什么 | 原文要点 |
|---|---|---|
| 真人 | password + **Multi-Factor Authentication (MFA)** | 第二因子：**passkey**、**authenticator app (TOTP)**、**Duo**；没有 email code |
| 公司统一登录 | **Federated Authentication / Single Sign-on (SSO)** | **SAML 2.0**；external **IdP** 认证，Snowflake 是 **SP** |
| 应用 | **OAuth** | **Snowflake OAuth** / **External OAuth** |
| service user、脚本 | **Key-pair authentication** | 没有真人，做不了 MFA 〔❌小测试 38〕；RSA 最少 **2048-bit**；private key 建议 encrypted；rotation 用 `RSA_PUBLIC_KEY` / `RSA_PUBLIC_KEY_2` 两个槽 |

- **Authentication policy**：规定允许的 authentication methods、clients、是否强制 MFA；user-level 覆盖 account-level。

**Account identifiers**：`orgname-accountname`（preferred）/ account locator。

**Logging and tracing**
- 收集 UDF、stored procedure 等 handler code 的 **log messages / trace events / metrics**，存进 **event table**（默认 **SNOWFLAKE.TELEMETRY.EVENTS**）。
- **LOG_LEVEL**、**TRACE_LEVEL**、**METRIC_LEVEL**；多处都设了，用 **most verbose** 的那个；serverless 计费。

### 2.2 Define data governance features and how they are used

> 🧠 藏**行** = row access；藏**值** = masking；藏**定义** = secure view；**tag** 只贴标签。
> privacy = 加噪声；aggregation = 必须汇总；projection = 不能输出这列。
> 钥匙：**30 天换新钥匙，满 1 年旧数据重加密，Tri-Secret 客户自己也拿一把**。
> Alert = 判断 + 动作；Notification = 只送信；Trust Center = 体检。

**Data masking**

| 要藏什么 | 用什么 | 要点 |
|---|---|---|
| 某些 rows | **Row access policy**（**Row-level security**） | Enterprise；限制 SELECT / UPDATE / DELETE / MERGE 选中的行，**不挡 INSERT**；以 **policy owner** 的角色执行 |
| 列的 values | **Masking policy**（**Column-level security**） | Enterprise；query time 按条件遮，存的数据不变 |
| 列的 values（加载前换掉） | **External Tokenization**（column-level security 的一种） | 第三方 tokenization；不支持 Secure Data Sharing |
| view definition | **Secure view** | 可能更慢 |

- 同一张表两种 policy 并存：**row access policy 先执行**。
- ⚠️ masking policy 里 `CURRENT_ROLE()` 只看 primary role：ACCOUNTADMIN **不会自动看到明文**，CASE 不命中就走 ELSE。
- "A masking policy consists of a **single data type**, one or more conditions, and one or more masking functions." 〔❌模1 Q22〕

**Object tagging**：给对象 / 列打 tag 来**跟踪敏感数据**，本身不遮；一个对象最多 **50** 个 tag；**tag-based masking**（Enterprise）= 带这个 tag 的列自动套 masking policy，直接绑在列上的 policy 优先。

**Privacy policies**：schema-level 对象，把 **privacy budget** 关联到用户；**differential privacy** = 在结果里加 **noise**，没法反推某一个人；Enterprise。相关的 **aggregation policy**（每组至少 MIN_GROUP_SIZE）、**projection policy**（列不能出现在 SELECT 结果里）。

**Trust Center**："**evaluate, monitor, and reduce potential security risks**"；**scanners** 打包成 **scanner packages**：**Security Essentials**（默认开、关不掉、免费）、**CIS Benchmarks**、**Threat Intelligence**（默认关、serverless 收费）；结果分 **violations**（配置改好前一直在）和 **detections**（一次性事件）。

**Encryption key management**
- **end-to-end encryption**：传输 TLS，存储也加密。**hierarchical key model** 4 层：root key → account master key → table master key → file key。
- **Key rotation：every 30 days**：新数据用新 key 加密，**retired key 只用来 decrypt**。
- **Periodic rekeying：retired 超过 1 年**的 key，数据用新 key **re-encrypt**，旧 key **destroyed**；Enterprise，`PERIODIC_DATA_REKEYING`。
- **Tri-Secret Secure**：Snowflake-maintained key + **customer-managed key** → composite master key；**Business Critical**；客户撤销 key 即切断访问。

**Alerts**：schema-level 对象 = **condition + action + schedule**；创建后**默认 suspended**，要 `RESUME`；省略 WAREHOUSE = serverless。
**Notifications**：只负责发消息（email、cloud queue、webhook），用 **notification integration**。

**Data replication and failover**：见 5.1（failover groups 要 **Business Critical**）。

**Data lineage**
- **ACCESS_HISTORY**（ACCOUNT_USAGE，Enterprise）：每条语句读了哪些对象 / 列、写了哪些对象；`direct_objects_accessed`（SQL 里直接写的）vs `base_objects_accessed`（底层真实来源）；改表结构前的 **impact analysis**、column lineage。能查**某个用户跑了哪些查询**、**查询改了哪些对象**（`OBJECTS_MODIFIED`）；对象依赖 → **OBJECT_DEPENDENCIES**，失败的语句 → QUERY_HISTORY 〔❌模1 Q36〕
- **Snowsight data lineage**：图形化看 upstream / downstream 和 column-level lineage；Enterprise。
- `SHOW GRANTS` = 授权关系；谁真的读过 → ACCESS_HISTORY。

### 2.3 Explain monitoring and cost management

> 🧠 **Resource monitor 是刹车**（只管仓库，能停）；**Budget 是预警**（含 serverless，只通知）。
> 三档：只说 → 说完等跑完再停 → 说完马上停。
> ACCOUNT_USAGE = **全、久、慢、含已删**；INFORMATION_SCHEMA 正好相反。

**Resource Monitors**
- 到阈值的 actions：**Notify** / **Notify & Suspend**（等正在跑的查询完成）/ **Notify & Suspend Immediately**（取消正在跑的查询）。
- "**Resource monitors work for warehouses only**"：靠挂起仓库刹车，管不了 Snowpipe、Automatic Clustering、MV maintenance 等 serverless。
- **只有 ACCOUNTADMIN 能建**；account-level 最多一个；一个仓库只能挂一个 monitor。
- 下放给别的角色：看 = **MONITOR**、改 = **MODIFY**（没有 SELECT） 〔❌模1 Q39〕

**Budgets**（对比记）：会 **forecast**、管得到 **serverless**、能按 **tag** 分组，本身只发通知（自动调用 stored procedure 是 2026-02 的新功能，不考）；**account budget**（整个账号）/ **custom budget**（选对象或按 tag）。

**Cost and warehouse monitoring / Calculating virtual warehouse credit usage**
- credits = size 的 credits/hour × 运行时间（per-second、每次 resume 最少 60 秒）× 运行中的 cluster 数。
- Cloud services 只收超过当天 warehouse 用量 **10%** 的部分；serverless（QAS、Snowpipe、clustering、MV）单独计。
- **QUERY_ATTRIBUTION_HISTORY**：每条查询的 compute credits；按部门分摊成本时配合 **object tag / query tag**。

**ACCOUNT_USAGE schema**

| | **ACCOUNT_USAGE**（SNOWFLAKE database） | **INFORMATION_SCHEMA** |
|---|---|---|
| 范围 | 整个账号 | 单个数据库 |
| Latency | 多数约 2 小时（45 分钟～3 小时）；QUERY_HISTORY 最长 **45 分钟** | 无 |
| Retention | **1 年（365 天）** | 7 天～6 个月 |
| Dropped objects | **包含** | 不含 |

- 默认只有 **ACCOUNTADMIN** 能查；下放用 `GRANT IMPORTED PRIVILEGES ON DATABASE SNOWFLAKE` 或 SNOWFLAKE database roles（如 **USAGE_VIEWER**）。

---

## Domain 3.0: Data Loading, Unloading, and Connectivity（18%）

```
Loading:   local file →(PUT)→ stage →(COPY INTO <table>)→ table
Unloading: table →(COPY INTO <location>)→ stage →(GET)→ local file
```

| 方式 | 数据单位 | 算力 | Load metadata | ON_ERROR 默认 |
|---|---|---|---|---|
| **Bulk loading**（COPY INTO） | stage 里的一批 files | 你的 warehouse | 表上 **64 days** | **ABORT_STATEMENT** |
| **Snowpipe** | files，一到就加载（约 1 分钟内） | **serverless** | pipe 上 **14 days** | **SKIP_FILE** |
| **Snowpipe Streaming** | **rows**，不落文件（约 5 秒可查） | serverless | offset token | — |

### 3.1 Perform data loading and unloading

> 🧠 **本地两头是 PUT / GET，表两头是 COPY**，中间永远是 stage。
> Stage：`~` 是用户的，`%` 是表的，有名字的最灵活。
> 查错：加载**前** VALIDATION_MODE，加载**中** ON_ERROR，加载**后** VALIDATE。
> COPY 记得装过哪些文件（64 天）：**TRUNCATE 会忘，DELETE 不会忘，FORCE 不管记不记得**。

**File formats**
- **TYPE**：**CSV**（default）、JSON、AVRO、ORC、PARQUET、XML；加载和卸载都用。经常用同一种格式 → **named file format** 对象。
- 优先级：**COPY statement > stage definition > table definition**；file format options **不叠加**，copy options **叠加**。
- 常考 options：**SKIP_HEADER**、**PARSE_HEADER**、**FIELD_DELIMITER**、**FIELD_OPTIONALLY_ENCLOSED_BY**、**NULL_IF**（字符串 → SQL NULL；卸载时反过来）、**EMPTY_FIELD_AS_NULL**、**ERROR_ON_COLUMN_COUNT_MISMATCH**、**COMPRESSION = AUTO**。
- 半结构化：**STRIP_OUTER_ARRAY**（外层大数组拆成多行 〔❌模1 Q15〕）、**STRIP_NULL_VALUES**、**MATCH_BY_COLUMN_NAME**、**INFER_SCHEMA** + `USING TEMPLATE`（不支持 XML）。

**Create and use stages**

| **Internal stages** | 写法 | 要点 |
|---|---|---|
| **User stage** | `@~` | 每个用户自动有；不能改、删、授权；不能设 file format；子文件夹写 `@~/current_data` 〔❌模1 Q18〕 |
| **Table stage** | `@%table` | 每张表自动有；不是单独对象；不能授权 |
| **Named stage** | `@name` | schema object；能授权、能设 file format；最灵活 |

- **External stages**：指向 S3 / GCS / Azure（哪个云的账号都能用）；认证放进 **storage integration**，stage 上不写 credentials；archival storage（如 Glacier）读不了。
- **PUT**（local → internal stage，自动 gzip + 加密）/ **GET**（internal stage → local）都**不能对 external stage**，也**不能在 Snowsight worksheets 里跑**；**LIST** / **REMOVE** 内外都行。
- **Server-side encryption**：internal stage = **SNOWFLAKE_FULL**（default，client-side + server-side）/ **SNOWFLAKE_SSE**（只有 server-side；要用 URL 访问文件时选它）；建好不能改。external = AWS_SSE_S3 / AWS_SSE_KMS / GCS_SSE_KMS / AZURE_CSE 等。
- **Directory tables**：叠在 stage 上的 implicit object，记录 stage 的 **file catalog**（path、size、last modified、FILE_URL）；`DIRECTORY = (ENABLE = TRUE)`；手动 `ALTER STAGE … REFRESH`，external stage 能 **AUTO_REFRESH**；可在 stage 上建 **stream** 做文件处理 pipeline。

**COPY INTO command**
- 挑文件：**FILES**（最多 1,000 个，**fastest**）/ path prefix / **PATTERN**（regex，**slowest**）。
- **Load metadata**（64 days）：同一文件再 COPY 会**跳过** → 每天跑同一条 COPY 只加载新文件。再加载：**FORCE = TRUE**、**TRUNCATE**（清掉 load metadata；**DELETE 不清**）、或改文件。**LOAD_UNCERTAIN_FILES** = 状态不明的也加载。
- **INSERT OVERWRITE**：作用在**表**上，先 **truncate 整张表**再插入 〔❌Udemy S7 Q5〕
- 其他：**PURGE**（成功后删 stage 文件）、**SIZE_LIMIT**、**TRUNCATECOLUMNS / ENFORCE_LENGTH**。
- **Transforming data during a load**：列重排、省略列、cast、标量函数 ✔；**WHERE、FLATTEN、JOIN、GROUP BY ✘**。
- 文件大小：**100–250 MB compressed**；大文件拆小（一个文件没法并行）。

**Error handling options**
- **ON_ERROR**：**ABORT_STATEMENT** / **CONTINUE** / **SKIP_FILE** / `SKIP_FILE_n` / `'SKIP_FILE_n%'`。
- **VALIDATION_MODE**：只检查、**不加载**（RETURN_n_ROWS / RETURN_ERRORS / RETURN_ALL_ERRORS）；有 transformation 时不能用。
- **VALIDATE** function：加载**之后**返回某次 COPY（query ID 或 `_last`）的**所有错误**。

**Unloading**（COPY INTO \<location\>，要运行中的仓库）
- 格式只有 **CSV / JSON / Parquet**；JSON 只能从 VARIANT 卸载；来源可以是任意 SELECT（含 JOIN）。
- **SINGLE**（default FALSE = 并行写多个文件）、**MAX_FILE_SIZE**（default **16 MB**，最大 **5 GB**）、**OVERWRITE**、**INCLUDE_QUERY_ID**（不能和 OVERWRITE / SINGLE = TRUE 一起）、**HEADER = TRUE**（带列名）、Parquet 列类型用 **CAST / `::`**。

### 3.2 Perform automated data ingestion

> 🧠 **Snowpipe 装文件，Snowpipe Streaming 装行，Stream 记变化，Task 按时跑，Dynamic table 只写结果**。
> Stream 不负责加载，名字像 Streaming 但不是一回事。

**Snowpipe**
- **Pipe** = 装一条 COPY 的对象；触发：**auto-ingest**（cloud event notification，external stage）或 **REST API**（internal stage 也行）。
- 14 天内同路径同名文件不再加载；不保证顺序；暂停 `PIPE_EXECUTION_PAUSED`，超过 14 天变 **stale**；`ALTER PIPE … REFRESH` 只补 7 天内的文件。
- 费用 serverless → Resource monitor 管不了，用 **Budget**。

**Snowpipe streaming**
- **client application → channel → pipe → table**；不经过 stage 文件。Client：**Java SDK、Python SDK、Kafka connector、REST API**。
- **offset token** → **exactly-once delivery**；同一 channel 内按 **submission order**；**schema evolution** 支持标准表（文档现在也写了 Snowflake-managed Iceberg，只能加顶层新列）。
- 文件 + 分钟级 → Snowpipe；rows + 低延迟 → Snowpipe Streaming。

**Streams**（CDC：表的变化）
- stream = 表版本之间的书签（offset）。**standard**（insert / update / delete）、**append-only**（只记 insert，Snowflake 自己的表）、**insert-only**（external table、外部 catalog 的 Iceberg） 〔❌小测试 12〕。
- 书签所在版本超出 retention → **stale**（retention 不足 14 天时自动延长到最多 **14 days**，`MAX_DATA_EXTENSION_TIME_IN_DAYS`）；**删表**、`CREATE OR REPLACE` 源表 → stale；rename → 不 stale 〔❌❌小测试 11〕；一张表可建多个 stream；stage 上只能建在 directory table 上。

**Tasks**
- 新建是 **suspended**，要 `ALTER TASK … RESUME`；**serverless** 或 **user-managed** warehouse；`WHEN SYSTEM$STREAM_HAS_DATA` 没数据就不跑；**task graph (DAG)** 的依赖要你自己串。

**Dynamic tables**
- 写一条查询，Snowflake 自动刷新、**自己理清依赖**；刷新用**你指定的 warehouse**。
- **TARGET_LAG**（最小 **60 seconds**；**DOWNSTREAM** = 跟着下游刷新）；**REFRESH_MODE**：**AUTO**（default，建表时定）/ **INCREMENTAL**（算不出增量就报错，如普通 LATERAL JOIN、EXCEPT / INTERSECT / MINUS、UDTF）/ **FULL**；**INITIALIZE**：**ON_CREATE**（default）/ **ON_SCHEDULE**。
- **LATERAL JOIN** 会变成 full refresh；**DISTINCT、GROUP BY、UNION ALL** 都能增量 〔❌❌小测试 14〕

| 题眼 | 选 |
|---|---|
| 多表 join 结果要自动保持新鲜、不想自己写调度 | **Dynamic table** |
| 只处理变化的行、自定义 MERGE、SCD Type 2 | **Stream + Task** |
| 一张表上的重聚合、永远最新 | **Materialized view** |

**Openflow**：全面 GA 前不考。

### 3.3 Identify the different Snowflake connectors and integrations

> 🧠 Integration 看对面是谁：**存储 → storage；Git / 外部 API → API；登录 → security；发消息 → notification**。
> 写程序连 → driver；Kafka → connector；只想发 HTTP → SQL API。

- **Snowflake drivers**：**JDBC、ODBC、Python、Node.js、Go、.NET、PHP**。
- **Snowflake connectors**：如 **Kafka connector**（读 Kafka topic 写进表，用 Snowpipe Streaming）。
- **Snowflake SQL API**：用 HTTP 发 SQL 的 **REST API**；不用装驱动；响应是 **JSON**；认证 **OAuth** 或 key-pair（JWT）；**不支持 PUT / GET** 〔❌模1 Q25〕
- **Integrations**（规定能连谁、怎么连；密码 / token 放进 **secret**）：

| 要连 | Integration |
|---|---|
| 云存储（external stage） | **Storage integration** |
| **Git** 仓库、外部 API | **API integration**（+ secret） |
| OAuth、SAML2、SCIM | **Security integration** |
| email、queue、webhook | **Notification integration** |

- ⚠️ 用 personal access token 连 Git：文档 = **API integration + secret**（题库给 security integration，记文档）。

---

## Domain 4.0: Performance Optimization, Querying, and Transformation（21%）

一条查询经过的地方（S6 主线：能不用仓库就不用；必须用就少排队、少读、少算）：

```
① Cloud services：result cache / metadata 能直接回答吗？  ← 4.3
② Warehouse：要不要 queuing？                           ← 4.1
③ Read：pruning 跳过 micro-partitions；warehouse cache   ← 4.1 / 4.2 / 4.3
④ Compute：exploding joins、spilling、QAS、MV            ← 4.1 / 4.2
⑤ 返回结果，存进 result cache
⑥ Diagnose：Query Profile / Query insights / ACCOUNT_USAGE ← 4.1
```

### 4.1 Evaluate query performance

> 🧠 **溢出 → 加大；读太多 → 聚类；行数爆炸 → 改 join 条件；排队 → 加集群**。
> 看一条的内部 → Query Profile；看所有查询的历史 → QUERY_HISTORY；看每条花多少 → QUERY_ATTRIBUTION。

**Query Profile / Query insights**

| Problem | 在哪看出来 | 对策 |
|---|---|---|
| **Bytes spilled to storage** | Statistics 里 spilling：先 **local storage** 再 **remote storage**（更慢） | **scale up**、分小批；加 cluster 没用 |
| **Inefficient pruning** | TableScan 的 **Partitions scanned ≈ Partitions total** 〔❌模1 Q10〕 | **clustering key** |
| **Exploding joins** | **Join operator** 输出行数远多于输入（如 10,000 × 5,000 = 50,000,000） | 补上 / 改正 join condition |
| **Queuing** | **QUEUED_OVERLOAD_TIME** | **multi-cluster**（scale out）或另开仓库 |

- **Query Profile**：一条查询，细到 **operator**；最耗时的看 **Most Expensive Nodes**。
- **Query insights**（QUERY_INSIGHTS）：Snowflake 直接指出问题和改法。

**SNOWFLAKE.ACCOUNT_USAGE views**
- **Query history**（QUERY_HISTORY）：每条查询一行，保留 365 天，latency 最长 **45 minutes**；看不到 operator。
- **Query attribution**（QUERY_ATTRIBUTION_HISTORY）：每条查询的 compute credits。

**Workload management best practices**：**Grouping similar workloads**：homogeneous 查询放同一个仓库，loading / BI / ad-hoc 分开（见 1.4）。

### 4.2 Optimize query performance

> 🧠 **范围过滤 → clustering；找几行 → SOS；反复算 → MV；偶尔大扫描 → QAS**。
> 四个里只有 clustering 是 Standard，其余都要 **Enterprise**。

| 慢在哪 | 选 | Edition |
|---|---|---|
| 大表按范围 / 不等式过滤，读太多 | **Clustering keys** / Automatic Clustering（重排表本身，不另占存储） | Standard |
| 大表、**high cardinality** 列上的 **point lookup**（只返回几行）；substring / semi-structured / geospatial | **Search optimization service**（另建 **search access path**） | Enterprise |
| 同一个重聚合反复算；结果小、基表少变、单表 | **Materialized views** | Enterprise |
| 个别大查询扫描量大（**large scans + selective filters / aggregation**） | **Query acceleration service** | Enterprise |

- 一句话：clustering 和 SOS 让查询**少读**，MV 让查询**少算**，QAS 是**临时借人手**。
- **QAS**：把 scan + filter / aggregation 交给 serverless 资源；适合 **large scans + aggregation / selective filter**、**large scans + insert / copy 很多新行**（⚠️ 题库 Q63：delete 很多行 = 错；文档现在的概述也列了 update / delete，考试先按题库记）；**QUERY_ACCELERATION_MAX_SCALE_FACTOR** default **8**；**临时**借，跑完就还。小表上的复杂 join ✘ 〔❌小测试 55〕

### 4.3 Use Snowflake caching

> 🧠 **Result 存答案，Metadata 存统计，Warehouse 存原料**。
> 答案怕**数据变**，原料怕**仓库停**；前两个在 Cloud Services，不用仓库。

| | **Query result cache** | **Metadata cache** | **Warehouse cache** |
|---|---|---|---|
| 存什么 | query results | micro-partition statistics（`COUNT(*)` 从这里来 〔❌小测试 65〕） | 读过的 table data（local SSD） |
| 在哪 | Cloud services | Cloud services | warehouse |
| 要仓库吗 | 不要 | 不要 | 要 |
| 失效 | **24 hours** 没人用就过期；每复用一次重新计时，最长 **31 days**；**underlying data 一变就失效** | 一直可用 | **warehouse suspended 就清空** |
| 换用户 / 换仓库 | 能用（角色有权限） | 能用 | 换仓库就用不上 |

- 都是自动的；result cache 可用 `USE_CACHED_RESULT` 关。
- ⚠️ 「最少保留多久」= 24 hours；「一直复用、什么时候失效」= 数据变了（或满 31 天）。

### 4.4 Perform data transformation techniques

> 🧠 URL：**Scoped 只给自己（24 h），File 看权限（永久），Pre-signed 谁拿到都行**。
> Aggregate 合并行，Window 不合并行。**RANK 跳号，DENSE_RANK 不跳号，ROW_NUMBER 不重号**。
> `APPROX_` = 估算，快；`TRY_` = 转不了给 NULL，不报错。

**Using data**

| | 怎么存、怎么用 |
|---|---|
| **Structured** | 普通表 + 标准 SQL；structured ARRAY / OBJECT / MAP 声明元素类型 |
| **Semi-structured** | **VARIANT**（单值最大 **128 MB**）/ **OBJECT** / **ARRAY**；`col:key.subkey`、`[index]`（从 0 开始）；`::type` cast；**column names are case-insensitive, key names are case-sensitive** |
| **Unstructured** | 文件放 stage；**directory table**；URL；UDF / AI functions 处理 |

- Semi-structured functions：**PARSE_JSON**、**OBJECT_CONSTRUCT**、**ARRAY_CONSTRUCT**、**ARRAY_AGG**、**GET**、**GET_PATH**（`:` 是它的简写）、**FLATTEN**（+ **LATERAL**；半结构化 → 多行的关系型 〔❌模1 Q1〕；输出 SEQ / KEY / PATH / INDEX / VALUE / THIS）、**TYPEOF**。
- VARIANT 里最好拆成单独列的：**dates and timestamps as strings**、**numbers within strings**、**arrays**。SQL NULL ≠ JSON null。
- Unstructured URLs：

| | **Scoped URL** | **File URL** | **Pre-signed URL** |
|---|---|---|---|
| 函数 | BUILD_SCOPED_FILE_URL | BUILD_STAGE_FILE_URL | GET_PRESIGNED_URL |
| 有效期 | **24 hours** | **permanent** | 自己设 |
| 谁能用 | **只有生成它的用户** | 有 stage 权限的角色 | **拿到链接的任何人，不用登录** |

**Aggregate functions**：多行 → 一行；忽略 NULL。Estimation：**APPROX_COUNT_DISTINCT**（**HyperLogLog**）、**MINHASH + APPROXIMATE_SIMILARITY**、**APPROX_TOP_K**、**APPROX_PERCENTILE**（t-Digest）；**_ACCUMULATE → _COMBINE → _ESTIMATE** 做增量。

**Window functions**：**不合并行**，每行一个结果；`OVER (PARTITION BY … ORDER BY … frame)`；**RANK**（1,2,3,3,**5**）/ **DENSE_RANK**（1,2,3,3,**4**）/ **ROW_NUMBER**（1–5）；按窗口函数结果过滤用 **QUALIFY**。

**Applying SQL for query optimization**
- **TRY_** functions（TRY_CAST、TRY_TO_DATE）：转不了返回 **NULL**，不报错。
- **SAMPLE / TABLESAMPLE**：**BERNOULLI / ROW**（default，按行；能 `N ROWS`）vs **SYSTEM / BLOCK**（按块，更快；能 **SEED / REPEATABLE**）。
- 剪枝友好的过滤、用 cache、避免 exploding joins：见 4.1–4.3。

---

## Domain 5.0: Data Collaboration（10%）

### 5.1 Explain data collaboration and protection

> 🧠 **Time Travel 自己救，Fail-safe 找 Snowflake 救**。
> **Clone 同账号、能改；Replication 跨区域、只读、能切换；Share 不复制、只读**。

**Time Travel**
- **DATA_RETENTION_TIME_IN_DAYS**：default **1**；0 = 关掉；Permanent 在 Enterprise 起 **0–90**；transient / temporary 0–1。
- **AT / BEFORE**：**TIMESTAMP**、**OFFSET**（秒，负数）、**STATEMENT**（query ID）；**UNDROP** TABLE / SCHEMA / DATABASE（view、MV 不行；同名对象存在会失败）。
- **MIN_DATA_RETENTION_TIME_IN_DAYS**（account）设下限，实际 = 两者取大。

**Fail-safe**：Time Travel 结束后 **7 days**，**not configurable**；只有 **permanent** 表有；"**for use only by Snowflake**"，只能找 **Snowflake Support**，best effort。Time Travel + Fail-safe = **Continuous Data Protection (CDP)**，都占存储费 → 短命表用 **transient**。

**Cloning**（**zero-copy**）
- 只复制 metadata，指向同一批 micro-partitions → 刚克隆完不占额外存储，**只有改过的部分另算存储**；可读写、和源对象互相独立；能 `CLONE … AT / BEFORE`。
- 克隆后：**tasks suspended**、Automatic Clustering 暂停；**load metadata 不跟着克隆**；database / schema 克隆里的 stream：**unconsumed records are inaccessible**。
- 不克隆：**external tables**；**internal named stages** 默认不克隆（克隆 db / schema 时加 **INCLUDE INTERNAL STAGES** 才带上）；克隆 db / schema 带上子对象的 grants，单独克隆表要 **COPY GRANTS**。
- 只在同一个账号 → 不是异地备份。

**Data replication and failover**
- 复制到**同一个 organization** 的其他账号，**能跨 region、跨 cloud**；secondary **read-only**，按 **REPLICATION_SCHEDULE** refresh。
- **Replication group**（所有版本可复制 database / share）vs **failover group**（能 **promote** 成 primary，**Business Critical**）；账号级对象复制也要 Business Critical。
- **Client Redirect**：**connection** object，failover 后客户端用同一个 URL。
- 费用（data transfer + refresh compute）算在 **target account**；primary 误删会 refresh 过去 → 不是备份。

| | 在什么之间 | 跨 region / cloud | 结果 |
|---|---|---|---|
| **COPY INTO** | stage 文件 ↔ table | 不涉及 | 可读写的普通数据 |
| **Replication** | account ↔ account（同 org） | ✅ | secondary read-only；DR、迁移 |
| **Clone** | 同一 account 内 | ❌ | 可读写；dev / test、快照 |
| **Data Sharing** | provider → consumer | ❌ 同 region（否则先 replication 或用 listing） | 不复制，consumer read-only |

**Secure data sharing features**：见 5.2。

### 5.2 Explain Snowflake's data sharing capabilities

> 🧠 **Provider 付存储，Consumer 付计算；Reader account 全由 provider 付**。
> 能放进 share 的 view / UDF 默认都要 **secure**。

**Secure Data Sharing**："**No actual data is copied or transferred**"；provider 改了 consumer 马上看到；共享对象全部 **read-only**。

**Accounts**

| | 付什么 | 要点 |
|---|---|---|
| **Provider** | **storage** | 建 **share**（ACCOUNTADMIN 或有 **CREATE SHARE**） |
| **Consumer** | 只付**自己 warehouse 的 compute** | `CREATE DATABASE … FROM SHARE`（一个 share 在一个账号里只能建一个 db）；给本账号其他角色用 → **IMPORTED PRIVILEGES**；不能改数据、不能 clone / Time Travel / replicate |
| **Reader accounts** | **provider 付全部 compute** | 给**没有 Snowflake 账号**的 consumer；`CREATE MANAGED ACCOUNT … TYPE = READER`；只能读这个 provider 的数据，不能加载 / 修改 |

- **Share** = 数据库 / schema / 对象上的权限 + consumer accounts；可通过 **database role** 授权。
- 能共享：database、table、**dynamic table**、**external table**、Iceberg table、**secure** view、**secure** MV、**secure** UDF；stage 不行 〔❌模1 Q27〕
- 官方推荐共享 **secure views / secure UDFs**；**SECURE_OBJECTS_ONLY**（default TRUE；FALSE 才能放 non-secure view，设了改不回来）。
- Secure view 引用别的数据库 → 给 share 授那个数据库的 **REFERENCE_USAGE**（一个 share 只对一个数据库授 USAGE）。

**Sharing and resharing**：provider 允许时，consumer 可建 secure view 再共享给**同一 organization** 的账号。
**Direct shares**：直接给**同 region** 的指定账号；不收费、没有元数据、搜不到。
**Data clean rooms**：多方合起来分析，**谁都看不到对方的原始数据**，只拿聚合结果；能跑的分析由 **templates** 定；提供数据的一方要 **Enterprise**；角色 owner / data provider / analysis runner。

### 5.3 Share data using the Snowflake Marketplace and listings

> 🧠 **Direct share = 近、免费、指定人；Listing = 远、能收费、能被搜到**。
> Private / Public 只差**谁能看到**；Native App = 数据 + 代码。

- **Listing** = share（或 Native App）+ metadata（title、description、sample SQL）；比 direct share 多：**跨 region / cloud**（**Cross-Cloud Auto-Fulfillment**，要 **ORGADMIN** 先开启；设不了 replication schedule 就是没开它 〔❌新题库 50〕，provider 付复制费）、能**收费**、能被搜到。

| | 谁能看到 | 要点 |
|---|---|---|
| **Private** | 只有指定账号；**不出现在 Marketplace 搜索** | **Who can access** 里填 consumer 的 **organization name + account name**；也能收费 |
| **Public** | **Snowflake Marketplace** 上所有账号 | 先建 **provider profile**；Snowflake 审核 |

- 访问方式：**Free** / **Limited trial**（只在 Marketplace，1–90 天或部分数据，完整的要 **Request**）/ **Paid**。
- 只让付费客户看到部分数据：provider 在 secure view 里用 **SYSTEM$IS_LISTING_PURCHASED()**（`SYSTEM$ALLOWLIST` 和 PrivateLink 函数是网络用的） 〔❌模1 Q37〕
- **Snowflake Marketplace**（consumer 这边）：ACCOUNTADMIN 或有 **CREATE DATABASE + IMPORT SHARE**；**Get**（已在本 region）/ **Request**；拿到的是只读数据库，用自己的仓库查，能和自己的数据 join；consumer 默认**不能**再发布成 listing（provider 打开 **resharing** 才行）。
- **Native Apps**（**Native App Framework**）：把**数据 + 业务逻辑**（Streamlit、stored procedures、functions）打包；provider 侧 **application package**（**manifest file**、**setup script**、versions / patches）；consumer 侧装成 **application** 对象；通过 Marketplace 或 private listing 发布。

| 题眼 | 选 |
|---|---|
| 同 region、给某个账号、不收费 | **Direct share** |
| 对方没有 Snowflake 账号 | **Reader account** |
| 收费 / 别的 region / 很多客户 | **Listing** |
| 任何账号都能拿 | **Public listing** |
| 只给几个、搜不到 | **Private listing** |
| 数据 + 代码一起装进别人账号 | **Native App** |
| 双方合起来分析但互不看原始数据 | **Data clean room** |

---

## 附 1：官方样题 → 记住的答案

| # | 考点 | 答案（内容） |
|---|---|---|
| 1 | 1.3 Stored procedures | 默认 owner's rights → 要让没有 SELECT 的调用者失败，用 **`EXECUTE AS CALLER`** 重建 |
| 2 | 5.1 Cloning + 3.2 Streams | 克隆 schema 后 stream 读不到记录：**cloned stream 的 unconsumed records are inaccessible** |
| 3 | 1.4 Scaling policies | 可以等几秒、希望 cluster 越少越好 → **Economy** |
| 4 | 3.1 COPY / load metadata | 每晚清空 staging 表、DELETE 越来越慢、不要 Time Travel → **TRUNCATE TABLE** |
| 5 | 3.1 COPY options | 加一个选项让已加载的文件不留在 stage、不改错误处理、不重复加载 → **PURGE = TRUE** |

## 附 2：跨 Domain 的数字

> 🧠 **7 → 14 → 64**：Fail-safe 7 天，Snowpipe 记 14 天，COPY 记 64 天。
> **30 天 / 1 年**：换 key / 重加密。**24 小时**：result cache 和 scoped URL 都是。
> **60 秒**：仓库最少计费和 TARGET_LAG 最小值都是。**8**：MAX_CONCURRENCY_LEVEL 和 QAS scale factor 的默认值都是。

| 数字 | 是什么 | Domain |
|---|---|---|
| 50–500 MB | micro-partition（uncompressed） | 1.5 |
| 60 秒 / per-second | warehouse 每次 resume 最少计费 | 1.1 / 2.3 |
| 10% | cloud services 免费额度（daily warehouse usage） | 1.1 / 2.3 |
| 1 / 2 / 4 / 8 / 16 | XS–XL credits per hour | 1.4 |
| 600 秒 | AUTO_SUSPEND default | 1.4 |
| 8 | MAX_CONCURRENCY_LEVEL；QAS scale factor default | 1.4 / 4.2 |
| 6 minutes | Economy policy | 1.4 |
| 16x | Snowpark-optimized memory | 1.4 |
| 1 / 90 天 | Time Travel：Standard / Enterprise | 1.5 / 5.1 |
| 7 天 | Fail-safe | 5.1 |
| 14 天 | stream 自动延长上限；Snowpipe load metadata | 3.2 |
| 64 天 | COPY load metadata | 3.1 |
| 60 秒 | Dynamic table TARGET_LAG 最小值 | 3.2 |
| 100–250 MB | 推荐文件大小（compressed） | 3.1 |
| 16 MB / 5 GB | MAX_FILE_SIZE default / max | 3.1 |
| 128 MB | VARIANT 单值上限 | 4.4 |
| 24 h / 31 天 | result cache 过期 / 上限；scoped URL 24 h | 4.3 / 4.4 |
| 45 分钟 / 365 天 | QUERY_HISTORY latency / retention | 2.3 / 4.1 |
| 30 天 / 1 年 | key rotation / rekeying | 2.2 |
| 2048-bit | key-pair RSA 最小 | 2.1 |
| 50 | 一个对象最多 tag 数 | 2.2 |
| 1 张 | MV 能查的表 | 1.5 / 4.2 |

## 附 3：模拟第 1 套错得最多的两类

**clustering / pruning**（错 4 题）

| 问的是 | 答 |
|---|---|
| Query Profile 里看 pruning 好不好 | **Partitions scanned** 对比 **Partitions total**，两者接近 = pruning 差 〔❌模1 Q10〕 |
| clustering key 选哪种列 | **selective filters**（WHERE）里最常用的列 > **join predicates** 里最常用的列 〔❌模1 Q16 / Q19〕 |
| 什么会触发重新聚类 | 改了数据的 DML：INSERT / UPDATE / DELETE / **MERGE** / **COPY**；SELECT 不会 〔❌模1 Q7〕 |
| 表适不适合 clustering | 表很大（**multi-TB**）+ 扫很多 micro-partition 却只取一小部分（Q33 ✅） |

**权限 / 治理**（错 4 题）

| 问的是 | 答 |
|---|---|
| resource monitor 看 / 改 | **MONITOR** / **MODIFY**（没有 SELECT） 〔❌模1 Q39〕 |
| ACCESS_HISTORY 查什么 | 谁跑了哪些查询、读了什么、**改了哪些对象**；对象依赖 → **OBJECT_DEPENDENCIES** 〔❌模1 Q36〕 |
| masking policy 由什么组成 | **single data type** + 一个或多个条件 + 一个或多个 masking 函数 〔❌模1 Q22〕 |
| 共享 worksheet 的权限 | **Link with View + Run** 只能看内容；View + Run 要运行或看结果得有 **worksheet role** 〔❌模1 Q29〕 |

## 附 4：易混对比 + 全部错题（82 题）

右栏 = 你错过的题（括号里是当时错选的）；空着 = 没错过但容易混。**❌❌ = 至少错过两次（25 题），先看这些。**

**D1 仓库**

| 易混 / 考点 | 区别 / 记住 | 错过（错选） |
|---|---|---|
| **size up** vs **more clusters** | size 管**一条**查询多快（复杂查询；spilling → 加大仓库或**分小批**）；cluster 数管**同时**跑多少条（queuing） | ❌❌ 小测试 60（加 cluster）；模1 Q28（加 cluster） |
| **multi-cluster** vs **separate warehouses** | 排队 → 多集群；加载 + 报表抢一个仓库、要省钱 → 按负载拆仓库，各自定大小 | 小测试 48（multi-cluster） |
| **Snowpark-optimized** vs 加大 / 多集群 | 内存密集（ML training）→ Snowpark-optimized，每节点内存 16x | ❌❌ Udemy S5 Q5；模1 Q9（加 cluster） |
| **QAS** vs multi-cluster vs size up | QAS **临时**帮**一条**大扫描；多集群帮**很多条**并发；加大帮整条（含 join、spilling） | 小测试 56（multi-cluster） |
| **mode**（Auto-scale / Maximized）vs **policy**（Standard / Economy） | mode = 集群数会不会变；policy = 什么时候加；「忙满 **6 minutes** 才加」= **Economy** policy | 小测试 52（Auto-scale mode） |
| resize：**existing** vs **queued / new** | 正在跑的不受影响；排队的和之后的用新资源 | ❌❌ Udemy S5 Q7（没看清 existing） |
| AUTO_SUSPEND vs AUTO_RESUME vs INITIALLY_SUSPENDED | 空闲多久停（**数字**，秒）/ 来查询自己启动（**BOOLEAN**，TRUE）/ 刚建好时停着没（FALSE） | ❌❌ Udemy S5 Q4；Udemy S5 Q6 |
| Cloud Services vs Compute | 认证、元数据、优化 → Cloud Services；用 CPU 处理数据（含 DML、加载）→ Compute | 小测试 3（secure socket） |
| Edition 决定什么 | **credit 和 storage 的单价**；不限容量、不限用量 | 模1 Q38（总存储容量） |
| Compute（Query Processing）layer 的特征 | 仓库大小**随时能调** + 启停**能自动**；按**秒**计费，最少 60 秒 | ❌❌ 小测试 2（免费 10%；按小时计费） |
| 虚拟仓库是什么 | **named abstraction for one or more compute nodes**；节点由 Snowflake 管 | Udemy S5 Q1 |
| MIN_CLUSTER_COUNT | **最少几个 cluster**；不是节点数，也不是排队数 | Udemy S5 Q9 |

**D1 存储 / 表**

| 易混 / 考点 | 区别 / 记住 | 错过（错选） |
|---|---|---|
| **clustering** vs **SOS** vs **MV** | clustering = 范围过滤 / 排序，重排本表；SOS = 大表 + high cardinality + **point lookup**，另建 search access path；MV = 单表重聚合、基表少变，少算 | ❌❌ 小测试 74（clustering）；小测试 69（standard view） |
| **MV** vs **Dynamic table** vs **Stream + Task** | MV 单表、永远最新；DT 多表 join、允许 TARGET_LAG、**自己管依赖**；Stream + Task 自己写 MERGE | ❌❌ 小测试 15（transient） |
| natural clustering vs clustering key | **distribution of data among micro-partitions**，由加载顺序决定 vs 你指定、Snowflake 重排 | ❌❌ Udemy S6 Q3 |
| **Transient** vs **Temporary** | transient 跨 session、无 Fail-safe（大而常变的表：transient + 定期复制到 permanent，省 CDP）；temporary 只活在 session | 模1 Q24（普通表 + 默认设置） |
| **Time Travel** vs **Fail-safe** | 自己用 SQL 查 / 恢复、天数可配 vs 只有 Snowflake Support、固定 **7 天**（**non-configurable**） | Udemy S9 Q8 |
| INSERT / COPY vs UPDATE / DELETE / MERGE | 只加新 micro-partition、不锁旧的 vs 重写已有的、加锁 | Udemy S9 Q4 |
| PRIMARY KEY vs NOT NULL | 标准表上 PK / UNIQUE / FK 只是 metadata 标识，不强制；只有 NOT NULL 强制 | 模1 Q4（防止重复值） |
| External table 怎么存 | Snowflake **只存 metadata**，数据一直在 external stage | ❌❌ 小测试 5（内部 transient table） |
| **不**维护哪种 clustering metadata | 看到 **across tables** 就是它；metadata 都按**一张表**记 | ❌❌ Udemy S6 Q4 |
| Clustering key 由什么组成 | **one or more columns / expressions** | ❌❌ Udemy S6 Q7 |
| Clustering key 选哪种列 | ① **selective filters**（WHERE）② **join predicates**；基数太高、太低都不好 | 模1 Q16（ORDER BY、GROUP BY）；模1 Q19（very high cardinality） |
| 什么触发重新聚类 | 改数据的 DML：INSERT / UPDATE / DELETE / **MERGE** / **COPY** | 模1 Q7（SELECT） |
| Automatic Clustering 用于多大的表 | 选项里选 **1 TB**（文档写 multiple terabytes） | Udemy S6 Q6 |
| 切分数据的文件叫什么、多大 | **micro-partitions**，**50–500 MB uncompressed** | Udemy S9 Q1；Udemy S9 Q2 |
| Materialized view 能引用几张表 | **1** 张 | Udemy S6 Q2 |

**D1 工具 / AI**

| 易混 / 考点 | 区别 / 记住 | 错过（错选） |
|---|---|---|
| **Cortex Analyst** vs **Cortex Search** vs AI_PARSE_DOCUMENT | 用自然语言问**表** vs 搜**文本** vs 解析 PDF 等文档 | ❌❌ 小测试 28（AI_PARSE_DOCUMENT；Cortex Search） |
| **ML Functions** vs **Snowpark** | 直接找出原因（**Top Insights**：哪个部门造成收入下滑）vs 分析逻辑要自己写 | ❌❌ 小测试 26（Snowpark） |
| 用 **Python** 连 Snowflake | **Snowpark API + Streamlit in Snowflake**；Snowsight 是网页，Snowflake CLI 是命令行 | ❌❌ 小测试 25（Snowflake CLI；Snowsight） |
| Snowpark 的语言 | **Python、Java、Scala**；没有 SQL Scripting | 小测试 24（SQL Scripting） |
| **Streamlit** vs Cortex AI | 做并分享 web app vs 调大模型 | 小测试 29（Cortex AI） |
| UDF 能引用什么 | **table, view, or other function** → 选 **View** | ❌❌ 小测试 10（external table） |
| Snowflake CLI 的变量写法 | 题库答案 **LEGACY `&var` + JINJA `{{ }}`** ⚠️ 文档：**STANDARD `<% %>`** 和 LEGACY 默认启用，JINJA 要手动开；NONE / ALL 是开关，先排除 | ❌❌ 小测试 17（没答） |
| 环境变量 vs config.toml | **SNOWFLAKE_ROLE** 盖过 config.toml 里的 role | 小测试 19（默认角色不能覆盖） |
| VS Code extension 的配置文件 | **connections.toml** | 小测试 20（connections.config，没有这个文件） |
| Snowsight 里最快取消查询 | 回到**那个 worksheet** 取消 | 模1 Q20（去 query activity 里找） |
| **Link with View + Run**，对方没有 worksheet role | 只能**看内容** | 模1 Q29（能运行） |

**D2 账号 / 治理**

| 易混 / 考点 | 区别 / 记住 | 错过（错选） |
|---|---|---|
| **CURRENT_ROLE()** vs **IS_ROLE_IN_SESSION()** | 只看 primary role 的名字（policy 里没命中 → 走 **ELSE**）vs 包括继承和 secondary roles | 小测试 33（CURRENT_ROLE_TYPE）；小测试 42（部分遮盖） |
| SYSADMIN / SECURITYADMIN / USERADMIN / ACCOUNTADMIN | 管东西（**warehouses**、databases）/ 管授权 / 管人和角色 / 管钱 | ❌❌ 小测试 32（看账单；授权） |
| **network policy** vs **authentication policy** | 从哪来（**inbound access** = **network rules + network policies**）vs 用什么方式登录（密码、key-pair、SSO、MFA） | ❌❌ 小测试 39（选了 authentication policies） |
| **masking policy** vs **row access policy** | 遮**值**、行还在 vs 整**行**看不见；同表并存时 row access 先执行 |  |
| tag vs tag-based masking | 只是标记，用来**找出**敏感数据 vs 真正遮 | 小测试 45（tag-based masking） |
| **key rotation** vs **rekeying** | 每 30 天换钥匙、旧数据不动 vs retired 超过 1 年，旧数据用新钥匙重加密 | |
| rekeying vs **Tri-Secret Secure** | Snowflake 自己的钥匙（Enterprise）vs 加上客户自己管的钥匙、撤销就切断访问（Business Critical） | 小测试 40（key-pair，那是登录用的） |
| privacy vs aggregation vs projection policy | 结果加噪声 vs 必须汇总 vs 某列不能输出 | |
| **Resource monitor** vs **Budget** | 刹车：只管仓库、能挂起 vs 预警：含 serverless、按 tag、能 forecast | 小测试 23（说反了：以为 resource monitor 做预测） |
| resource monitor 上：MONITOR vs MODIFY | 看 vs 改（没有 SELECT） | 模1 Q39（SELECT） |
| **ACCESS_HISTORY** vs **QUERY_HISTORY** vs **OBJECT_DEPENDENCIES** vs **SHOW GRANTS** | 谁读 / 写了哪些对象和列（**impact analysis**、**column lineage**）vs 每条查询的耗时和状态（含失败）vs 对象之间的依赖 vs 授权关系 | ❌❌ 小测试 44（SHOW GRANTS；stream）；小测试 47（ALERT_HISTORY）；模1 Q36（对象依赖） |
| Query Profile vs QUERY_HISTORY vs WAREHOUSE_LOAD_HISTORY | 一条查询内部**哪个 operator 最耗时** vs 每条查询一行 vs 仓库忙不忙 | ❌❌ 小测试 59（QUERY_HISTORY；WAREHOUSE_LOAD_HISTORY） |
| 不切换就能用多个角色 | **primary role + secondary roles** | 小测试 31（建新角色把旧的套进去） |
| **FUTURE TABLES** vs 单张表授权 | 以后新建的也能读，授给**要读的**角色 vs 只管已有的那张 | 小测试 34（只授已有的表） |
| 脚本 / service account 登录 | **key-pair**（没有真人，做不了 MFA） | 小测试 38（没答） |
| Masking policy 的组成 | **single data type** + 一个或多个条件 + 一个或多个 masking 函数 | 模1 Q22（multiple data types） |

**D3 加载**

| 易混 / 考点 | 区别 / 记住 | 错过（错选） |
|---|---|---|
| **VALIDATION_MODE** vs **VALIDATE** | 加载前只检查、不加载 vs 加载后返回某次 COPY 的错误 | |
| **SKIP_HEADER** vs **HEADER** | 加载时跳过表头 vs 卸载时写列名 | |
| **TRUNCATE** vs **DELETE** | 清掉 load metadata（文件能再加载）vs 不清 | 官方样题 4 |
| **Snowpipe** vs **Snowpipe Streaming** vs **Streams** | 文件到了就装、分钟级 vs 行直接写、秒级 vs 记录表的变化（CDC），不负责加载 | |
| `@~` vs `@%t` vs `@name` | user stage vs table stage vs named stage | 模1 Q18（写成 table stage） |
| storage / API / security / notification integration | 云存储 / Git、外部 API / OAuth、SAML2、SCIM / email、queue、webhook。用 token 连 Git = **secret + API integration** ⚠️ 题库给 secret + security integration | ❌❌ 小测试 21（storage integration；漏了 secret） |
| SnowSQL vs Snowflake CLI vs SQL API | 老命令行、**loading / unloading**、PUT / GET vs 新命令行、管 app vs HTTP 发 SQL、返回 **JSON**、支持 **OAuth**、不能 PUT / GET | ❌❌ 小测试 18（监控数据转换）；模1 Q25（PUT / GET、调第三方 API） |
| Stream 的特点 | **删表 → stale**；改名不会；一张表能建**多个**；stage 本身不能建（要 directory table） | ❌❌ 小测试 11（能建在 external stage 上） |
| Dynamic table 为什么变 full refresh | **LATERAL JOIN**；DISTINCT、GROUP BY、UNION ALL 都能增量 | ❌❌ 小测试 14（DISTINCT；UNION ALL） |
| **insert-only** stream 用在哪 | **external table** | 小测试 12（transient） |
| JSON 全挤在一行 | **STRIP_OUTER_ARRAY**；FIELD_OPTIONALLY_ENCLOSED_BY 是 CSV 的 | 模1 Q15（FIELD_OPTIONALLY_ENCLOSED_BY） |
| **INSERT OVERWRITE** | 先 **truncate 整张表**，再插入 | Udemy S7 Q5（只覆盖最新版本） |

**D4 查询**

| 易混 / 考点 | 区别 / 记住 | 错过（错选） |
|---|---|---|
| **result cache** vs **warehouse cache** | 查询**结果**、在 Cloud Services、数据变了失效 vs 读过的**原始数据**、在仓库 SSD、仓库挂起就清空 | 小测试 63（预编译版本，没有这种东西） |
| **FLATTEN** vs **PARSE_JSON** | 半结构化展开成多行（变关系型）vs 字符串 → VARIANT | 模1 Q1（ARRAYS_TO_OBJECT，方向反了） |
| Scoped vs File vs Pre-signed URL | 24 h、只有生成者 vs 永久、要 stage 权限 vs 自己设、拿到链接的人都能用 | |
| SAMPLE BERNOULLI vs SYSTEM | 按行、能 N ROWS vs 按块、更快、能 SEED | |
| Result cache：**最少**多久 vs 什么时候失效 | **24 hours** 没人用就过期 vs 一直复用就一直续（最长 31 天），**数据变了**才失效 | ❌❌ 小测试 66（24 小时，答案是第 30 天数据变了）；Udemy S6 Q9 |
| `COUNT(*)` 从哪来 | **metadata cache**，不扫表 | 小测试 65（全表扫描） |
| QAS 能加速什么 | **大扫描** + 聚合 / 过滤，或 + **insert** 很多新行；小表不行 | 小测试 55（小表上的复杂 join） |
| 看 pruning 好不好 | **Partitions scanned** 对比 **Partitions total** | 模1 Q10（scan progress、从缓存扫描的比例） |

**D5 共享**

| 易混 / 考点 | 区别 / 记住 | 错过（错选） |
|---|---|---|
| **direct share** vs **listing** vs **reader account** | 同 region、指定账号、不收费 vs 能跨 region、能收费、能被搜到 vs 对方没有 Snowflake 账号、provider 付 compute | |
| private vs public listing | 只看**谁能看到**：只给几个人 / 搜不到 → **private**；两种都能收费 | 新题库 65（public）；新题库 113（Personalized Data Exchange，没有这种） |
| **USAGE** vs **REFERENCE_USAGE** | 对象能直接放进 share（一个 share 只给一个库）vs 别的库，只能被 secure view 引用 | |
| provider 放 vs consumer 建 | 放进 share 的是库 / schema / 表 / secure view 的权限；consumer 建出来的永远是一个**数据库** | Udemy S9 Q10 |
| clone vs replication vs sharing | 同账号、可读写 vs 同 org 跨 region、secondary 只读 vs 不复制、consumer 只读 | |
| 网络函数 vs listing 函数 | `SYSTEM$ALLOWLIST`、PrivateLink 函数是网络用的；付费客户 → `SYSTEM$IS_LISTING_PURCHASED` | 模1 Q37（SYSTEM$ALLOWLIST） |
| 能共享哪些对象 | **external table、dynamic table**；view 和 MV 要写着 **secure** 才选 | 模1 Q27（materialized view） |
| 设不了 listing 的 replication schedule | 请 **ORGADMIN** 开启 **auto-fulfillment** | 新题库 50（改数据库引用） |
