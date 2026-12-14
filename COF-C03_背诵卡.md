# COF-C03 背诵卡

> **怎么用**：先在心里答（或写下来），再点开「答案」。答错或犹豫，就在卡号后面加 🔴（或者告诉 Claude 卡号）。每次先翻 🔴 的。
> **网页版**：用浏览器打开 `COF-C03_背诵卡.html`，一次一张（空格看答案，1 记住了，2 没记住）。网页里标的 🔴 只存在这个浏览器里，换浏览器就看不到；点「复制 🔴 卡号」可以发给 Claude。本文件改了之后，由 Claude 重新生成网页。
> 卡号后面的 `4.3` 是考试大纲的 objective 编号。按 domain 复习时，在本文件里搜「`2.」就能找到 D2 的全部卡。
> 只放要背的：数字、版本、默认值、易混点、看场景选功能。原理和流程看 [学习清单](COF-C03_学习清单.md) 和 [S_6_串成一条线](S_6_串成一条线.md)。
> 卡片按考试大纲和官方文档做，题库题号只是出处。
> **连理由一起说**：真考的选项常是「功能 + because 理由」，同一个功能会配不同的理由。答案里写了「为什么」「干扰项为什么错」的，翻卡时要连理由一起说出来才算记住。
> 最后一组 **JP** 是日语版考试的术语陷阱（日文 → 是什么），详细对照见 [读题法](COF-C03_读题法.md) 第五节。

---

## S6 查询优化

> 覆盖大纲 4.1、4.2、4.3，以及 1.5 的 data clustering、materialized views。4.2 的 QAS 和 4.1 的 workload grouping 在 S5 卡。

### 缓存（4.3）

**S6-01**　`4.3`　空表卡：三种缓存

| | Result cache | Metadata | Warehouse cache |
|---|---|---|---|
| 存什么 | ? | ? | ? |
| 在哪一层 | ? | ? | ? |
| 要不要仓库 | ? | ? | ? |
| 什么时候失效 | ? | ? | ? |

<details><summary>答案</summary>

| | Result cache | Metadata | Warehouse cache |
|---|---|---|---|
| 存什么 | 查询结果 | 微分区的统计信息 | 从存储读进来的表数据 |
| 在哪一层 | Cloud Services | Cloud Services | 仓库（计算层） |
| 要不要仓库 | 不要 | 不要 | 要 |
| 什么时候失效 | 24 小时（复用就续期，最长 31 天）；数据一变就失效 | 一直可用 | 仓库挂起就清空 |

</details>

**S6-02** 🔴　`4.3`　Result cache 保留多久？最长多久？

<details><summary>答案</summary>

24 小时（最少就是 24 小时，时长不能改）。每被复用一次，重新计 24 小时，最长到首次执行后 31 天。〔🧪S6 Q9 ❌〕

**区分**：「至少 24 小时」说的是最少保留多久（时长改不了），不是「24 小时一定失效」。让它作废的是数据变了；一直被复用就一直续期，最长 31 天。

**例**：周一 9:00 跑了一次，之后没人再跑 → 周二 9:00 以后过期；每 8 小时跑一次、数据不变 → 一直有效，到首次执行后第 31 天为止。

</details>

**S6-03**　`4.3`　场景：一条查询每 8 小时跑一次，数据一直没变；第 30 天加载了新数据，之后这条查询变慢了。为什么？

<details><summary>答案</summary>

每次复用都把 24 小时重新计，所以前 30 天结果一直有效。第 30 天数据变了，缓存的结果作废，只能重新算。让它失效的是**数据变了**，不是 24 小时。〔[Q109](题库.md#q109) ❌〕

</details>

**S6-04**　`4.3`　Result cache 复用要满足哪些条件？（说出 4 条）关掉它用哪个参数？

<details><summary>答案</summary>

- 查询文本完全一样（大小写不同、用了表别名都不行）
- 表数据没变，表的微分区也没变（比如没被重新聚类）
- 之前的结果还没过期
- 当前角色对用到的所有表有所需的访问权限
- 不含非确定性函数（RANDOM、UUID_STRING、RANDSTR 等）和外部函数
- 影响结果的配置选项没变

满足这些条件也不保证一定复用。

参数 `USE_CACHED_RESULT`（会话参数），默认开启，可以在账号、用户、会话级关掉。

</details>

**S6-05**　`4.3`　换一个用户、换一个仓库，重跑同一条查询。三种缓存里哪几种还能用？

<details><summary>答案</summary>

Result cache（只要角色有权限）和元数据还能用；warehouse cache 用不上，它只给同一个仓库的查询用。〔[Q87](题库.md#q87) 蒙〕

</details>

**S6-06**　`4.3`　`SELECT COUNT(*) FROM t` 要不要开仓库？Query Profile 里显示什么 operator？

<details><summary>答案</summary>

不要，结果直接从微分区元数据算出来。显示 **Metadata-based Result**。〔[Q89](题库.md#q89) ❌〕

</details>

**S6-07**　`4.3`　仓库刚从挂起恢复，上面的第一条查询特别慢。为什么？怎么改善？

<details><summary>答案</summary>

挂起时 warehouse cache 被清空，第一条查询得重新从存储读数据。改善：把 AUTO_SUSPEND 调长（取舍：挂起省 credit，不挂起留住缓存）。〔[Q84](题库.md#q84) ❌、[Q82](题库.md#q82)〕

- 文档的 AUTO_SUSPEND 建议：BI / SELECT 查询仓库**至少 10 分钟**；DevOps、Data Science 约 5 分钟；跑 task 的仓库立即挂起
- 缓存只有三种。选项里出现「预编译版本 precompiled」这种说法就排除
- 题库选项里的 local disk cache 指的就是 warehouse cache（文档只叫 warehouse cache）

</details>

### 诊断（4.1）

**S6-08**　`4.1`　空表卡：大纲 4.1 点名的四个问题

| 问题 | 在哪看出来 | 对策 |
|---|---|---|
| Bytes spilled | ? | ? |
| Inefficient pruning | ? | ? |
| Exploding joins | ? | ? |
| Queuing | ? | ? |

<details><summary>答案</summary>

| 问题 | 在哪看出来 | 对策 |
|---|---|---|
| Bytes spilled | Statistics 里的 Spilling，先溢出到本地磁盘，再到远程存储（更慢） | 加大仓库、分小批处理 |
| Inefficient pruning | TableScan 的 Partitions scanned ≈ Partitions total | 定义 clustering key |
| Exploding joins | Join operator 输出的行数远多于输入 | 补上或改正 join 条件（缺条件 = 笛卡尔积） |
| Queuing | QUEUED_OVERLOAD_TIME、Query insight | 多集群仓库加集群，或另开仓库分流 |

</details>

**S6-09**　`4.1`　查询溢出到远程存储。把仓库改成多集群，有没有用？

<details><summary>答案</summary>

没用。多集群解决的是并发排队，不会给单条查询更多内存。应该加大仓库，或分小批处理。〔[Q70](题库.md#q70) ❌〕

</details>

**S6-10**　`4.1`　场景：要找出一条慢查询里**哪些操作（operations）**最耗时，用什么？为什么不用 QUERY_HISTORY？

<details><summary>答案</summary>

Query Profile 的 **Most Expensive Nodes**。QUERY_HISTORY 一条查询只有一行，看不到 operator。〔[Q65](题库.md#q65) ❌〕

</details>

**S6-11**　`4.1`　要看**一条查询**的剪枝效果，看哪里？`SYSTEM$CLUSTERING_INFORMATION` 看的是什么？

<details><summary>答案</summary>

Query Profile → TableScan operator → Statistics 里的 Partitions scanned / Partitions total。`SYSTEM$CLUSTERING_INFORMATION` 看的是**整张表**的聚类情况，不是某条查询。〔[Q69](题库.md#q69) 蒙〕

</details>

**S6-12**　`4.1`　空表卡：这些视图各看什么？

| 视图 | 看什么 |
|---|---|
| QUERY_HISTORY | ? |
| QUERY_INSIGHTS | ? |
| QUERY_ATTRIBUTION_HISTORY | ? |
| QUERY_ACCELERATION_HISTORY | ? |
| ACCESS_HISTORY | ? |
| WAREHOUSE_LOAD_HISTORY | ? |

<details><summary>答案</summary>

| 视图 | 看什么 |
|---|---|
| QUERY_HISTORY | 每条查询一行：溢出量、扫描分区数、排队时间等 |
| QUERY_INSIGHTS | 影响性能的问题和改进建议，也有正面的（用到了 clustering key 等）〔[Q61](题库.md#q61)〕 |
| QUERY_ATTRIBUTION_HISTORY | 每条查询花了多少 compute credit |
| QUERY_ACCELERATION_HISTORY | 被 QAS 加速过的查询和消耗的 credit |
| ACCESS_HISTORY | 谁读写了哪些数据 |
| WAREHOUSE_LOAD_HISTORY | 仓库负载 |

</details>

**S6-13**　`4.1`　数字：ACCOUNT_USAGE.QUERY_HISTORY 保留多久？延迟最长多久？Information Schema 的 QUERY_HISTORY 表函数能查多久？

<details><summary>答案</summary>

保留 365 天；延迟最长 45 分钟（所以刚跑完的查询查不到）；Information Schema 只能查最近 7 天，但更新更快。WAREHOUSE_LOAD_HISTORY 延迟最长 3 小时。〔[Q36](题库.md#q36)〕

</details>

**S6-14**　`4.1`　QUERY_ATTRIBUTION_HISTORY 不包括哪些费用？要按部门分摊成本，用什么？

<details><summary>答案</summary>

不包括：仓库空闲时间、Cloud Services、存储、数据传输、serverless 功能、AI 服务。

分摊：**object tag** 打在仓库、用户上；同一个应用替多个部门跑查询时，用 **query tag**（`QUERY_TAG` 会话参数）区分。

</details>

### 微分区与聚类（1.5、4.2）

**S6-15**　`1.5`　每个微分区记了哪些元数据？

<details><summary>答案</summary>

每列值的范围（min / max）、不同值的个数，以及其他用于优化的属性。剪枝、`COUNT(*)`、clustering depth 都靠它。〔[Q91](题库.md#q91) 蒙〕

</details>

**S6-16** 🔴　`1.5`　natural clustering 指的是什么？由什么决定？

<details><summary>答案</summary>

数据在微分区之间的分布，由数据插入、加载的顺序决定。不是微分区大小、加载频率，也不是一个值在一个微分区里出现几次。〔🧪S6 Q3 ❌❌〕

**区分**：natural clustering = 数据**本来就有**的顺序（按加载顺序自然形成）；clustering key = 你**指定**的顺序，由 Snowflake 帮你重排。

**例**：订单表每天加载当天的订单 → 数据自然按日期排好，查「12 月的订单」只扫少数几个微分区，这就是 natural clustering。后来大量 UPDATE、乱序补数据把日期打散 → 重叠变多，这时才需要给 order_date 定义 clustering key。

</details>

**S6-17**　`1.5`　Snowflake 维护哪些聚类元数据？有没有「跨表 across tables」的？

<details><summary>答案</summary>

按**每张表**维护：微分区总数、互相重叠的微分区数、重叠深度。没有跨表的，看到 across tables 就排除。〔🧪S6 Q4 ❌❌〕

**区分**：聚类元数据只看**一张表内部**的微分区重叠；`SYSTEM$CLUSTERING_INFORMATION` 查的也是一张表。没有任何东西会比较表和表之间的重叠。

**例**：orders 和 customers 两张表的微分区互不相干，「两张表之间的平均重叠」本身就没有意义 → 选项里看到 across tables 直接排除。

</details>

**S6-18**　`1.5`　Clustering depth 是什么意思？越大越好还是越小越好？空表是多少？

<details><summary>答案</summary>

重叠微分区的平均深度，可以理解成「查一个值平均要扫几个微分区」。**越小越好**；空表是 0。它不是绝对标准，查询性能才是最好的判断依据。〔[Q80](题库.md#q80) 蒙〕

</details>

**S6-19** 🔴　`4.2`　Clustering key 可以由什么组成？一般最多几列？基数怎么选？多列时怎么排？

<details><summary>答案</summary>

- 一列或多列，也可以是表达式〔🧪S6 Q7 ❌❌〕
- 一般最多 3～4 列
- 基数要适中：太低（布尔值）剪枝效果小；太高（纳秒时间戳）就用表达式降低，比如转成日期
- 多列时按基数**从低到高**排

**区分**：clustering key 能写**表达式**，不只是列名；一张表只能有**一个** clustering key（里面可以有几列），要多个就建多个 MV。

**例**：`CLUSTER BY (region, TO_DATE(event_ts))`：region 基数低放前面，日期放后面；纳秒级的 event_ts 基数太高，转成日期再用。

</details>

**S6-20** 🔴　`4.2`　什么样的表适合定义 clustering key？什么时候该定义？

<details><summary>答案</summary>

适合：表很大（TB 级，课程说 1TB 以上，按数据量算，不按行数〔🧪S6 Q6 ❌〕）；查询是 selective 的或要排序；大部分查询能用上同一个 key；查询多、变动少的表最划算。

时机：查询比预期慢或越来越慢、clustering depth 很大。不是所有表都适合，初次聚类和维护都要花钱。

**区分**：看数据量和查询方式，不看行数：大（TB 级）、查得多、改得少、过滤列固定 → 定义；小表、一直在改的表 → 不定义（重新聚类一直花钱）。

**例**：5 TB 的点击日志，每天只追加，报表都按日期过滤 → 适合；100 MB 的维表，或每分钟都在 UPDATE 的表 → 不适合。

</details>

**S6-21** 🔴　`4.2`　哪些查询能从 clustering 受益？

<details><summary>答案</summary>

按 clustering key 过滤的（包括范围、不等式过滤），或按它排序的（ORDER BY、GROUP BY、部分 join）。〔[Q92](题库.md#q92) 蒙〕

**区分**：clustering 帮的是「按 key 过滤（包括范围）或排序」；SOS 帮的是「在很多不同值里找一个具体值」（点查）。

**例**：`WHERE order_date BETWEEN '2026-12-01' AND '2026-12-07'`、`GROUP BY order_date` → clustering；`WHERE email = 'a@b.com'` → SOS。

</details>

**S6-22** 🔴　`4.2`　Automatic Clustering：要指定仓库吗？resource monitor 管得了吗？会阻塞 DML 吗？最低版本？

<details><summary>答案</summary>

- serverless，不用指定仓库；resource monitor 管不了这部分 credit
- 不阻塞 DML
- **Standard** 版就有
- 给表定义 clustering key 就自动开启；只在有好处时才重新聚类；可以暂停，暂停期间不收费

**区分**：和 MV 维护、SOS 一样是 serverless（不指定仓库、resource monitor 管不了，花费要用 Budget 看）；不同的是它 **Standard 就有**，MV、SOS 要 Enterprise。

**例**：`ALTER TABLE t CLUSTER BY (d)` 之后就自动开始，不用建 task、不用指定仓库；想省钱就 `ALTER TABLE t SUSPEND RECLUSTER`，暂停期间不收费。

</details>

### Search Optimization（4.2）

**S6-23** 🔴　`4.2`　point lookup 和「高基数」各是什么意思？大表、高基数列上的点查选什么？

<details><summary>答案</summary>

- point lookup（点查）：用等号查一个具体的值，只返回几行
- 高基数：列里不同的值很多（ID、邮箱、UUID）
- 选 **Search Optimization Service**。基数太高的列不适合直接做 clustering key。〔[Q72](题库.md#q72) ❌〕

**区分**：高基数 + 用等号查一个值 → SOS；基数适中 + 范围过滤或排序 → clustering。ID、UUID 这种基数很高的列，文档说不适合直接当 clustering key。

**例**：10 亿行的用户表，`WHERE user_id = 'u_123'` 只返回 1 行 → SOS。文档的高基数标准：过滤用到的列里，至少一列约 10 万个以上不同值。

</details>

**S6-24** 🔴　`4.2`　SOS 建的数据结构叫什么？记录什么？最低版本？开启要什么权限？除了点查还支持什么？

<details><summary>答案</summary>

- **search access path**：记录各列的值可能出现在哪些微分区里〔[Q93](题库.md#q93) 蒙〕
- Enterprise 及以上
- 表的 OWNERSHIP + 所在 schema 的 ADD SEARCH OPTIMIZATION；查询只要 SELECT
- 子串和正则、半结构化数据、地理空间

**区分**：SOS 是**另建**一份 search access path（多占存储，约原表的 1/4）；clustering 是**重排表本身**（基本不多占存储）。两者都是为了少扫微分区。

**例**：search access path 像书后面的索引：查 user_id = 'u_123'，先查它，知道这个值只可能在 3 个微分区里，就只读这 3 个。

</details>

### Materialized View（1.5、4.2）

**S6-25** 🔴　`1.5`　MV 的定义能不能 join？能引用几张表？不能用哪些东西？最低版本？

<details><summary>答案</summary>

- 不能 join（self-join 也不行），只能引用 **1** 张表〔🧪S6 Q2 ❌〕
- 不能用 UDF、window functions、HAVING、ORDER BY、LIMIT；不能查别的视图或 MV；可以查外部表
- Enterprise 及以上

**区分**：MV **只能查一张表**、不能 join；普通视图 join 几张表都行。要「多表 join + 预先算好」→ 用 Dynamic Table。

**例**：`SELECT region, SUM(amount) FROM sales GROUP BY region` 可以做成 MV；`sales JOIN customers` 就不行，改用 Dynamic Table。

</details>

**S6-26** 🔴　`4.2`　场景：结果的行比基表少很多、计算量大、基表不常变、只用一张表。选什么？为什么普通视图不行？

<details><summary>答案</summary>

MV。普通视图只存一条 SELECT，每次查询都重新算，不会变快。〔[Q76](题库.md#q76) ❌〕

**区分**：普通视图只存 SQL，每次查都重算，不会变快；MV 存结果，快，但要花维护费、占存储。结果常变、很少用、或者计算本来就便宜 → 普通视图就够。

**例**：BI 每天查几百次的「各地区月销售额」，基表一天只加载一次 → MV；偶尔看一眼的明细查询 → 普通视图。

</details>

**S6-27** 🔴　`4.2`　MV 由谁维护？要不要额外花钱？查到的数据是不是最新的？SQL 里要不要写 MV 的名字？

<details><summary>答案</summary>

Snowflake 在后台自动维护，按 serverless 计费，结果还占存储。数据总是最新的。不用写名字，优化器会自动改写查询去用 MV。

**区分**：MV 的数据**总是最新**（后台没跟上时，查询时补上）；Dynamic Table 有 target lag，**允许落后**一段时间。

**例**：基表刚插入一行，马上查 MV 就能看到；Dynamic Table 设 TARGET_LAG = 1 小时，这一行可能 1 小时内都看不到。

</details>

**S6-28** 🔴　`4.2`　声明式 SQL 管道、过程式逻辑、单表查询加速，各选什么？要让聚合查询快速出结果，哪两种对象？

<details><summary>答案</summary>

- 声明式管道（只写要什么结果）→ Dynamic Table
- 过程式逻辑（存储过程、MERGE、自定义调度）→ Streams + Tasks
- 单表查询加速 → MV
- 聚合查询快：**MV + Dynamic Table**，两者都存着算好的结果〔[Q64](题库.md#q64) 蒙〕

**区分**：看题干怎么描述：「声明要什么结果」→ Dynamic Table；「一步步写怎么做（MERGE、IF、调外部 API）」→ Streams + Tasks；「让某张表上的查询更快」→ MV。

**例**：「把订单和客户 join 成宽表，每 10 分钟更新」→ Dynamic Table；「新订单一进来就 MERGE 进汇总表，再调外部 API」→ Streams + Tasks；「加速 sales 表上一个很重的聚合查询」→ MV。

</details>

### 综合

**S6-29** 🔴　`4.2`　空表卡：Clustering / SOS / MV 怎么选

| | Automatic Clustering | SOS | MV |
|---|---|---|---|
| 做法 | ? | ? | ? |
| 适合 | ? | ? | ? |
| 额外存储 | ? | ? | ? |

<details><summary>答案</summary>

| | Automatic Clustering | SOS | MV |
|---|---|---|---|
| 做法 | 重排表本身的数据 | 另建 search access path | 另存预先算好的结果 |
| 适合 | 按 key 列过滤，范围、不等式过滤 | 只返回少量行的点查；子串、半结构化、地理空间 | 反复的重计算（聚合等）；查外部表 |
| 额外存储 | 基本没有 | 有 | 有 |

一句话：Clustering 和 SOS 让查询**少读**，MV 让查询**少算**。题目问「优化存储」（数据物理怎么排列）选 Automatic Clustering。〔[Q66](题库.md#q66)〕

**区分**：Clustering 改表本身；SOS 和 MV 另外占存储。Clustering、SOS 让查询少读，MV 让查询少算。

**例**：同一张 sales 表：按周查销售额（范围）→ Clustering；查某一个订单号（点查）→ SOS；每天几百次的「按地区汇总」→ MV。

</details>

**S6-30** 🔴　`4.2`　版本：MV、SOS、QAS、Automatic Clustering 各要什么版本？

<details><summary>答案</summary>

MV、SOS、QAS 都要 **Enterprise** 及以上；Automatic Clustering **Standard** 就有。

**区分**：「让查询更快」的功能里，只有 Automatic Clustering 在 Standard 就有；MV、SOS、QAS 都要 Enterprise。Enterprise 多出来的主要功能 =「多・久・快・藏」，这里是「快」。

**例**：题目说「公司用 Standard 版，想加速查询」→ 选项里只剩 Automatic Clustering（以及加大仓库）。

</details>

---

## S2 架构与功能（前半：6～20 讲）

> 覆盖大纲 1.1、1.3、1.5 的表类型和视图类型。

### 架构（1.1）

**S2-01** 🔴　`1.1`　空表卡：三层架构

| 层 | 负责什么 |
|---|---|
| Cloud Services | ? |
| Compute（虚拟仓库） | ? |
| Storage | ? |

<details><summary>答案</summary>

| 层 | 负责什么 |
|---|---|
| Cloud Services | 认证、访问控制、**元数据管理**、**查询解析与优化**、基础设施管理 |
| Compute（虚拟仓库） | 执行 SELECT、DML、加载（`COPY INTO <table>`）、卸载（`COPY INTO <location>`）；仓库互相隔离，可随时调大小、自动挂起和恢复 |
| Storage | 存数据本身：列式、压缩、加密；结构化、半结构化、非结构化都能存 |

⚠️ 元数据描述 Storage 里的数据，但归 **Cloud Services** 管。〔[Q2](题库.md#q2) ❌、[Q13](题库.md#q13) ❌〕

</details>

**S2-02**　`1.1`　Snowflake 是 shared-disk 还是 shared-nothing 架构？

<details><summary>答案</summary>

两者混合（hybrid）：数据集中存放，所有计算节点都能读（shared-disk）；查询由 MPP 计算集群执行，每个节点在本地存一部分数据（shared-nothing）。

</details>

**S2-03** 🔴　`1.1`　Snowflake 跑在哪些云平台上？用户要不要自己管硬件和软件的安装、升级？

<details><summary>答案</summary>

AWS、Azure、GCP。不用：没有硬件要选、装、配置、管理，几乎没有软件要装，维护和升级都由 Snowflake 做。Snowflake 完全跑在云基础设施上，不能跑在私有云基础设施上（on-premises 或 hosted）。

</details>

**S2-04** 🔴　`1.5`　微分区多大？用户能不能自己定义？数据修改时怎么处理？

<details><summary>答案</summary>

50～500 MB（未压缩），列式存储（columnar storage）。自动划分，用户不能定义、不能改大小。数据修改时不改原来的微分区，而是写新的、把旧的标成删除，只动受影响的那几个；旧的留给 Time Travel 和 Fail-safe（课程叫 immutable，只换不改）。

</details>

### 版本与对象（1.1、1.3）

**S2-05** 🔴　`1.1`　空表卡：四个版本各记什么

| 版本 | 关键功能 |
|---|---|
| Standard | ? |
| Enterprise | ? |
| Business Critical | ? |
| VPS | ? |

<details><summary>答案</summary>

| 版本 | 关键功能 |
|---|---|
| Standard | Time Travel 最多 1 天；Automatic Clustering |
| Enterprise | **90 天 Time Travel**、多集群仓库、MV、SOS、QAS、列级安全（masking）、row access policy |
| Business Critical | Tri-Secret Secure、PrivateLink、HIPAA / PCI DSS、failover / client redirect |
| VPS | BC 的全部功能 + 和其他所有 Snowflake 账号隔离的独立环境 |

高版本包含低版本的全部功能（例外：文档功能表里 VPS 没有 Marketplace、public listing、Data Clean Rooms）。〔[Q4](题库.md#q4)〕

</details>

**S2-06** 🔴　`1.3`　容器（container）的层级顺序？用户、角色、仓库直接属于哪一级？

<details><summary>答案</summary>

Organization → Account → Database → Schema → 表、视图等。用户、角色、仓库、数据库都直接属于 **Account**。所有对象都能单独授权（securable）。

</details>

**S2-07** 🔴　`1.3`　下面这些对象，哪些属于 Account 级，哪些属于 Schema 级？
user、role、warehouse、database、share、resource monitor、network policy、table、view、stage、file format、sequence、UDF、stored procedure、pipe、stream、task

<details><summary>答案</summary>

- **Account 级**：user、role、warehouse、database、share、resource monitor、network policy（还有 integration、application）
- **Schema 级**：table、view、stage、file format、sequence、UDF、stored procedure、pipe、stream、task（还有 ML model）

判断法：名字要写成 `db.schema.对象` 的，是 Schema 级，都是「放在某个数据库里的数据，或处理这些数据的东西」。只写名字、跨所有数据库通用的，是 Account 级：人（user、role）、算力（warehouse）、钱（resource monitor）、门（network policy）、对外（share、integration），再加装数据的柜子（database）。

</details>

**S2-08** 🔴　`1.3`　场景：几个业务单元的数据要互相隔离，但又要统一管理。怎么设计？组织级的管理用哪个角色？

<details><summary>答案</summary>

一个 Organization 下建**多个 Account**。账号是最强的隔离边界；只按数据库分开，ACCOUNTADMIN 还是能看到全部数据。组织级管理用 **ORGADMIN**。〔[Q103](题库.md#q103) ⚠️ 蒙〕

</details>

**S2-09** 🔴　`1.3`　Account identifier 有哪两种格式？推荐哪种？

<details><summary>答案</summary>

`orgname-accountname`（推荐）；account locator（旧的）。

</details>

### 表与视图（1.5）

**S2-10** 🔴　`1.5`　空表卡：三种表

| 表类型 | `SHOW TABLES` 的 kind | Time Travel | Fail-safe | 存在多久 |
|---|---|---|---|---|
| Permanent | ? | ? | ? | ? |
| Transient | ? | ? | ? | ? |
| Temporary | ? | ? | ? | ? |

<details><summary>答案</summary>

| 表类型 | `SHOW TABLES` 的 kind | Time Travel | Fail-safe | 存在多久 |
|---|---|---|---|---|
| Permanent | **`TABLE`**（不是 PERMANENT） | Standard 0～1 天；Enterprise 起 0～90 天 | 7 天 | 到删除为止 |
| Transient | `TRANSIENT` | 0～1 天 | 无 | 到删除为止 |
| Temporary | `TEMPORARY` | 0～1 天 | 无 | 会话结束就删 |

</details>

**S2-11** 🔴　`1.5`　场景：想降低 Time Travel + Fail-safe 的存储费（CDP 成本），用哪种表？

<details><summary>答案</summary>

Transient 表：没有 Fail-safe，Time Travel 最多 1 天。〔[Q19](题库.md#q19)〕

</details>

**S2-12** 🔴　`1.5`　External table 的数据存在哪？能不能写？在它上面建哪种 stream？

<details><summary>答案</summary>

数据在外部 stage 里，Snowflake 只存元数据；只读；建 **insert-only** stream。〔[Q6](题库.md#q6) ❌、[Q56](题库.md#q56) ❌〕

</details>

**S2-13** 🔴　`1.5`　题眼「数据湖仓 + ACID 事务 + schema evolution」选哪种表？Open Catalog 是什么？

<details><summary>答案</summary>

Apache Iceberg 表：开放表格式，数据和元数据文件放在云存储里，通常是客户自己的（通过 External Volume 连接）；支持 ACID、schema evolution、hidden partitioning、快照。

Open Catalog：基于 Apache Polaris 的 Iceberg REST catalog，让 Spark、Trino 等其他引擎也能统一读写 Iceberg 表。〔[Q8](题库.md#q8) 蒙、[Q12](题库.md#q12) 蒙〕

</details>

**S2-14** 🔴　`1.5`　空表卡：三种视图

| 视图 | 存什么、有什么特点 |
|---|---|
| Standard | ? |
| Secure | ? |
| Materialized | ? |

<details><summary>答案</summary>

| 视图 | 存什么、有什么特点 |
|---|---|
| Standard | 只存查询定义，每次被引用时执行查询 |
| Secure | 定义只给授权用户看；可能比普通视图慢；Share 默认只能共享 secure 对象 |
| Materialized | 结果预先算好存起来，后台自动维护（收费）；只能查一张表；要 **Enterprise** |

Standard 和 Materialized 都可以设成 secure。

</details>

### Snowsight、数据类型、参数（1.2、1.3）

**S2-15** 🔴　`1.2`　Snowsight 里哪些功能能把代码写进 Git 仓库？

<details><summary>答案</summary>

Streamlit、Workspaces、Notebooks。文档的说法：用 Git workspace 编辑、提交、推送文件，Streamlit 应用和 notebook 的文件也是这样。〔[Q7](题库.md#q7) 蒙〕

</details>

**S2-16** 🔴　`1.3`　建表时写 `CHARACTER(25)`，Snowsight 里显示成什么类型？

<details><summary>答案</summary>

`VARCHAR(25)`。CHAR、CHARACTER、STRING、TEXT 都是 VARCHAR 的同义词。〔[Q18](题库.md#q18)〕

</details>

**S2-17** 🔴　`1.3`　参数分哪三类？各自从上到下的覆盖顺序？

<details><summary>答案</summary>

Account / Session / Object。下层覆盖上层：

- Session 参数：Account → User → Session
- Object 参数：Account 级设默认值，对象级覆盖；对象之间也是下层覆盖上层，比如 Database → Schema → Table（见 S2-18）

</details>

**S2-18** 🔴　`1.3`　场景：数据库的 DATA_RETENTION_TIME_IN_DAYS 是 10，schema 是 5。在这个 schema 里新建表，继承几天？

<details><summary>答案</summary>

5 天，继承最近的上层（schema）。〔[Q16](题库.md#q16)〕

</details>

---

## S2 架构与功能（后半：21～31 讲）

> 覆盖大纲 1.3 的 UDF、存储过程、sequence；3.2 的 streams、tasks、dynamic tables；1.2 的 CLI 和 VS Code；3.3 的 drivers、connectors、Git integration；2.3 的成本。

### 函数与过程（1.3）

**S2-19**　`1.3`　空表卡：UDF 和存储过程

| | UDF | 存储过程 |
|---|---|---|
| 怎么调用 | ? | ? |
| 必须有返回值吗 | ? | ? |
| 能做 DDL / DML 吗 | ? | ? |
| 默认用谁的权限 | — | ? |

<details><summary>答案</summary>

| | UDF | 存储过程 |
|---|---|---|
| 怎么调用 | 在 SELECT 里当表达式用 | `CALL` |
| 必须有返回值吗 | 必须 | 可以不返回 |
| 能做 DDL / DML 吗 | 不能，只能查询 | 能 |
| 默认用谁的权限 | — | **owner's rights**，也可以设成 caller's rights |

</details>

**S2-20**　`1.3`　场景（官方样题）：存储过程查一张受限的表，调用者只有 EXECUTE 权限、没有表的 SELECT 权限，调用却成功了。新要求：没有 SELECT 权限的调用者执行时要失败。怎么改？

<details><summary>答案</summary>

用 **EXECUTE AS CALLER** 重建存储过程，改成用调用者的权限执行。现在能成功，是因为默认用 owner's rights。

</details>

**S2-21**　`1.3`　UDF、UDTF、UDAF 有什么区别？SQL UDF 能引用哪些对象？

<details><summary>答案</summary>

- UDF（标量）：每行返回一个值
- UDTF（表函数）：每行返回一个表格结果，在 FROM 里用 `TABLE(...)` 调用
- UDAF（聚合）：对多行做计算，只有 Python 支持
- SQL UDF 能引用：表、视图、其他函数〔[Q67](题库.md#q67) ❌〕

</details>

**S2-22**　`1.3`　Sequence 生成的数字保证连续、没有空号吗？

<details><summary>答案</summary>

不保证。保证唯一，但可能有间隙。

</details>

### Stream、Task、Dynamic Table（3.2）

**S2-23**　`3.2`　空表卡：三种 stream

| 类型 | 记录什么 | 建在哪 |
|---|---|---|
| Standard | ? | ? |
| Append-only | ? | ? |
| Insert-only | ? | ? |

<details><summary>答案</summary>

| 类型 | 记录什么 | 建在哪 |
|---|---|---|
| Standard | 增、删、改 | 标准表、视图等 |
| Append-only | 只记新增 | 标准表、dynamic table、Snowflake 管理的 Iceberg 表、视图 |
| Insert-only | 只记新增 | **外部表**、外部管理的 Iceberg 表 |

</details>

**S2-24**　`3.2`　Stream 什么时候会失效（stale）？保留期最多自动延长几天？源表改名会不会失效？用 CREATE OR REPLACE 重建源表呢？

<details><summary>答案</summary>

stream 的 offset 超出源表的数据保留期就失效。源表保留期不到 14 天时会自动延长，默认最多延长到 **14 天**（`MAX_DATA_EXTENSION_TIME_IN_DAYS`）。改名**不会**失效；重建源表**会**失效。一张表可以建多个 stream。stage 本身不能建 stream，只能跟踪它的 directory table。〔[Q55](题库.md#q55) ❌〕

</details>

**S2-37**　`3.2`　场景（官方样题 2）：克隆一个 schema，里面有一张表和一个 stream，stream 里有几千条还没消费的变更记录。克隆完查克隆里的 stream，一条都没有。为什么？下面三种说法错在哪？① stream 不会被克隆；② 克隆的 stream 和原来的共用 offset；③ 等克隆的表有新 DML，那几千条就会出现

<details><summary>答案</summary>

克隆里的 stream 读不到原来没消费的记录（文档：克隆 database / schema 时，克隆里 stream 的未消费记录不可访问）。

- ① 错：stream 跟着 schema 一起被克隆了，只是原来的记录读不到
- ② 错：两个 stream 各管各的，原来的 stream 被消费不会影响克隆
- ③ 错：有新 DML 后看到的只是新的变更，原来那几千条不会出现

〔官方样题 2；日文：未消費の変更記録〕

</details>

**S2-25**　`3.2`　新建的 task 是什么状态？怎么让它按计划跑？有哪两种计算资源？没有新数据时想跳过执行，加什么？

<details><summary>答案</summary>

- 新建是 **suspended**，要 `ALTER TASK … RESUME`（`EXECUTE TASK` 只手动跑一次）
- Serverless，或 user-managed（自己指定仓库）
- `WHEN SYSTEM$STREAM_HAS_DATA('stream名')`，没有新变更就跳过，省 credit

</details>

**S2-26**　`3.2`　场景各选什么？① 只处理变化的行，每 20 分钟自动跑，不用人工；② 从两张表汇总数据，不想自己管依赖和调度

<details><summary>答案</summary>

① Stream + 定时 Task〔[Q60](题库.md#q60)〕；② Dynamic Table〔[Q112](题库.md#q112) ❌〕

</details>

**S2-27**　`3.2`　Dynamic Table：TARGET_LAG 最小多少？设成 DOWNSTREAM 是什么意思？REFRESH_MODE 有哪三种？

<details><summary>答案</summary>

- TARGET_LAG 最小 **60 秒**
- DOWNSTREAM：自己不定时，等依赖它的下游 DT 刷新时才跟着刷新
- AUTO（默认，建表时选定一次就固定）/ INCREMENTAL / FULL
- 现在文档里还有 ADAPTIVE、CUSTOM_INCREMENTAL，AUTO 也改成选 ADAPTIVE 或 FULL。这些 2026-07 才 GA，不考，按上面三种记

</details>

**S2-28**　`3.2`　Dynamic Table 设了增量刷新，却只能全量刷新。可能是查询里用了什么？

<details><summary>答案</summary>

不支持增量的写法：LATERAL JOIN（LATERAL FLATTEN 可以）、EXCEPT / INTERSECT / MINUS；UDTF 只能放在 lateral join 里，而且一律全量刷新。DISTINCT、GROUP BY、UNION ALL 都支持增量。〔[Q62](题库.md#q62) ❌〕

</details>

### 工具与连接（1.2、3.3）

**S2-29**　`1.2`　SnowSQL 和 Snowflake CLI 各主要用来做什么？

<details><summary>答案</summary>

- SnowSQL：legacy 命令行客户端，跑 SQL 查询和所有 DDL / DML，包括**加载和卸载数据**〔[Q9](题库.md#q9) ❌〕
- Snowflake CLI（`snow`）：新一代开发者工具，用来**创建、管理、更新应用**（Streamlit、Native Apps、Snowpark 等）；能装在 Linux / macOS / Windows〔[Q1](题库.md#q1) 蒙〕

</details>

**S2-30**　`1.2`　Snowflake CLI 的连接配置优先级（从高到低）？VS Code 扩展的连接配置写在哪个文件？

<details><summary>答案</summary>

文档的顺序：

1. 命令行参数（`--role`）
2. 指定连接的环境变量（`SNOWFLAKE_CONNECTIONS_<连接名>_ROLE`）
3. `config.toml` / `connections.toml` 里定义的连接
4. 通用环境变量（`SNOWFLAKE_ROLE`）

⚠️ [Q17](题库.md#q17) 的答案说「SNOWFLAKE_ROLE 优先于 config.toml」，和文档相反；那道题记住这个答案：返回 SYSADMIN，是因为环境变量 SNOWFLAKE_ROLE 盖过了 config.toml 里的 role，另外三个说法明显不对。〔Q17 ❌〕

VS Code 扩展：`connections.toml`〔[Q107](题库.md#q107) ❌〕。

</details>

**S2-31**　`1.2`　Snowflake CLI 的三种变量模板语法，各怎么写？默认启用吗？

<details><summary>答案</summary>

| 语法 | 写法 | 默认 |
|---|---|---|
| STANDARD | `<% var %>` | 启用（官方推荐） |
| LEGACY | `&var` / `&{ var }` | 启用（沿用 SnowSQL，已弃用） |
| JINJA | `{{ var }}` | 不启用，要加 `--enable-templating JINJA` |

〔[Q3](题库.md#q3) ⚠️ ❌〕

</details>

**S2-32**　`3.3`　Snowflake 有哪些驱动？Snowpark 支持哪些语言？用 Python 连 Snowflake 有哪两种选择？

<details><summary>答案</summary>

- 驱动：JDBC、ODBC、Python（Snowflake Connector for Python）、Node.js、Go、.NET、PHP；另有 Kafka、Spark connector
- Snowpark：Python、Java、Scala〔[Q15](题库.md#q15)〕
- Python：Snowpark API、Streamlit in Snowflake〔[Q21](题库.md#q21)〕

</details>

**S2-33**　`3.3`　Git 集成要建哪几个对象？

<details><summary>答案</summary>

- **API integration**：一定要建
- **Secret**（存用户名和 token）：用 token 访问私有仓库时要建；用 OAuth 或公开仓库就不用
- Git repository 对象（`CREATE GIT REPOSITORY`）：要把仓库克隆进 Snowflake 时才建；文档更推荐直接用 Git workspace
- 没有 security integration〔[Q44](题库.md#q44) ⚠️ ❌ 用 token：按文档记 secret + API integration〕
- 也不用 storage integration：那是外部 stage 连云存储（S3 / GCS / Azure）用的，和 Git 无关

</details>

### 计费（2.3）

**S2-34**　`2.3`　费用分哪三大块？Cloud Services 什么时候才收费？仓库怎么计费？数据传输怎么收费？

<details><summary>答案</summary>

- 计算 / 存储 / 数据传输
- Cloud Services 超过当天仓库用量的 **10%** 才收费
- 仓库按秒计费，每次启动或恢复**最少收 60 秒**
- 传入免费，传出收费

</details>

**S2-35**　`2.3`　空表卡：Budget 和 Resource Monitor

| | Budget | Resource Monitor |
|---|---|---|
| 监控范围 | ? | ? |
| 能不能预测 | ? | ? |
| 超了怎么办 | ? | ? |

<details><summary>答案</summary>

| | Budget | Resource Monitor |
|---|---|---|
| 监控范围 | 仓库 + **serverless 功能**（Snowpipe、serverless task、Automatic Clustering、MV 等）；可按 tag | **只有仓库** |
| 能不能预测 | 能，按趋势预测会不会超支 | 不能，按已用 credit 占配额的百分比触发 |
| 超了怎么办 | 只发通知 | 通知，或**挂起仓库** |

Resource monitor 只有 ACCOUNTADMIN 能建；它只管仓库（包括给仓库用的 cloud services），管不了 serverless 功能和 AI 服务。Budget 用 stored procedure 做自定义动作（比如挂起仓库）是 2026-02 才有的，不考。

</details>

**S2-36**　`2.3`　场景各选什么？① 对比预计和实际的月成本；② 监控 Snowpipe 的花费

<details><summary>答案</summary>

① Budgets〔[Q37](题库.md#q37)〕；② Budget。Snowpipe 是 serverless，resource monitor 管不了〔[Q38](题库.md#q38) ❌〕

</details>

---

## S3 AI 与应用开发（32～37 讲）

> 覆盖大纲 1.6：Snowflake Notebooks、Streamlit in Snowflake、Snowpark、Snowflake Cortex（AI SQL functions、Cortex Search、Cortex Analyst）、Snowflake ML。12/12 小测试 6 题错 5、蒙对 1，这组整组先翻。

### 看场景选功能（1.6）

**S3-1**　`1.6`　空表卡：看场景选功能

| 场景 | 选什么 |
|---|---|
| 用 Python / Java / Scala 写代码处理 Snowflake 里的数据 | ? |
| 做一个网页应用，分享给别人用 | ? |
| 在 Snowsight 里一格一格写 SQL / Python，交互式分析 | ? |
| 不建模型，直接在 SQL 里调大模型（LLM）处理文本 | ? |
| 用现成的函数做预测、找异常、找出是什么让指标变了 | ? |
| 业务人员用自然语言问**表里**的数据，不写 SQL | ? |
| 对大量**文本**做「模糊」搜索（常用于 RAG） | ? |

<details><summary>答案</summary>

| 场景 | 选什么 |
|---|---|
| 用 Python / Java / Scala 写代码处理 Snowflake 里的数据 | **Snowpark** |
| 做一个网页应用，分享给别人用 | **Streamlit in Snowflake** |
| 在 Snowsight 里一格一格写 SQL / Python，交互式分析 | **Snowflake Notebooks** |
| 不建模型，直接在 SQL 里调大模型（LLM）处理文本 | **Snowflake Cortex**（AI SQL functions） |
| 用现成的函数做预测、找异常、找出是什么让指标变了 | **ML Functions** |
| 业务人员用自然语言问**表里**的数据，不写 SQL | **Cortex Analyst** |
| 对大量**文本**做「模糊」搜索（常用于 RAG） | **Cortex Search** |

先问两件事：数据是**表**（结构化）还是**文本 / 文档**（非结构化）？要的是**写代码**、**做界面**，还是**直接要答案**？

</details>

### Snowpark（1.6）

**S3-2**　`1.6`　Snowpark 支持哪三种语言？代码在哪里执行、什么时候执行？

<details><summary>答案</summary>

- **Java、Python、Scala**〔[Q15](题库.md#q15) ❌〕
- 计算全在 Snowflake 里完成，不用另建集群
- 惰性执行：DataFrame 写好不马上跑，调用 `collect()` 这类 action 时才把 SQL 发给 Snowflake

**干扰项为什么错**：SQL Scripting（文档叫 Snowflake Scripting）是在 SQL 里写变量、循环、分支的过程式 SQL，不是 Snowpark 的语言；Snowpark Container Services 是跑容器的服务，名字带 Snowpark，但不是写 Snowpark 代码用的语言；Streamlit 是做网页应用的。

</details>

**S3-3**　`1.6`　哪两个界面 / 服务能让用户用 Python 连 Snowflake？为什么 Snowflake CLI、Snowsight 不算？

<details><summary>答案</summary>

- **Snowpark API**（Python 版）和 **Streamlit in Snowflake**（应用本身就用 Python 写）〔[Q21](题库.md#q21) ❌〕
- Snowflake CLI 是命令行工具，在终端里敲 `snow` 命令，题库不算「用 Python 连」
- Snowsight 是网页界面；AI_EXTRACT 是从文档里提取字段的 AI 函数

实际工作中还有 Snowflake Connector for Python（S2-29 讲的 driver），这题的选项里没有它。

</details>

### Notebooks 和 Streamlit（1.6）

**S3-4**　`1.6`　Snowflake Notebooks 是什么？有哪几种单元格？SQL 和 Snowpark 查询在哪里跑？

<details><summary>答案</summary>

Snowsight 里的单元格式开发界面。单元格有 **SQL、Python、Markdown** 三种。SQL 和 Snowpark 查询始终在 **warehouse** 上跑。

</details>

**S3-5**　`1.6`　场景：要做一个给 ML / 数据科学用的网页应用，并分享给别人。选什么？它的计算和权限怎么管？

<details><summary>答案</summary>

- **Streamlit in Snowflake**〔[Q11](题库.md#q11) ❌〕
- Streamlit 本身是开源的 Python 库；放在 Snowflake 里，计算和存储由 Snowflake 管，应用是 Snowflake 里的对象，用 RBAC 控制谁能用

**干扰项为什么错**：Cortex AI 是调大模型的函数，不做网页；Snowsight 是 Snowflake 自己的网页界面（在里面建和打开 Streamlit 应用），不是你做出来分享给别人的应用。

</details>

### Cortex 和 ML（1.6）

**S3-6**　`1.6`　场景：想用 LLM 直接在 Snowflake 里从客户数据得出洞察，不建、不部署自己的模型。选什么？需要什么角色？

<details><summary>答案</summary>

- **Snowflake Cortex**：用 AI SQL functions（`AI_COMPLETE`、`AI_SENTIMENT`、`AI_CLASSIFY` 等）在 SQL 里直接调 LLM〔[Q102](题库.md#q102) 蒙〕
- 调用权限来自 `SNOWFLAKE.CORTEX_USER` 数据库角色
- 旧名是 `SNOWFLAKE.CORTEX.COMPLETE` 这类，考试可能用旧名

**干扰项为什么错**：Snowpark ML 是自己用 Python 训练、部署模型的，和「不建模型」正好相反；Marketplace 是拿别人共享的数据和应用；Streamlit 是做网页的。

</details>

**S3-7**　`1.6`　ML Functions 有哪四个？场景：要找出是哪个部门造成了最近的收入下滑，用哪个？

<details><summary>答案</summary>

- **Forecasting**：预测时间序列的未来值
- **Anomaly Detection**：标出异常值
- **Classification**：把行分到两个或多个类别
- **Top Insights**：找出对某个指标有意外影响的维度和值
- 本题 → ML Functions（**Top Insights**）〔[Q14](题库.md#q14) ❌〕
- 训练出的模型实例会产生存储费用

**干扰项为什么错**：Snowpark 是写代码的库，分析逻辑要自己写；AI_EXTRACT 是从文档里提取字段的；Snowpipe 是加载数据的。

</details>

**S3-8**　`1.6`　空表卡：Cortex Analyst、Cortex Search、AI_PARSE_DOCUMENT

| | 处理什么数据 | 做什么 |
|---|---|---|
| Cortex Analyst | ? | ? |
| Cortex Search | ? | ? |
| AI_PARSE_DOCUMENT | ? | ? |

<details><summary>答案</summary>

| | 处理什么数据 | 做什么 |
|---|---|---|
| Cortex Analyst | **结构化**数据（表） | 把自然语言问题转成 SQL，在你自己的 warehouse 上跑出答案；以 REST API 提供；靠 semantic view（语义模型）理解表 |
| Cortex Search | **非结构化**文本 | 低延迟的「模糊」搜索：向量搜索 + 关键词搜索 + 语义重排；常用于 RAG |
| AI_PARSE_DOCUMENT | 文档（PDF 等） | 解析文档，提取文字，保留版面 |

场景「客户和套餐存在表里，业务人员想问『这个月哪个套餐流失的客户最多』，马上要答案、不写 SQL」→ **Cortex Analyst**〔[Q101](题库.md#q101) ❌〕。Cortex Fine-tuning 是微调模型，不在考试大纲里。

</details>

---

## JP 日语版考试：术语陷阱

> 日文 → 是什么。依据 Snowflake 日文文档（2026-12-10 核对）。完整对照见 [读题法](COF-C03_读题法.md) 第五节。

### 表和对象

**JP-01**　「仮テーブル」「一時テーブル」「永続テーブル」各是哪种表？各有没有 Fail-safe？

<details><summary>答案</summary>

| 日文 | 表 | Fail-safe | 存在多久 |
|---|---|---|---|
| **仮テーブル** | **Temporary** | 无 | 会话结束就删 |
| **一時テーブル** | **Transient** | 无 | 到删除为止 |
| 永続テーブル | Permanent | 7 天 | 到删除为止 |

和中文「临时表」的直觉相反：「一時」不是 temporary。

</details>

**JP-02**　「複製」「クローン」「リスト」各指什么？

<details><summary>答案</summary>

- 複製 = **Replication**（複製グループ = replication group）。不是克隆，也不是 COPY
- クローン = zero-copy clone（ゼロコピークローン）
- リスト = **Listing**（プライベートリスト = private listing），不是「列表」

</details>

**JP-03**　「所有者権限」「呼び出し元権限」是什么？

<details><summary>答案</summary>

存储过程的 owner's rights（默认）和 caller's rights（EXECUTE AS CALLER）。文档里也写成 所有者の権利、呼び出し側の権利。

</details>

### 仓库和性能

**JP-04**　日文题里出现「クラスタリング」，怎么判断是仓库集群还是数据聚类？

<details><summary>答案</summary>

日文文档在多集群仓库页面也用「クラスタリング」指仓库集群（例：最大クラスタリング数）。看一起出现的词：

- ウェアハウス、スケーリングポリシー、同時実行性、キューイング → **仓库集群**（multi-cluster，scale out）
- クラスタリングキー、マイクロパーティション、プルーニング、自動クラスタリング → **数据聚类**

</details>

**JP-05**　「標準」「エコノミー」「最大化」「自動スケール」各是什么？「標準」还可能指什么？

<details><summary>答案</summary>

- 標準（デフォルト）= Standard 扩展策略；エコノミー = Economy 扩展策略
- 最大化 = Maximized 模式；自動スケール = Auto-scale 模式
- 「標準」还可能指 Standard 版（版本功能表的列头），或普通的单集群仓库（標準ウェアハウス），看上下文

</details>

**JP-06**　「自動中断」「自動サスペンド」「自動一時停止」「自動再開」是什么？Resource monitor 的「通知と一時停止」和「通知と即時一時停止」差在哪？

<details><summary>答案</summary>

- 前三个都是 **auto-suspend**（文档三种写法都有）；自動再開 = auto-resume
- 通知と一時停止 = SUSPEND（等正在跑的查询跑完再挂起）；通知と即時一時停止 = SUSPEND_IMMEDIATE（马上取消正在跑的查询）

</details>

**JP-07**　「スピル（流出）」「『爆発』結合」「非効率なプルーニング」「キューイング」「同時実行性」各是什么？

<details><summary>答案</summary>

spilling、exploding joins、inefficient pruning、queuing、concurrency。Query Profile 界面上的 Bytes spilled to local / remote storage 保留英文。

</details>

### 加载和管道

**JP-08**　「ファイルロードメタデータ」和「ロード履歴」是同一个东西吗？「未消費の変更記録」「古くなる／陳腐化」「変更追跡」呢？

<details><summary>答案</summary>

- ファイルロードメタデータ = load metadata（64 天，防止同一个文件重复加载）；ロード履歴 = load history，是另一个东西
- 未消費の変更記録 = stream 里还没消费的变更记录
- 古くなる／陳腐化 = stream 变 stale
- 変更追跡 = change tracking（和 変更データキャプチャ CDC 是两个概念）

</details>

**JP-09**　「半構造化」「非構造化」「ターゲットラグ」「ターゲット補完間隔」各是什么？

<details><summary>答案</summary>

- 半構造化 = semi-structured（JSON 等）；非構造化 = unstructured（图片、PDF 等），字形很像
- ターゲットラグ = Dynamic Table 的 TARGET_LAG
- ターゲット補完間隔 = serverless task 的参数，不是 Dynamic Table 的

</details>

### 安全和成本

**JP-10**　「暗号化キーのローテーション」「定期的なキー更新」「キーペアローテーション」各是什么？

<details><summary>答案</summary>

- 暗号化キーのローテーション = Snowflake 管理的 key rotation
- 定期的なキー更新 = periodic rekeying（要 Enterprise）
- キーペアローテーション = 用户 key-pair 认证的密钥轮换，是另一个功能

</details>

**JP-11**　「予算」「クレジットクォータ」「ネットワークポリシー」「ネットワークルール」各是什么？

<details><summary>答案</summary>

- 予算 = Budgets；クレジットクォータ = Resource monitor 的 credit 配额
- ネットワークポリシー = network policy（套用到账号、用户、security integration 上）；ネットワークルール = network rule（只是把 IP 等网络标识归成一组，要放进 policy 才生效）

</details>
