# COF-C03 背诵卡

> **怎么用**：先在心里答（或写下来），再点开「答案」。答错或犹豫，就在卡号后面加 🔴（或者告诉 Claude 卡号）。每次先翻 🔴 的。
> **网页版**：用浏览器打开 `COF-C03_背诵卡.html`，一次一张（空格看答案，1 记住了，2 没记住）。网页里标的 🔴 只存在这个浏览器里，换浏览器就看不到；点「复制 🔴 卡号」可以发给 Claude。本文件改了之后，由 Claude 重新生成网页。
> 卡号后面的 `4.3` 是考试大纲的 objective 编号。按 domain 复习时，在本文件里搜「`2.」就能找到 D2 的全部卡。
> 只放要背的：数字、版本、默认值、易混点、看场景选功能。原理和流程看 [学习清单](COF-C03_学习清单.md)、[S_5_串成一条线](S_5_串成一条线.md) 和 [S_6_串成一条线](S_6_串成一条线.md)。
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

**S6-03** 🔴　`4.3`　场景：一条查询每 8 小时跑一次，数据一直没变；第 30 天加载了新数据，之后这条查询变慢了。为什么？

<details><summary>答案</summary>

每次复用都把 24 小时重新计，所以前 30 天结果一直有效。第 30 天数据变了，缓存的结果作废，只能重新算。让它失效的是**数据变了**，不是 24 小时。〔[Q109](题库.md#q109) ❌❌ 12-17 又选了 24 小时〕

**区分**：24 小时是「一直没人用」时的过期时间，每复用一次重新计。每 8 小时跑一次 < 24 小时，永远续得上 → 只剩「数据变了」能让它作废（第 30 天）。31 天上限还没到，数据就先变了。

**例**：第 0 天加载后第一次跑 5 分钟 → 之后每 8 小时一次，30 秒（复用结果）→ 第 30 天加载新数据 → 结果作废，再跑又是 5 分钟。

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

不要，结果直接从微分区元数据算出来。显示 **Metadata-based Result**。〔[Q89](题库.md#q89) ❌ → 12-17 ✔〕

</details>

**S6-07**　`4.3`　仓库刚从挂起恢复，上面的第一条查询特别慢。为什么？怎么改善？

<details><summary>答案</summary>

挂起时 warehouse cache 被清空，第一条查询得重新从存储读数据。改善：把 AUTO_SUSPEND 调长（取舍：挂起省 credit，不挂起留住缓存）。〔[Q84](题库.md#q84) ❌ → 12-17 ✔、[Q82](题库.md#q82)〕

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

**S6-09** 🔴　`4.1`　查询溢出到远程存储。把仓库改成多集群，有没有用？

<details><summary>答案</summary>

没用。多集群解决的是并发排队，不会给单条查询更多内存。应该加大仓库，或分小批处理。〔[Q70](题库.md#q70) ❌❌ 12-17 又选了加集群〕

**区分**：size = 仓库大小（XS → S → M …），加大 → 每台机器内存更多 → 管溢出；clusters = 多集群仓库的集群数，多开几个同样大小的集群 → 管排队。选项里写 "warehouse clusters" 就是在说集群数。

**例**：一条大 JOIN 在 M 号仓库上溢出到远程存储 → 改成 L，或分批处理。100 个人同时查、在排队 → 多集群从 1 加到 3。

</details>

**S6-10** 🔴　`4.1`　场景：要找出一条慢查询里**哪些操作（operations）**最耗时，用什么？为什么不用 QUERY_HISTORY？

<details><summary>答案</summary>

Query Profile 的 **Most Expensive Nodes**。QUERY_HISTORY 一条查询只有一行，看不到 operator。〔[Q65](题库.md#q65) ❌❌ 12-17 选了 WAREHOUSE_LOAD_HISTORY〕

**区分**：看**一条查询内部**哪一步慢 → Query Profile（operator 树）。QUERY_HISTORY = 每条查询一行（总耗时、扫描量）；WAREHOUSE_LOAD_HISTORY = 仓库忙不忙（在跑的、排队的查询数），不看某条查询内部。SOS 是加速点查的服务，不是分析工具。

**例**：一条查询跑了 10 分钟 → 打开 Query Profile，Most Expensive Nodes 显示一个 Join 占了 80% 的时间 → 问题在这个 Join。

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
- 选 **Search Optimization Service**。基数太高的列不适合直接做 clustering key。〔[Q72](题库.md#q72) ❌❌ 12-17 没答出〕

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

MV。普通视图只存一条 SELECT，每次查询都重新算，不会变快。〔[Q76](题库.md#q76) ❌ → 12-17 ✔〕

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

⚠️ 元数据描述 Storage 里的数据，但归 **Cloud Services** 管。〔[Q2](题库.md#q2) ❌ → 12-17 ✔、[Q13](题库.md#q13) ❌❌〕

**区分**：Compute 层的特征都离不开「仓库」：随时调大小、自动挂起 / 恢复、按秒计费（每次启动最少 60 秒）。认证、元数据、查询优化不用仓库 → Cloud Services。「存储和集群数绑定」违反存算分离，一定错。

**例**：[Q13](题库.md#q13) 的五个说法：随时调仓库大小 ✔、自动启停 ✔；按小时计费 ✘（按秒）；每天 10% 免费 ✘（那是 Cloud Services 的计费规则）；存储和集群数绑定 ✘。

</details>

**S2-02**　`1.1`　Snowflake 是 shared-disk 还是 shared-nothing 架构？

<details><summary>答案</summary>

两者混合（hybrid）：数据集中存放，所有计算节点都能读（shared-disk）；查询由 MPP 计算集群执行，每个节点在本地存一部分数据（shared-nothing）。

</details>

**S2-03** 🔴　`1.1`　Snowflake 跑在哪些云平台上？用户要不要自己管硬件和软件的安装、升级？

<details><summary>答案</summary>

AWS、Azure、GCP。不用：没有硬件要选、装、配置、管理，几乎没有软件要装，维护和升级都由 Snowflake 做。Snowflake 完全跑在云基础设施上，不能跑在私有云基础设施上（on-premises 或 hosted）。

</details>

**S2-04** 🔴　`1.5`　存在云存储里、切分表数据的文件叫什么？多大？用户能不能自己定义？数据修改时怎么处理？INSERT 会不会锁已有的？

<details><summary>答案</summary>

叫**微分区（micro-partitions）**〔🧪S9 Q1 跳过〕。50～500 MB（未压缩）〔🧪S9 Q2 跳过〕，列式存储（columnar storage）。自动划分，用户不能定义、不能改大小。数据修改时不改原来的微分区，而是写新的、把旧的标成删除，只动受影响的那几个；旧的留给 Time Travel 和 Fail-safe（课程叫 immutable，只换不改）。

- INSERT / COPY 只**加新的**微分区，**不锁**已有的（"Most INSERT and COPY statements write only new partitions"），能和别的 INSERT / COPY 并行〔🧪S9 Q4 ❌〕
- 元数据（每个微分区的 min / max）在 **Cloud Services 层**〔🧪S9 Q3 ✔〕

**区分**：INSERT / COPY = 只**加**新微分区 → 不锁旧的；UPDATE / DELETE / MERGE = **重写**已有的微分区 → 加锁，一般不能互相并行。50～500 MB 是**未压缩**的大小，存储费按**压缩后**算。

**例**：两个 ETL 同时往 sales 表 INSERT 当天的数据 → 各写各的新微分区，互不等待；同时有人 UPDATE 去年的行 → 要重写那几个旧微分区，另一个 UPDATE 就得排队。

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

**S2-07** 🔴　`1.3`　下面这些对象，哪些属于 Account 级，哪些属于 Database 级，哪些属于 Schema 级？
user、role、warehouse、database、share、resource monitor、network policy、schema、database role、table、view、stage、file format、sequence、UDF、stored procedure、pipe、stream、task

<details><summary>答案</summary>

- **Account 级**：user、role、warehouse、database、share、resource monitor、network policy（还有 integration、application）
- **Database 级**（直接在库里，不在 schema 里）：只有 **schema** 和 **database role**
- **Schema 级**：table、view、stage、file format、sequence、UDF、stored procedure、pipe、stream、task（还有 ML model）

判断法：名字要写成 `db.schema.对象` 的，是 Schema 级，都是「放在某个数据库里的数据，或处理这些数据的东西」。只写名字、跨所有数据库通用的，是 Account 级：人（user、role）、算力（warehouse）、钱（resource monitor）、门（network policy）、对外（share、integration），再加装数据的柜子（database）。

**区分**：数名字有几段。1 段（`my_share`）= Account 级；2 段（`db.my_schema`、`db.my_db_role`）= Database 级；3 段（`db.schema.my_table`）= Schema 级。Share 要同时指向多个库、发给别的账号，所以是 1 段（Account 级），跟 role 一样是「装权限的容器」。〔Q98 变体 V1、V4 ❌（12-22）〕

**例**：`GRANT USAGE ON DATABASE sales TO SHARE my_share` —— share 名没有库名前缀；`GRANT DATABASE ROLE sales.analyst TO SHARE my_share` —— database role 带库名前缀。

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

数据在外部 stage 里，Snowflake 只存元数据；只读；建 **insert-only** stream。〔[Q6](题库.md#q6) ❌❌、[Q56](题库.md#q56) ❌ → 12-17 蒙对〕

**区分**：外部表的数据一直在外部存储，Snowflake 只存元数据（文件在哪、有哪些列）。没有「内部 transient table / directory table」替它存数据；directory table 是 stage 上的文件清单，和外部表是两回事。

**例**：S3 上的 sales/*.parquet 建成外部表 → 每次查询都去 S3 读文件。外部只会多出新文件，Snowflake 看不到文件被改 → 只能记新增的行 → insert-only stream。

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

**S2-21** 🔴　`1.3`　UDF、UDTF、UDAF 有什么区别？SQL UDF 能引用哪些对象？

<details><summary>答案</summary>

- UDF（标量）：每行返回一个值
- UDTF（表函数）：每行返回一个表格结果，在 FROM 里用 `TABLE(...)` 调用
- UDAF（聚合）：对多行做计算，只有 Python 支持
- SQL UDF 能引用：表、视图、其他函数〔[Q67](题库.md#q67) ❌❌〕

**区分**：题库按文档原词出题。文档写的是 "such as a table, view, or other function"，所以选 View；Stream、外部表、MV 文档没提，别选。

**例**：一个 SQL UDF 返回某个视图里的订单总数 → 引用的是视图。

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

**S2-24** 🔴　`3.2`　Stream 什么时候会失效（stale）？保留期最多自动延长几天？源表改名会不会失效？用 CREATE OR REPLACE 重建源表呢？

<details><summary>答案</summary>

stream 的 offset 超出源表的数据保留期就失效。源表保留期不到 14 天时会自动延长，默认最多延长到 **14 天**（`MAX_DATA_EXTENSION_TIME_IN_DAYS`）。改名**不会**失效；重建源表**会**失效。一张表可以建多个 stream。stage 本身不能建 stream，只能跟踪它的 directory table。〔[Q55](题库.md#q55) ❌❌〕

**区分**：一张表可以建多个 stream；改名不失效；stage 本身不能建 stream，只能建在它的 directory table 上（"external stages" 是坑）；表被删或被 CREATE OR REPLACE 重建 → 书签所在的那张表没了 → 失效（题库答案）。

**例**：把 orders 改名为 orders_v2 → stream 照常用；CREATE OR REPLACE TABLE orders → stream 失效。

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

**S2-26** 🔴　`3.2`　场景各选什么？① 只处理变化的行，每 20 分钟自动跑，不用人工；② 从两张表汇总数据，不想自己管依赖和调度

<details><summary>答案</summary>

① Stream + 定时 Task〔[Q60](题库.md#q60)〕；② Dynamic Table〔[Q112](题库.md#q112) ❌❌〕

**区分**：Transient 是「表的类型」（没有 Fail-safe，省存储），只是普通的存储表，数据要自己写进去，不会自动更新，也不管依赖；Dynamic Table 是「写一条查询，Snowflake 自动刷新、自动管依赖」。MV 只能用一张表；stream 只是书签，不是结果表。题眼「不用手动跟踪依赖」→ Dynamic Table。

**例**：订单表 JOIN 客户表做每小时的销售汇总 → 建一个 Dynamic Table，target lag 设 1 小时，两张表变了它自己跟着刷新。

</details>

**S2-27**　`3.2`　Dynamic Table：TARGET_LAG 最小多少？设成 DOWNSTREAM 是什么意思？REFRESH_MODE 有哪三种？

<details><summary>答案</summary>

- TARGET_LAG 最小 **60 秒**
- DOWNSTREAM：自己不定时，等依赖它的下游 DT 刷新时才跟着刷新
- AUTO（默认，建表时选定一次就固定）/ INCREMENTAL / FULL
- 现在文档里还有 ADAPTIVE、CUSTOM_INCREMENTAL，AUTO 也改成选 ADAPTIVE 或 FULL。这些 2026-07 才 GA，不考，按上面三种记

</details>

**S2-28** 🔴　`3.2`　Dynamic Table 设了增量刷新，却只能全量刷新。可能是查询里用了什么？

<details><summary>答案</summary>

不支持增量的写法：LATERAL JOIN（LATERAL FLATTEN 可以）、EXCEPT / INTERSECT / MINUS；UDTF 只能放在 lateral join 里，而且一律全量刷新。DISTINCT、GROUP BY、UNION ALL 都支持增量。〔[Q62](题库.md#q62) ❌❌〕

**区分**：判断方法（我的推理，不是文档原话）：上游一行变了，Snowflake 能不能算出哪几行结果跟着变。DISTINCT、GROUP BY、UNION ALL 算得出 → 增量；普通 LATERAL JOIN 要对左表每一行重跑右边的子查询，算不出 → 全量。

**例**：UNION ALL = 两张表上下拼在一起，上游多一行，结果就多一行，最好算。

</details>

### 工具与连接（1.2、3.3）

**S2-29** 🔴　`1.2`　SnowSQL 和 Snowflake CLI 各主要用来做什么？

<details><summary>答案</summary>

- SnowSQL：legacy 命令行客户端，跑 SQL 查询和所有 DDL / DML，包括**加载和卸载数据**〔[Q9](题库.md#q9) ❌❌〕
- Snowflake CLI（`snow`）：新一代开发者工具，用来**创建、管理、更新应用**（Streamlit、Native Apps、Snowpark 等）；能装在 Linux / macOS / Windows〔[Q1](题库.md#q1) 蒙〕

**区分**：SnowSQL = 老的命令行客户端，题眼是**加载和卸载数据**；Snowflake CLI = 新的，管理应用（Native Apps、Streamlit、Snowpark）。做看板、看监控不是命令行工具的事 → Snowsight。

**例**：本地有个 sales.csv 要放进表 → 在 SnowSQL 里 PUT 到 stage，再 COPY INTO 表。

</details>

**S2-30**　`1.2`　Snowflake CLI 的连接配置优先级（从高到低）？VS Code 扩展的连接配置写在哪个文件？

<details><summary>答案</summary>

文档的顺序：

1. 命令行参数（`--role`）
2. 指定连接的环境变量（`SNOWFLAKE_CONNECTIONS_<连接名>_ROLE`）
3. `config.toml` / `connections.toml` 里定义的连接
4. 通用环境变量（`SNOWFLAKE_ROLE`）

⚠️ [Q17](题库.md#q17) 的答案说「SNOWFLAKE_ROLE 优先于 config.toml」，和文档相反；那道题记住这个答案：返回 SYSADMIN，是因为环境变量 SNOWFLAKE_ROLE 盖过了 config.toml 里的 role，另外三个说法明显不对。〔Q17 ❌ → 12-17 蒙对〕

VS Code 扩展：`connections.toml`〔[Q107](题库.md#q107) ❌ → 12-17 在 connections.toml 和 connections.config 之间犹豫，算蒙对；connections.config 这个文件不存在〕。

</details>

**S2-31** 🔴　`1.2`　Snowflake CLI 的三种变量模板语法，各怎么写？默认启用吗？

<details><summary>答案</summary>

| 语法 | 写法 | 默认 |
|---|---|---|
| STANDARD | `<% var %>` | 启用（官方推荐） |
| LEGACY | `&var` / `&{ var }` | 启用（沿用 SnowSQL，已弃用） |
| JINJA | `{{ var }}` | 不启用，要加 `--enable-templating JINJA` |

〔[Q3](题库.md#q3) ⚠️ ❌❌ 12-17 没答出〕

**区分**：STANDARD / LEGACY / JINJA 是「语法」；NONE（全关）和 ALL（全开）是「开关」，不是语法，先排除。题库答案是 LEGACY + JINJA ⚠️（有争议），按题库记。

**例**：SQL 文件里写 `USE DATABASE <% db %>;`，执行时传 `-D "db=dev"` → 跑之前替换成 dev。

</details>

**S2-32**　`3.3`　Snowflake 有哪些驱动？Snowpark 支持哪些语言？用 Python 连 Snowflake 有哪两种选择？

<details><summary>答案</summary>

- 驱动：JDBC、ODBC、Python（Snowflake Connector for Python）、Node.js、Go、.NET、PHP；另有 Kafka、Spark connector
- Snowpark：Python、Java、Scala〔[Q15](题库.md#q15)〕
- Python：Snowpark API、Streamlit in Snowflake〔[Q21](题库.md#q21)〕

</details>

**S2-33** 🔴　`3.3`　Git 集成要建哪几个对象？

<details><summary>答案</summary>

- **API integration**：一定要建
- **Secret**（存用户名和 token）：用 token 访问私有仓库时要建；用 OAuth 或公开仓库就不用
- Git repository 对象（`CREATE GIT REPOSITORY`）：要把仓库克隆进 Snowflake 时才建；文档更推荐直接用 Git workspace
- 没有 security integration〔[Q44](题库.md#q44) ⚠️ ❌❌ 用 token：按文档记 secret + API integration〕
- 也不用 storage integration：那是外部 stage 连云存储（S3 / GCS / Azure）用的，和 Git 无关

**区分**：API integration = 通往 Git 服务的门；secret = 放 token 的保险箱。题干有 token 就一定有 secret。Security integration 管 SSO / OAuth / SCIM；storage integration 管云存储。

**例**：用 GitHub 的个人访问令牌连私有仓库 → token 放进 secret，API integration 里允许用这个 secret。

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

① Budgets〔[Q37](题库.md#q37)〕；② Budget。Snowpipe 是 serverless，resource monitor 管不了〔[Q38](题库.md#q38) ❌ → 12-17 蒙对〕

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

- **Java、Python、Scala**〔[Q15](题库.md#q15) ❌ → 12-21 ✔〕
- 计算全在 Snowflake 里完成，不用另建集群
- 惰性执行：DataFrame 写好不马上跑，调用 `collect()` 这类 action 时才把 SQL 发给 Snowflake

**干扰项为什么错**：SQL Scripting（文档叫 Snowflake Scripting）是在 SQL 里写变量、循环、分支的过程式 SQL，不是 Snowpark 的语言；Snowpark Container Services 是跑容器的服务，名字带 Snowpark，但不是写 Snowpark 代码用的语言；Streamlit 是做网页应用的。

</details>

**S3-3** 🔴　`1.6`　哪两个界面 / 服务能让用户用 Python 连 Snowflake？为什么 Snowflake CLI、Snowsight 不算？

<details><summary>答案</summary>

- **Snowpark API**（Python 版）和 **Streamlit in Snowflake**（应用本身就用 Python 写）〔[Q21](题库.md#q21) ❌❌ 12-21 选了 Snowsight〕
- Snowflake CLI 是命令行工具，在终端里敲 `snow` 命令，题库不算「用 Python 连」
- Snowsight 是网页界面；AI_EXTRACT 是从文档里提取字段的 AI 函数

实际工作中还有 Snowflake Connector for Python（S2-29 讲的 driver），这题的选项里没有它。

**区分**：看选项本身是不是**用 Python 写的东西**。Snowpark API 是 Python 库，Streamlit 应用就是一段 Python 代码 → 算；Snowsight 是浏览器里的网页界面，你在里面点、写 SQL → 不算；CLI 是终端命令 → 不算。

**例**：Python 脚本里 `from snowflake.snowpark import Session` 建一个 session，就连上了 Snowflake（Snowpark）；Streamlit 应用里 `get_active_session()` 拿到 session（Streamlit in Snowflake）。打开 snowsight 网页登录 ≠ 用 Python 连。

</details>

### Notebooks 和 Streamlit（1.6）

**S3-4**　`1.6`　Snowflake Notebooks 是什么？有哪几种单元格？SQL 和 Snowpark 查询在哪里跑？

<details><summary>答案</summary>

Snowsight 里的单元格式开发界面。单元格有 **SQL、Python、Markdown** 三种。SQL 和 Snowpark 查询始终在 **warehouse** 上跑。

</details>

**S3-5**　`1.6`　场景：要做一个给 ML / 数据科学用的网页应用，并分享给别人。选什么？它的计算和权限怎么管？

<details><summary>答案</summary>

- **Streamlit in Snowflake**〔[Q11](题库.md#q11) ❌ → 12-21 蒙对〕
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

**S3-7** 🔴　`1.6`　ML Functions 有哪四个？场景：要找出是哪个部门造成了最近的收入下滑，用哪个？

<details><summary>答案</summary>

- **Forecasting**：预测时间序列的未来值
- **Anomaly Detection**：标出异常值
- **Classification**：把行分到两个或多个类别
- **Top Insights**：找出对某个指标有意外影响的维度和值
- 本题 → ML Functions（**Top Insights**）〔[Q14](题库.md#q14) ❌❌ 12-21 选了 Snowpark〕
- 训练出的模型实例会产生存储费用

**干扰项为什么错**：Snowpark 是写代码的库，分析逻辑要自己写；AI_EXTRACT 是从文档里提取字段的；Snowpipe 是加载数据的。

**区分**：Snowpark = 工具（你自己写分析代码）；ML Functions = 现成的答案（调一个函数，它替你找）。题干问「找出 / 预测 / 标出」某个结果、又没说要自己写代码 → ML Functions；「是什么让指标变了」→ Top Insights。

**例**：收入表有 部门、地区、产品 三个维度。调 Top Insights，指标选收入，它直接报告「部门 = 营业二部 这个月贡献了 -30%」。换成 Snowpark，你得自己写 group by、比上月、排序。

</details>

**S3-8** 🔴　`1.6`　空表卡：Cortex Analyst、Cortex Search、AI_PARSE_DOCUMENT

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

场景「客户和套餐存在表里，业务人员想问『这个月哪个套餐流失的客户最多』，马上要答案、不写 SQL」→ **Cortex Analyst**〔[Q101](题库.md#q101) ❌❌ 12-21 选了 Cortex Search〕。Cortex Fine-tuning 是微调模型，不在考试大纲里。

**区分**：问题要**算数**（最多、多少、平均、排名）→ 数据在表里 → 得写 SQL → Cortex Analyst 替你写。问题要**找内容**（哪段话、哪份文件提到了…）→ 数据是文本 → Cortex Search，返回相关段落，不算数。

**例**：「这个月哪个套餐流失的客户最多？」→ Analyst 生成 `SELECT plan, COUNT(*) … GROUP BY plan ORDER BY 2 DESC` 在你的 warehouse 上跑。「退款政策里怎么写退订的？」（一万份 PDF）→ Search 返回最相关的几段原文。

</details>

---

## S4 账号安全与数据治理（38～58 讲）

> 覆盖大纲 2.1（RBAC、DAC、对象层级、系统角色、副角色、database role、network policy、认证）、2.2（masking、row access、column-level security、tag、加密密钥、alert、notification、data lineage）、2.3 的 ACCOUNT_USAGE。Resource monitor 在 S5 卡；Trust Center、Privacy policies、Logging and tracing 课程没讲，在最后的 D2 补充组（学习清单 S4 部分有短笔记）。出处里的 🧪S4 Qn = Udemy S4 小测试做错或没把握的题。整理版见 [S4_必背清单](S4_必背清单.md)。

### 访问控制（2.1）

**S4-01**　`2.1`　Snowflake 的访问控制是哪两种模型的组合？各是什么意思？有没有「超级用户」？

<details><summary>答案</summary>

- **RBAC**（Role-Based Access Control）：权限授给角色，角色授给用户
- **DAC**（Discretionary Access Control）：每个对象有一个 owner，owner 可以把这个对象的访问权授给别人〔🧪S4 Q1 错/没把握〕
- 没有超级用户：任何访问都要有对应的权限，默认拒绝
- 对象层级（securable object hierarchy）：账号 → 数据库 → schema → 表、视图、stage 等

**干扰项为什么错**：MAC（Mandatory Access Control）是存在的模型，但 Snowflake 不用；CAC、IAC 是编出来的名字。

</details>

**S4-02** 🔴　`2.1`　空表卡：系统角色（system-defined roles）各管什么

| 角色 | 管什么 |
|---|---|
| ACCOUNTADMIN | ? |
| SECURITYADMIN | ? |
| USERADMIN | ? |
| SYSADMIN | ? |
| PUBLIC | ? |
| ORGADMIN | ? |

自定义角色（custom roles）应该授给哪个系统角色？

<details><summary>答案</summary>

| 角色 | 管什么 |
|---|---|
| ACCOUNTADMIN | 账号最高角色，包含 SYSADMIN 和 SECURITYADMIN；只授给少数人 |
| SECURITYADMIN | 全局管授权，有 **MANAGE GRANTS**；继承 USERADMIN |
| USERADMIN | 建用户和角色（CREATE USER、CREATE ROLE） |
| SYSADMIN | 建仓库、数据库等对象，管理仓库〔[Q33](题库.md#q33) ❌❌ 12-21 选了「授权」〕 |
| PUBLIC | 自动授给每个用户和每个角色 |
| ORGADMIN | 组织层面的操作 |

- 自定义角色要授给 **SYSADMIN**，否则 SYSADMIN 管不到这些角色拥有的对象〔🧪S4 Q2 错/没把握〕

**区分**：SYSADMIN 管**东西**（仓库、数据库）；SECURITYADMIN 管**授权**（MANAGE GRANTS）；USERADMIN 管**人和角色**；ACCOUNTADMIN 管**钱**（账单、用量）。SYSADMIN 只能给**自己拥有**的对象授权，一般意义上的「授权」不是它的事。

**例**：「把仓库从 S 调成 M、挂起它」→ SYSADMIN；「把 SELECT 授给 ANALYST 角色」→ SECURITYADMIN；「给新同事建用户」→ USERADMIN；「看这个月花了多少 credit」→ ACCOUNTADMIN。

</details>

**S4-03** 🔴　`2.1`　`GRANT ROLE X TO ROLE Y` 之后，谁拥有谁的权限？`CURRENT_ROLE()` 和 `IS_ROLE_IN_SESSION()` 有什么不同？

<details><summary>答案</summary>

- **Y 是上层**，拥有 X 的全部权限；X 拿不到 Y 的权限。权限沿层级**从下往上**继承
- `CURRENT_ROLE()`：只返回当前**主角色**的名字，不看继承
- `IS_ROLE_IN_SESSION()`：看主角色、副角色和它们继承来的角色〔[Q35](题库.md#q35) ❌ → 12-21 ✔〕

**区分**：CURRENT_ROLE 问「你现在顶着哪个名字」；IS_ROLE_IN_SESSION 问「你手里有没有这个角色（包括继承来的）」。

**例**：HR_MGR 授给了 DEVELOPER，主角色是 DEVELOPER。`CURRENT_ROLE() IN ('HR_MGR')` → 不成立；`IS_ROLE_IN_SESSION('HR_MGR')` → 成立〔[Q105](题库.md#q105) ❌ → 12-21 ✔〕。

</details>

**S4-04** 🔴　`2.1`　主角色（primary role）和副角色（secondary roles）：一次会话各能有几个？建对象时看哪个？副角色解决什么问题？

<details><summary>答案</summary>

- 1 个主角色 + 多个副角色
- **CREATE 对象只看主角色**，新对象的 owner 是主角色；其他操作，任何一个活动角色有权限就行
- 解决：不用频繁切换角色，就能同时用多个角色的权限〔[Q28](题库.md#q28) ❌ → 12-21 ✔〕
- `USE SECONDARY ROLES ALL`：每条语句都重新计算，之后新授予的角色也自动生效

**区分**：副角色是会话里**叠加**几个角色；把角色授给另一个角色是**改层级**。

</details>

**S4-05**　`2.1`　空表卡：谁能给对象授权

| 角色 | 普通 schema | Managed access schema |
|---|---|---|
| Object owner | ? | ? |
| Schema owner | ? | ? |
| 有 MANAGE GRANTS 的角色 | ? | ? |
| SYSADMIN | ? | ? |

<details><summary>答案</summary>

| 角色 | 普通 schema | Managed access schema |
|---|---|---|
| Object owner | **能** | 不能 |
| Schema owner | 不能 | **能** |
| 有 MANAGE GRANTS 的角色 | 能 | 能 |
| SYSADMIN | 不能 | 不能 |

- Managed access schema 把授权权限**收归 schema owner**：对象 owner 失去授权能力〔[Q30](题库.md#q30)〕
- MANAGE GRANTS 能授权，但**不能建对象**（建对象还要 CREATE 权限）

</details>

**S4-06** 🔴　`2.1`　Future grants 授给谁？schema 级和 database 级同时存在，听哪个？`GRANT … ON ALL TABLES` 有什么不同？

<details><summary>答案</summary>

- 授给**需要访问的角色**，例如 `GRANT SELECT ON FUTURE TABLES IN SCHEMA s TO ROLE ETL_ROLE`〔[Q39](题库.md#q39) ❌ → 12-21 ✔〕
- 同时存在时 **schema 级优先**，database 级被忽略
- `ON ALL TABLES` 只管**已有**的表；`ON FUTURE TABLES` 只管**以后新建**的表

**例**：DEVELOPER_ROLE 每天新建表，ETL_ROLE 总读不了 → 在 schema 上给 ETL_ROLE 加 future grant，以后新建的表自动能读。

</details>

**S4-07**　`2.1`　Database role 和账号角色（account role）有什么不同？能不能在会话里直接用？

<details><summary>答案</summary>

- Database role 只在**一个数据库**里有效；账号角色全账号有效
- Database role **不能直接在会话里激活**，要先授给账号角色
- 账号角色不能授给 database role
- 常用于 Secure Data Sharing：把 database role 授给 share，按角色分配共享对象

</details>

### 认证和网络（2.1）

**S4-08** 🔴　`2.1`　空表卡：谁用什么方式认证

| 谁 | 用什么 | 要点 |
|---|---|---|
| 真人，用密码登录 | ? | 第二因子有哪几种？ |
| 真人，公司统一登录 | ? | 用什么协议？ |
| 服务账号、脚本 | ? | 为什么不用 MFA？ |
| 应用 | ? | 有哪两种？ |

<details><summary>答案</summary>

| 谁 | 用什么 | 要点 |
|---|---|---|
| 真人，用密码登录 | 密码 + **MFA** | 第二因子：**Passkey、Authenticator App（TOTP）、Duo**〔[Q32](题库.md#q32)〕；没有邮件验证码、安全问题 |
| 真人，公司统一登录 | **SSO**（federated authentication） | **SAML 2.0**；外部 IdP 做认证，Snowflake 是服务提供方（SP） |
| 服务账号、脚本 | **Key-pair** | 服务账号不能用 MFA，所以用 key-pair〔[Q108](题库.md#q108) ❌ → 12-21 蒙对，说不出原因〕 |
| 应用 | **OAuth** | Snowflake OAuth（要浏览器）/ External OAuth（程序化客户端） |

**为什么脚本用 key-pair**：脚本旁边没有人，MFA 每次都要真人按确认或输验证码，做不到；`TYPE = SERVICE` 的服务用户本来就不能用密码登录，Snowflake 也在停用只靠密码的单因素登录。Key-pair 用私钥证明身份，不需要人。

</details>

**S4-09**　`2.1`　Key-pair authentication：RSA 最少多少位？为什么建议把私钥加密？怎么换密钥不中断连接？

<details><summary>答案</summary>

- 最少 **2048 位** RSA；公钥存在用户上
- 私钥加密：私钥文件被人拿到，没有口令也不能直接冒用〔[Q106](题库.md#q106)〕；口令只保护本地私钥，不发给 Snowflake
- 换密钥（rotation）：用户上有 `RSA_PUBLIC_KEY` 和 `RSA_PUBLIC_KEY_2` 两个槽位，先设空的那个，客户端换成新私钥后再清掉旧的〔[Q40](题库.md#q40)〕

**区分**：这里的 rotation 是**用户自己**换公钥（两个槽位）；S4-18 的 rotation 是 **Snowflake** 每 30 天自动换加密密钥。

</details>

**S4-10**　`2.1`　Authentication policy 管什么？和 network policy 有什么不同？登录时几种策略按什么顺序检查？`DISABLE_MFA = TRUE` 之后要不要重新注册？

<details><summary>答案</summary>

- Authentication policy 管**怎么认证**：允许的认证方式、客户端类型、是否强制 MFA；可设在账号或用户上，**用户级覆盖账号级**
- Network policy 管**从哪来**（来源 IP 等）
- 检查顺序：**network policy → authentication policy → password policy → session policy**；network policy 拦下，后面都不执行
- `DISABLE_MFA = TRUE`：Udemy 答「要重新注册」〔🧪S4 Q3 错/没把握〕。文档：被 authentication policy 强制 MFA 的用户，MFA 方法被清掉，要重新注册

</details>

**S4-11** 🔴　`2.1`　Network policy：allowed list 和 blocked list 都有同一个地址，听哪个？账号、用户、安全集成上都有 policy，听哪个？Network rule 是什么？支持哪种 IP？

<details><summary>答案</summary>

- **blocked 优先**
- **越具体越优先：安全集成 > 用户 > 账号**；更具体的覆盖更宽的，不是合并
- 管的是**入站**访问（Snowflake 服务和 internal stage）；默认谁都能连，激活后才生效
- Network rule：把 IP、VPC endpoint 等网络标识分组，本身不表示允许或阻止，放进 policy 才生效。控制入站访问 → **network rules + network policies**〔[Q34](题库.md#q34) ❌❌ 12-21 选了 network policies + authentication policies〕
- IP：考试答 **IPv4**〔🧪S4 Q4 错/没把握〕。文档现在也支持 IPv6，但只能用 network rule，限制很多

**区分**：题干说 inbound、从哪里连、IP、private endpoint → **network**（rule + policy）。Authentication policy 管**用什么方式登录**（密码、key-pair、SSO、哪种客户端、要不要 MFA），不看你从哪来（S4-10）。

**例**：「只允许公司 VPN 的 IP 访问 Snowflake 和 internal stage」→ network rule 写 IP 段，network policy 引用它。「禁止密码登录，只许 SSO」→ authentication policy。

</details>

### 数据治理（2.2）

**S4-12**　`2.2`　空表卡：要藏什么 → 用什么

| 要藏什么 | 用什么 |
|---|---|
| 某些**行** | ? |
| 列里的**值**（查询时遮，存的数据不变） | ? |
| 列里的值（加载前就由第三方换掉） | ? |
| 视图的**定义** | ? |
| 不藏，只做标记、找出敏感数据 | ? |
| 带某个标签的列自动遮 | ? |

<details><summary>答案</summary>

| 要藏什么 | 用什么 |
|---|---|
| 某些**行** | **Row access policy**〔[Q27](题库.md#q27)〕 |
| 列里的**值**（查询时遮，存的数据不变） | **Masking policy**（dynamic data masking）〔[Q31](题库.md#q31)〕 |
| 列里的值（加载前就由第三方换掉） | **External tokenization** |
| 视图的**定义** | **Secure view** |
| 不藏，只做标记、找出敏感数据 | **Object tag**〔[Q23](题库.md#q23)〕 |
| 带某个标签的列自动遮 | **Tag-based masking** |

Masking policy、row access policy、tag-based masking 都要 **Enterprise 及以上**；设置 tag 本身各版本都能用。

</details>

**S4-13**　`2.2`　Masking policy 和 row access policy 放在同一张表上，先执行哪个？同一列能不能同时出现在两种策略里？Masking policy 和 external tokenization，哪个支持 Secure Data Sharing？

<details><summary>答案</summary>

- **先执行 row access policy**
- 同一列不能同时出现在两种策略的参数里
- **Masking policy 支持** Secure Data Sharing；external tokenization 不支持
- Masking policy：默认对象 owner **不能**取消策略，也看不到被遮的值（职责分离）

**区分**：Masking policy 遮的是**值**，行还在；row access policy 让整行**看不见**。

</details>

**S4-14**　`2.2`　ACCOUNTADMIN 查一个带下面 masking policy 的 email 列，看到什么？

```
CASE
  WHEN CURRENT_ROLE() IN ('ADMIN') THEN VAL
  WHEN CURRENT_ROLE() IN ('DEVELOPER') THEN 部分遮蔽
  ELSE '**********'
END
```

<details><summary>答案</summary>

**完全遮蔽的值**。ACCOUNTADMIN 既不是 ADMIN 也不是 DEVELOPER，走 ELSE。**ACCOUNTADMIN 不会自动看到明文**〔🧪S4 Q10 错/没把握〕。

**区分**：策略只认 CASE 里写的条件，不认「角色大小」。CURRENT_ROLE 只比较主角色的名字，不看继承（S4-03）。

**例**：要让 ACCOUNTADMIN 也看到明文，就把它写进条件：`CURRENT_ROLE() IN ('ADMIN', 'ACCOUNTADMIN')`，或者改用 `IS_ROLE_IN_SESSION('ADMIN')`，前提是 ADMIN 在它的角色层级里。

</details>

**S4-15**　`2.2`　Row access policy 用谁的权限执行？用户需要映射表的权限吗？它能不能阻止 INSERT？

<details><summary>答案</summary>

- 用**策略 owner 的角色**执行，所以用户**不需要**映射表（mapping table）的权限
- 策略表达式返回 BOOLEAN：TRUE 的行看得到
- 作用于 SELECT，以及 UPDATE、DELETE、MERGE 选中的行；**不阻止 INSERT**〔[Q27](题库.md#q27)〕

</details>

**S4-16**　`2.2`　Secure view 藏起了什么？代价是什么？只有标准视图能设成 secure 吗？共享视图有什么要求？

<details><summary>答案</summary>

- 藏起**视图定义**，只有授权角色（如 owner 角色）能看到；优化器不会把用户的过滤条件提前，防止通过 UDF 等方式看到被过滤的数据
- 代价：**性能可能更慢**
- **标准视图和物化视图都可以设成 secure**〔🧪S4 Q6 错/没把握〕
- Data Sharing 默认只支持 secure view；共享场景要用 `CURRENT_ACCOUNT` 判断，`CURRENT_ROLE` / `CURRENT_USER` 返回 NULL

</details>

**S4-17** 🔴　`2.2`　Tag 和 tag-based masking 有什么不同？一个对象最多几个 tag？表上的 tag 会怎样？直接绑在列上的 masking policy 和 tag 上的，听哪个？

<details><summary>答案</summary>

- **Tag**：键值对，给表、视图、列打标签，再查标签来**找出**敏感数据；本身不遮〔[Q23](题库.md#q23) ❌ → 12-21 蒙对，犹豫要不要加 tag-based masking〕
- **Tag-based masking**：masking policy 绑在 tag 上，带这个 tag 且类型匹配的列**自动遮**
- 一个对象最多 **50** 个 tag；表上的 tag 被所有列继承
- **直接绑在列上的策略优先**
- 「审计敏感数据随时间怎样被访问」题库答 Object tagging（社区意见分歧）〔[Q29](题库.md#q29) ⚠️〕

**区分**：tag 管**元数据**（标记、找）；tag-based masking 管**数据**（真正遮）。题干说「识别、分配、查询」→ tag。

</details>

**S4-18** 🔴　`2.2`　加密密钥：分几层？多久自动 rotation？Rekeying 是什么、要什么版本？Tri-Secret Secure 是什么、要什么版本？

<details><summary>答案</summary>

- 分层密钥 4 层：根密钥 → 账号主密钥 → 表主密钥 → 文件密钥
- **Rotation：30 天**〔🧪S4 Q5 错/没把握〕。新数据用新密钥加密，旧密钥（retired）只用来解密
- **Periodic rekeying：1 年**。退役超过 1 年的密钥，用新密钥把数据重新加密，旧密钥销毁；**Enterprise 及以上**
- **Tri-Secret Secure**：Snowflake 的密钥 + 客户在云 KMS 里管理的密钥，组成复合主密钥；客户撤销自己的密钥就能切断访问；**Business Critical**〔[Q24](题库.md#q24) ❌ → 12-21 蒙对，和 key-pair 拿不准〕
- Key-pair authentication 的 key 是**登录**用的（证明你是谁），和加密数据无关。看到 key 就问：这把钥匙锁的是**数据**还是**登录**？

**区分**：rotation 换**钥匙**，旧数据不动；rekeying 把**旧数据**用新钥匙重新锁一遍。题干有 "every 30 days"、"retired keys only used to decrypt" → rotation；有 "re-encrypt"、"older than one year" → rekeying。

**例**：每个月换一把新锁，新文件放进新锁的箱子，旧钥匙还挂着开旧箱子（rotation）；每年把锁了一年以上的旧箱子换上新锁，旧钥匙扔掉（rekeying）。

</details>

### 监控（2.2、2.3）

**S4-19**　`2.3`　空表卡：ACCOUNT_USAGE 和 Information Schema

| | ACCOUNT_USAGE | Information Schema |
|---|---|---|
| 范围 | ? | ? |
| 延迟 | ? | ? |
| 历史保留 | ? | ? |
| 已删除对象 | ? | ? |

默认哪个系统角色能查 ACCOUNT_USAGE？

<details><summary>答案</summary>

| | ACCOUNT_USAGE | Information Schema |
|---|---|---|
| 范围 | 整个账号（在共享库 SNOWFLAKE 里） | 单个数据库（每个库自带） |
| 延迟 | 有，多数约 2 小时，其余 45 分钟～3 小时 | 无 |
| 历史保留 | **1 年（12 个月）**〔🧪S4 Q7 错/没把握〕 | 7 天～6 个月 |
| 已删除对象 | **包含**〔🧪S4 Q9 错/没把握〕 | 不含 |

- 默认 **ACCOUNTADMIN** 能查〔🧪S4 Q8 错/没把握〕；用 `GRANT IMPORTED PRIVILEGES ON DATABASE SNOWFLAKE` 或 SNOWFLAKE 数据库角色（如 USAGE_VIEWER）下放给别的角色

</details>

**S4-20** 🔴　`2.2`　场景：要改一张表的结构，想先知道哪些用户和报表读过它的哪些列。查什么？为什么不用 SHOW GRANTS？Data Lineage 和它什么关系？

<details><summary>答案</summary>

- **ACCOUNT_USAGE.ACCESS_HISTORY**〔[Q22](题库.md#q22) ❌❌ 12-21 选了 stream〕：每条语句是谁跑的、读了哪些对象和列、写了哪些对象；Enterprise 及以上；保留 1 年
- 列级脉络（column lineage）也看它〔[Q25](题库.md#q25) ❌ → 12-21 蒙对，说不出原因〕：`objects_modified` 记下写入了哪些列、每列的数据来自哪些源列
- SHOW GRANTS 只列出**授权关系**（谁被授了什么权限），说明不了谁真的读过
- Stream 只记录**数据变了哪些行**（INSERT / UPDATE / DELETE），不记录谁读过，也不记录用户；只读的报表、dashboard 它看不到
- **Data Lineage**：在 Snowsight 里用图看上下游和列级脉络（Enterprise 及以上）

**区分**：`direct_objects_accessed` = SQL 里直接写的对象；`base_objects_accessed` = 底层真正的数据来源（比如查视图时，视图下面的表）。ACCESS_HISTORY「读」的一半做影响分析，「写」的一半做列级脉络；stream 管的是**数据变化**，不是**谁访问**。

**例**：`INSERT INTO report(total) SELECT SUM(amount) FROM sales` → ACCESS_HISTORY 记下「某用户读了 sales.amount」（影响分析用）和「report.total ← sales.amount」（列级脉络）。同一张 sales 上的 stream 什么都不记，因为 sales 的数据没变。

</details>

**S4-21**　`2.2`　Alert 和 Notification 各做什么？Alert 建好后马上就跑吗？

<details><summary>答案</summary>

- **Alert**：schema 级对象 = 条件 + 满足时的动作 + 多久检查一次；可以用 serverless（不指定仓库）或指定仓库
- 建好后**默认挂起**，要 `ALTER ALERT … RESUME` 才开始
- **Notification**：只负责发消息（邮件、云厂商队列、Webhook）；邮件用 `SYSTEM$SEND_EMAIL`

**区分**：alert 判断「要不要动作」；notification 只是「把消息送出去」，常被 alert 当动作用。

</details>

### D2 补充：课程没讲的考点（2.1、2.2）

**S4-22**　`2.2`　Trust Center 是做什么的？哪个 scanner package 默认开启、关不掉？结果分哪两种？

<details><summary>答案</summary>

- 评估、监控、降低账号的**安全风险**；用 **scanner**（后台定期检查的进程）扫描账号
- **Security Essentials**：默认开启、关不掉，不收费；CIS Benchmarks、Threat Intelligence 等默认关闭，开了按 serverless 收费
- **Violation**：违规，配置改好之前一直在，附修复说明，按 low～critical 分级；**Detection**：一次性的事件
- 看结果要 SNOWFLAKE.TRUST_CENTER_VIEWER，管 scanner 要 TRUST_CENTER_ADMIN

</details>

**S4-23**　`2.2`　Privacy policy（differential privacy）怎么保护数据？和 aggregation policy、projection policy 有什么不同？

<details><summary>答案</summary>

- **Privacy policy**：挂在表或视图上，用 **differential privacy** 在结果里加**噪声**，并用 **privacy budget** 限制累计的隐私损失，没法反推出某一个人
- **Aggregation policy**：查询必须聚合，每组至少 N 条，太小的组并进 remainder 组
- **Projection policy**：列不能出现在 SELECT 的结果里，但能在 WHERE 里用
- 三种都要 **Enterprise 及以上**

**区分**：privacy policy 改的是**结果的精确度**（加噪声）；aggregation policy 管**能不能看明细**（必须汇总）；projection policy 管**某一列能不能输出**。

</details>

**S4-24**　`2.1`　Logging and tracing：收集什么？存在哪？LOG_LEVEL 几处都设了听哪个？

<details><summary>答案</summary>

- 收集 UDF、存储过程等代码的 **log messages、trace events、metrics**
- 存进 **event table**：默认 **SNOWFLAKE.TELEMETRY.EVENTS**；也能自己建，关联到账号或数据库
- 级别参数：LOG_LEVEL、TRACE_LEVEL、METRIC_LEVEL；几处都设了，用**最详细（most verbose）**的那个
- 费用：serverless

</details>

---

## S5 虚拟仓库（59～69 讲）

> 覆盖大纲 1.4（仓库类型、扩展策略、按场景配置、sizing / scaling / auto-suspend）、2.3（resource monitor、计算 credit）、4.1 的排队和按负载分仓库、4.2 的 QAS。Budget 的细节在 S2-31 的卡。出处里的 🧪S5 Qn = Udemy S5 小测试的错题。含官方样题 3。小测试 48–56 做完再翻这组。为什么这么配，串起来看 [S_5_串成一条线](S_5_串成一条线.md)。

### 仓库基础（1.4、2.3）

**S5-01**　`1.4`　虚拟仓库（virtual warehouse）是什么？节点由谁搭建、维护？

<details><summary>答案</summary>

- 一个或多个计算节点的**命名抽象**（named abstraction for one or more compute nodes），就是计算层
- 节点由 **Snowflake 全托管**，用户不用搭建、维护〔🧪S5 Q1 ❌〕

**干扰项为什么错**：「用户自己搭建和维护的节点集群」错在后半句；仓库不是存储层；把 schema 归在一起的是 database。

</details>

**S5-02**　`2.3`　仓库每大一档，credit 怎么变？按什么计费？每次启动最少按多久算？L 仓库跑 4 小时用多少 credit？

<details><summary>答案</summary>

- 每大一档，每小时 credit **翻倍**：XS 1、S 2、M 4、L 8、XL 16…
- **按秒**计费，每次启动**最少 60 秒**
- L 跑 4 小时：8 × 4 = **32 credit**
- 多集群仓库的总 credit = 每个运行中集群的 credit 加起来

</details>

**S5-03** 🔴　`1.4`　空表卡：仓库属性

| 属性 | 类型 / 默认 | 做什么 |
|---|---|---|
| AUTO_SUSPEND | ? | ? |
| AUTO_RESUME | ? | ? |
| INITIALLY_SUSPENDED | ? | ? |
| STATEMENT_TIMEOUT_IN_SECONDS | ? | ? |

<details><summary>答案</summary>

| 属性 | 类型 / 默认 | 做什么 |
|---|---|---|
| AUTO_SUSPEND | **秒数**，默认 600 | 空闲多少秒后自动暂停；0 或 NULL = 永不暂停（不推荐） |
| AUTO_RESUME | **BOOLEAN**，默认 TRUE | 提交查询时自动启动；FALSE 就要手动 RESUME〔🧪S5 Q4 ❌❌ 12-18 重做又错〕 |
| INITIALLY_SUSPENDED | BOOLEAN，默认 FALSE | 建好后是不是直接处于暂停状态〔🧪S5 Q6 ❌〕 |
| STATEMENT_TIMEOUT_IN_SECONDS | 默认 172800（2 天） | 一条语句最长跑多久，超时取消 |

**区分**：三个名字都像「开关」：AUTO_SUSPEND 管**空闲后什么时候停**（数字）；AUTO_RESUME 管**来了查询要不要自己启动**（TRUE/FALSE）；INITIALLY_SUSPENDED 只管**刚建好那一刻**是开着还是停着。

**例**：`CREATE WAREHOUSE wh … AUTO_SUSPEND = 300 AUTO_RESUME = TRUE INITIALLY_SUSPENDED = TRUE` → 建好后先停着，不花钱；第一条查询一来自动启动；之后空闲 5 分钟自动暂停。

</details>

**S5-04** 🔴　`1.4`　仓库正在跑查询时调整大小（resize），正在跑的查询会怎样？

<details><summary>答案</summary>

**不受影响**，照原来的资源跑完。新资源就绪后，用于排队中的和之后的查询〔🧪S5 Q7 ❌❌ 12-18 重做又错〔读题〕：没看清问的是**正在执行的**查询〕。

**区分**：题干问的是哪一批？**existing / currently being executed**（正在跑的）→ 不受影响；**queued / new**（排队中的 / 之后的）→ 用新资源。先圈出这个词再看选项。

**干扰项为什么错**：不会中止，不会中止后重跑，也不会挂起等新资源。

</details>

**S5-05**　`1.4`　AUTO_SUSPEND 设得太短有什么坏处？仓库暂停时，什么缓存会被清空？

<details><summary>答案</summary>

- 暂停会清空**仓库缓存**（warehouse cache，本地 SSD 上的数据），暂停后第一条查询变慢〔[Q82](题库.md#q82)〕
- 太短：频繁重启，每次启动最少按 60 秒计费
- 文档建议：BI 等查询多的仓库 ≥ 10 分钟，一般约 5 分钟，跑 task 的可以马上暂停；要配合查询间隔来设

</details>

### 扩展（1.4、4.1）

**S5-06** 🔴　`1.4`　Scale up 和 scale out 各解决什么问题？场景：单条复杂查询慢 / 并发用户多、查询在排队，各用哪个？怎么判断仓库过载（overloaded）？spilling 算过载吗？

<details><summary>答案</summary>

- **Scale up**（加大仓库）：解决**单条复杂查询慢**、spilling、大量数据加载
- **Scale out**（多集群仓库，加集群）：解决**并发**，用户多、查询排队；要 **Enterprise 及以上**
- 查询在排队（Queued）= 仓库过载〔[Q71](题库.md#q71)〕；排队时间看 QUERY_HISTORY 的 `QUEUED_OVERLOAD_TIME`〔[Q110](题库.md#q110)〕

**区分**：大小（size）管**一条查询多快**；集群数管**同时能跑多少条**。加集群救不了 spilling，加大仓库救不了排队。

| | 过载（overload） | 溢出（spilling） |
|---|---|---|
| 原因 | 并发查询太多 | 单条查询内存不够 |
| 现象 | 查询在排队（queued） | 数据写到 local / remote storage |
| 看哪里 | Warehouse Load 的 queued、`QUEUED_OVERLOAD_TIME` | Query Profile 的 Bytes spilled |
| 解决 | Scale out（加集群）或另开仓库分流 | Scale up（加大仓库）或分小批处理 |

**判断过载只看有没有排队**〔小测试 50〕。干扰项：看查询运行时长、看 Query History 里在跑的查询数、看哪些查询适合 QAS，都判断不了过载。spilling 也不算过载，只有一条查询在跑也可能溢出。

</details>

**S5-07**　`1.4`　多集群仓库：MIN_CLUSTER_COUNT 管什么？Maximized 和 Auto-scale 模式怎么区分？

<details><summary>答案</summary>

- `MIN_CLUSTER_COUNT` = **最少几个集群**（默认 1）；`MAX_CLUSTER_COUNT` = 最多几个〔🧪S5 Q9 ❌〕〔[Q83](题库.md#q83)〕
- **Maximized**：MIN = MAX，所有集群一直开着
- **Auto-scale**：MIN < MAX，按负载自动增减集群

**干扰项为什么错**：MIN_CLUSTER_COUNT 管的是集群数，不是节点数，也不是「排队多少条才扩展」。

</details>

**S5-08** 🔴　`1.4`　空表卡：扩展策略（scaling policy，只在 Auto-scale 模式下生效）

| | 什么时候加集群 | 什么时候关集群 | 适合 |
|---|---|---|---|
| Standard（默认） | ? | ? | ? |
| Economy | ? | ? | ? |

<details><summary>答案</summary>

| | 什么时候加集群 | 什么时候关集群 | 适合 |
|---|---|---|---|
| Standard（默认） | **一出现排队**就加 | 负载降下来就逐个关 | 优先不排队、并发有高峰〔[Q79](题库.md#q79)〕 |
| Economy | 预计新集群能**忙满 6 分钟**才加 | 剩下的活不够 6 分钟就关 | 省 credit，可以接受一些排队〔[Q68](题库.md#q68)〕 |

**区分**：模式（mode）≠ 策略（scaling policy）。Auto-scale / Maximized 是模式，只管「集群数会不会变」；Standard / Economy 是策略，管「什么时候加、什么时候关」。题目里出现「6 分钟」「一排队就加」这种规则 → 答策略，不答 Auto-scale〔小测试 52 ❌〕。

</details>

**S5-09**　`1.4`　🎯 官方样题 3：BI 仓库是多集群 Auto-scale。高峰时等几秒可以接受，但希望开的集群越少越好。选哪种扩展策略？其他选项为什么不对？

<details><summary>答案</summary>

**Economy**：只有预计新集群能忙满 6 分钟才加集群，所以开的集群少，代价是可能排几秒队。

**干扰项为什么错**：
- Standard「一排队就加集群」：事实对，但不满足「集群越少越好」
- Standard「每条排队的查询都会变慢」：事实错，而且题目说了等几秒可以接受
- Economy 配上「因为 MIN_CLUSTER_COUNT…」：功能对、理由错，MIN_CLUSTER_COUNT 和什么时候加集群无关

</details>

**S5-10** 🔴　`4.1`　场景：数据加载和 BI 报表用同一个仓库，互相拖慢。怎么办？

<details><summary>答案</summary>

**按负载拆成不同的仓库**：加载一个仓库，报表一个仓库〔[Q81](题库.md#q81)〕。性质相近（homogeneous）的查询放在同一个仓库。

- 负载高、排队 → 再开仓库分流，或者给多集群仓库加集群
- 负载不高但查询慢 → 加大仓库

**区分**：题目问「加载 + 报表，怎么省钱（optimize costs）」→ 拆仓库，不是改多集群〔小测试 48 ❌〕。多集群只管排队；拆开后加载仓库和报表仓库各自定大小、各自 auto-suspend，才不会为了一种负载给另一种多付钱。

</details>

### 仓库类型（1.4）

**S5-11** 🔴　`1.4`　Snowpark-optimized 仓库和标准仓库比，多了什么？适合什么？Gen2 是什么？

<details><summary>答案</summary>

- Snowpark-optimized：**每个节点内存更大**（默认 MEMORY_16X，是标准仓库的 16 倍）〔🧪S5 Q5 ❌❌ 12-18 重做又错〕；适合 ML 训练等内存密集的 Snowpark 负载，或者要特定 CPU 架构（x86）的负载；创建和恢复比标准仓库慢
- **Gen2**：标准仓库的升级版，硬件更快，DELETE / UPDATE / MERGE 和表扫描更快；可以用 ALTER WAREHOUSE 在 Gen1、Gen2 之间切换；只适用于标准仓库

**干扰项为什么错**（🧪Q5）：不是更便宜（默认配置比同尺寸标准仓库贵）、不是 SQL 更快、也不是并发更高（并发靠多集群）。

</details>

### QAS（4.2）

**S5-12** 🔴　`4.2`　Query Acceleration Service（QAS）适合什么样的查询？哪些情况帮不上？怎么开、怎么收费？

<details><summary>答案</summary>

- 把单条很耗资源的查询的一部分扫描、过滤，卸载到 **serverless** 算力上，减轻离群查询（outlier）的影响
- 适合：**大扫描 + 选择性过滤或聚合**；大扫描 + 插入或复制大量新行（INSERT、COPY）〔[Q63](题库.md#q63)〕
- 帮不上：分区太少、过滤选择性不够、GROUP BY 基数太高、LIMIT、SEQ / RANDOM 等非确定性函数
- `ENABLE_QUERY_ACCELERATION = TRUE`；`QUERY_ACCELERATION_MAX_SCALE_FACTOR` 默认 8（0 = 不设上限）
- **Enterprise 及以上**；按秒计 serverless credit，和仓库分开计费
- 判断能不能用：`SYSTEM$ESTIMATE_QUERY_ACCELERATION`、`QUERY_ACCELERATION_ELIGIBLE` 视图

**区分**：QAS 帮**一条**大扫描查询；多集群帮**很多条**并发查询；加大仓库帮整条查询（包括 join、spilling）。

**例**：「一条查询计算复杂、很耗 credit，要临时扩展」→ QAS，不是多集群〔小测试 56 ❌〕。「小表上的复杂 join」→ 不是 QAS，小表没多少微分区可拆；能加速的语句是 SELECT、INSERT、CTAS、COPY INTO，没有 DELETE〔小测试 55 ❌〕。

</details>

### Resource monitor（2.3）

**S5-13**　`2.3`　Resource monitor 能管什么、不能管什么？到了阈值能做哪三种动作？谁能建？

<details><summary>答案</summary>

- 只管**用户自建的仓库**；**不管 serverless**（Snowpipe、自动聚类、MV 维护、serverless task、SOS 等）
- 动作：**Notify** / **Notify & Suspend**（等正在跑的查询跑完再挂起）/ **Notify & Suspend Immediately**（取消正在跑的查询并挂起）
- 账号级最多一个；一个 monitor 可以管多个仓库，但一个仓库只能挂一个 monitor
- 只有 **ACCOUNTADMIN** 能建（可以把 MONITOR / MODIFY 授给别的角色）
- 按**实际用量**触发；周期可选每天、每周、每月、每年或不重置

**区分**：Resource monitor 是**刹车**（只管仓库、按实际用量、能直接挂起）；Budget 是**预警**（含 serverless、能按 tag 归组、按月度预测提前通知）。题干有 Snowpipe、serverless、tag、forecast → Budget〔[Q38](题库.md#q38)〕。

</details>

---

## S7 数据加载与卸载（79～94 讲）

> 覆盖大纲 3.1（file formats、stages、COPY INTO、error handling）、3.2 的 Snowpipe 和 Snowpipe Streaming、3.3 的 storage integration、4.4 的半结构化数据。Directory tables 在 S8 卡；streams、tasks、dynamic tables 在 S2 后半；drivers、connectors 在 S2-29。含官方样题 4、5。

### 加载方式（3.1、3.2）

**S7-01**　`3.2`　空表卡：几种加载方式

| 方式 | 数据单位 | 算力 | 多快能查到 |
|---|---|---|---|
| Bulk loading（COPY INTO） | ? | ? | ? |
| Snowpipe | ? | ? | ? |
| Snowpipe Streaming | ? | ? | ? |

Kafka connector 用的是哪一种？

<details><summary>答案</summary>

| 方式 | 数据单位 | 算力 | 多快能查到 |
|---|---|---|---|
| Bulk loading（COPY INTO） | stage 里的**一批文件** | **自己的仓库** | 跑完就有（一次性 / 定时） |
| Snowpipe | 文件，一到 stage 就加载 | **serverless** | 一般 **1 分钟内** |
| Snowpipe Streaming | **行**（rows），不用先落成文件 | serverless | 最快约 **5 秒** |

- Kafka connector 用 **Snowpipe Streaming**

**区分**：先看数据是**文件**还是**行**。文件 → COPY 或 Snowpipe（再看是定时还是一到就装）；行、要低延迟 → Snowpipe Streaming〔[Q42](题库.md#q42)〕。

</details>

**S7-02**　`3.2`　空表卡：Snowpipe 和批量 COPY

| | Snowpipe | 批量 COPY |
|---|---|---|
| 适合 | ? | ? |
| 加载记录保留 | ? | ? |
| ON_ERROR 默认 | ? | ? |
| 花费 | ? | ? |

<details><summary>答案</summary>

| | Snowpipe | 批量 COPY |
|---|---|---|
| 适合 | 持续加载**大量小文件** | 一次性 / 定时的大批量 |
| 加载记录保留 | pipe 上 **14 天** | 表上 **64 天** |
| ON_ERROR 默认 | **SKIP_FILE** | **ABORT_STATEMENT** |
| 花费 | serverless，按加载的数据量收 credit；Resource monitor 管不了，用 Budget | 仓库运行时间 |

</details>

### Stage（3.1、3.3）

**S7-03**　`3.1`　空表卡：三种 internal stage

| | 写法 | 能授权给角色吗 | 能设 file format 吗 | 适合 |
|---|---|---|---|---|
| User stage | ? | ? | ? | ? |
| Table stage | ? | ? | ? | ? |
| Named stage | ? | ? | ? | ? |

<details><summary>答案</summary>

| | 写法 | 能授权给角色吗 | 能设 file format 吗 | 适合 |
|---|---|---|---|---|
| User stage | `@~` | 不能 | 不能 | 文件只给**一个用户**用 |
| Table stage | `@%表名` | 不能 | 不能 | 文件只进**一张表**，但多人要用 |
| Named stage | `@名字` | **能** | 能 | 定期加载、多用户 / 多张表（最灵活） |

- User stage、table stage 自动就有，不能改、不能删；named stage 是 schema 里的数据库对象

</details>

**S7-04**　`3.1`　PUT 和 GET 各往哪个方向传？能不能用在 external stage 上？能不能在 Snowsight Worksheets 里跑？

<details><summary>答案</summary>

- **PUT**：本地文件 → **internal** stage；默认自动 gzip 压缩，上传时自动加密
- **GET**：internal stage → 本地；下载时自动解密
- 都**不能**用在 external stage 上（external stage 用云厂商自己的工具）
- 都**不能**在 Snowsight Worksheets 里跑，要用 Snowflake CLI 或驱动
- LIST（列文件）、REMOVE（删文件）internal、external stage 都能用

</details>

**S7-05**　`3.3`　External stage 不想在定义里写云的密钥，用什么？Internal stage 的服务端加密有哪两种，选错了能改吗？

<details><summary>答案</summary>

- **Storage integration**：认证信息存在 integration 里，stage 不用写云的密钥或 token；公开的 bucket 不需要认证
- External stage 指向 S3、GCS、Azure，不管账号在哪个云都能用；归档存储（如 Glacier）里的文件读不了
- Internal stage 加密（server-side encryption）：
  - **SNOWFLAKE_FULL**（默认）：客户端 + 服务端加密
  - **SNOWFLAKE_SSE**：只有服务端加密；要用 pre-signed URL 访问文件时选它
  - **建好以后不能改**

</details>

### COPY INTO（3.1）

**S7-06**　`3.1`　Stage 里只想加载其中几个文件，有哪三种挑法？哪个最快、哪个最慢？FILES 最多写几个？

<details><summary>答案</summary>

- **FILES** `= ('a.csv', 'b.csv')`：直接写文件名，一般**最快**〔[Q48](题库.md#q48)〕；最多 **1,000** 个
- 路径前缀 `FROM @stg/2024/`：只加载这个路径下的文件
- **PATTERN** `= '.*2024.*[.]csv'`：正则，匹配**整个路径**，一般**最慢**〔[Q43](题库.md#q43)〕；文档建议不要用它过滤大量文件

</details>

**S7-07**　`3.1`　每天跑同一条 COPY，以前加载过的文件会怎样？靠什么？想把加载过的文件再装一次，有哪几种办法？

<details><summary>答案</summary>

- **跳过**，只加载新文件〔[Q47](题库.md#q47)〕
- 靠表的 **load metadata**：表记住加载过哪些文件，保留 **64 天**
- 再装一次的办法：
  - `FORCE = TRUE`：不管加载过没有都装（会重复）
  - **TRUNCATE TABLE**：连 load metadata 一起删掉，之后同一批文件能再装
  - 修改文件后重新放进 stage
- `LOAD_UNCERTAIN_FILES = TRUE`：元数据过期（超过 64 天）、状态不确定的文件也装（默认跳过）

**区分**：TRUNCATE 删 load metadata；**DELETE 不删**，文件不改就装不回去。两者删掉的行都还在 Time Travel 里；TRUNCATE 保留表本身、权限和约束。

**例**：第一次加载发现装错了，想重做 → `TRUNCATE TABLE` 再跑同一条 COPY。只用 DELETE 的话，COPY 会把这些文件全跳过。

</details>

**S7-08**　`3.1`　🎯 官方样题 4：每晚要把 staging 表的行全部删掉，DELETE 要跑好几分钟，而且越来越慢。表的 retention = 0，不需要 Time Travel。怎么改最省时间？其他三个选项为什么不行？

<details><summary>答案</summary>

**换成 TRUNCATE TABLE**。

**干扰项为什么错**：
- DROP + CREATE 重建表：表上的权限、约束都要重建
- 加 clustering key：帮不了「删全表」
- 分批 DELETE：还是 DELETE，一样慢

「retention = 0、不需要 Time Travel」是在打消顾虑，不是陷阱。

</details>

**S7-09**　`3.1`　🎯 官方样题 5：现有的 COPY 跑完后，已加载的文件一直堆在 stage 里。只能加**一个**选项，不能改错误处理，也不能重复加载。加什么？其他三个选项为什么不行？

<details><summary>答案</summary>

**PURGE = TRUE**：加载成功后删掉 stage 里的文件。

**干扰项为什么错**：
- AUTO_INGEST：是 **pipe** 的参数，不是 COPY 的选项
- ON_ERROR：会改错误处理
- FORCE：会把加载过的文件再装一次（重复）

</details>

**S7-10**　`3.1`　空表卡：错误处理（error handling）

| | 什么时候用 | 做什么 |
|---|---|---|
| ON_ERROR | ? | ? |
| VALIDATION_MODE | ? | ? |
| VALIDATE 函数 | ? | ? |

<details><summary>答案</summary>

| | 什么时候用 | 做什么 |
|---|---|---|
| ON_ERROR | 加载**时** | 遇到错误怎么办：**ABORT_STATEMENT**（批量 COPY 默认，整条停下）/ CONTINUE（跳过出错的行）/ **SKIP_FILE**（跳过整个文件，Snowpipe 默认）/ SKIP_FILE_n、'SKIP_FILE_n%'（错到 n 行或 n% 才跳过文件） |
| VALIDATION_MODE | 加载**前** | 只检查、**不加载**：返回前 n 行或返回错误；COPY 里有转换时不能用 |
| VALIDATE 函数 | 加载**后** | 返回某次 COPY（query ID 或 `_last`）的**所有错误**〔[Q41](题库.md#q41)〕 |

**干扰项为什么错**（Q41）：COPY_HISTORY 是文件级的加载记录，不列每个错误；LIST 列 stage 里的文件；RESULT_SCAN 读以前查询的结果。

</details>

**S7-11**　`3.1`　COPY 加载时，在 SELECT 里能做哪些转换？哪些不行？

<details><summary>答案</summary>

- **能**：列重排、省略列、类型转换（CAST）、用标量函数、截断字符串
- **不能**：WHERE 过滤、FLATTEN、JOIN、GROUP BY
- 加载后要再加工 → Dynamic Table，或 Stream + Task

</details>

**S7-12**　`3.1`　加载文件多大合适？一个 100 GB 的大文件加载很慢，加大仓库有没有用？

<details><summary>答案</summary>

- 建议每个文件 **100～250 MB（压缩后）**
- 大文件要**拆成小文件**〔[Q45](题库.md#q45)〕。并行加载的数量不会超过文件数，单个大文件没法并行，所以**加大仓库没用**
- Snowpipe 的建议一样：100～250 MB，或大约每分钟一个文件

</details>

### File format（3.1）

**S7-13**　`3.1`　File format 有哪几种 TYPE，默认是什么？可以写在哪几个地方，冲突时听谁的？经常加载或卸载同一种格式，怎么做？

<details><summary>答案</summary>

- TYPE：**CSV**（默认）、JSON、AVRO、ORC、PARQUET、XML；加载和卸载都用它
- 可以写在 COPY 语句、named stage、表定义里
- 优先级：**COPY 语句 > stage > 表**；不叠加，只用优先级最高那处的设置
- 经常用同一种格式 → 建成 **named file format** 对象反复用〔[Q59](题库.md#q59)〕

</details>

**S7-14**　`3.1`　CSV 里有个字符串（比如 `NA`）想在加载时当成 SQL NULL，用哪个选项？SKIP_HEADER 和 PARSE_HEADER 有什么不同？

<details><summary>答案</summary>

- **NULL_IF**〔[Q53](题库.md#q53)〕：加载时把指定字符串转成 SQL NULL（默认 `\N`）；卸载时反过来，把 NULL 写成这个字符串
- **SKIP_HEADER**：跳过开头几行（默认 0）
- **PARSE_HEADER**：把第一行当成列名，配合 INFER_SCHEMA 用
- 另外：EMPTY_FIELD_AS_NULL（空字段当 NULL，默认 TRUE）、ERROR_ON_COLUMN_COUNT_MISMATCH（列数对不上就报错，默认 TRUE）

</details>

### Snowpipe 和 Snowpipe Streaming（3.2）

**S7-15**　`3.2`　场景：文件一放进 external stage 就要自动加载。用什么？Snowpipe 有哪两种触发方式？暂停超过 14 天会怎样？

<details><summary>答案</summary>

- **Snowpipe，auto-ingest**〔[Q54](题库.md#q54)〕。Pipe = 装着一条 COPY INTO 的 schema 对象
- 触发：**auto-ingest**（云存储的事件通知，如 S3 的 SQS；用于 external stage）/ **REST API**（internal stage 用这个）
- 暂停：`PIPE_EXECUTION_PAUSED = TRUE`；暂停超过 14 天变 **stale**，要用 `SYSTEM$PIPE_FORCE_RESUME` 恢复
- 补加载：`ALTER PIPE … REFRESH`，只补 **7 天**内放进 stage 的文件
- 不保证加载顺序

**干扰项为什么错**（Q54）：Task 定时跑 COPY，不是「一到就装」；Kafka connector 读的是 Kafka；External table 根本不加载数据。

</details>

**S7-16**　`3.2`　Snowpipe Streaming 的数据怎么流到表里？断了重连怎么做到不丢也不重复？有没有顺序？

<details><summary>答案</summary>

- 流向：**client application** →（**channel**）→ **pipe** → **table**；数据是**行**，不用先在 stage 里落成文件
- 客户端：Java SDK、Python SDK、Kafka connector、REST API
- **offset token**：记在 channel 上，表示提交到了哪里；重连后从下一条接着写 → **exactly-once**
- 同一个 channel 内按提交顺序写入；跨 channel 不保证
- 最快约 **5 秒**能查到；channel 闲置 **30 天**被自动删除

**区分**：Snowpipe = **文件**到了就装，分钟级，不保证顺序；Snowpipe Streaming = **行**直接写，秒级，channel 内有序。Streams 是记录表的变化（CDC），不负责加载〔[Q42](题库.md#q42)〕。

</details>

### 卸载（3.1）

**S7-17**　`3.1`　加载和卸载各走哪条路？卸载能写成哪几种格式？卸载在 Query History 里显示成什么？

<details><summary>答案</summary>

- 加载：本地文件 →（**PUT**）→ stage →（**COPY INTO &lt;table&gt;**）→ 表
- 卸载：表 →（**COPY INTO &lt;location&gt;**）→ stage →（**GET**）→ 本地文件
- 看 INTO 后面：INTO 表 = 进来；INTO stage / 外部位置 = 出去
- 卸载格式只有 **CSV、JSON、Parquet**；JSON 只能从 VARIANT 列卸载；数据来源可以是任意 SELECT（包括 JOIN）
- 卸载要用运行中的仓库
- Query History 里显示的是 SQL 原文 **COPY**（COPY INTO …）〔[Q52](题库.md#q52)〕

</details>

**S7-18**　`3.1`　空表卡：卸载选项

| 选项 | 默认 | 设成 TRUE / 改了会怎样 |
|---|---|---|
| SINGLE | ? | ? |
| MAX_FILE_SIZE | ? | ? |
| HEADER | ? | ? |
| OVERWRITE | ? | ? |
| INCLUDE_QUERY_ID | ? | ? |

卸载 Parquet 时想指定列的类型，怎么做？

<details><summary>答案</summary>

| 选项 | 默认 | 设成 TRUE / 改了会怎样 |
|---|---|---|
| SINGLE | FALSE（并行写成多个文件） | 写成**一个文件**〔[Q51](题库.md#q51)〕，可能更慢 |
| MAX_FILE_SIZE | **16 MB** | 每个文件的大小上限，最大 **5 GB**；SINGLE = TRUE 时一般要调大 |
| HEADER | FALSE | 文件里带**列名**〔[Q49](题库.md#q49)〕 |
| OVERWRITE | FALSE | 覆盖**同名文件**；名字不同的旧文件不会删 |
| INCLUDE_QUERY_ID | FALSE | 文件名里加 query ID，不会重名；不能和 OVERWRITE = TRUE、SINGLE = TRUE 一起用 |

- Parquet 列类型：在 COPY 的 SELECT 里用 **CAST / `::`**〔[Q57](题库.md#q57)〕

**干扰项为什么错**：PARSE_HEADER、SKIP_HEADER 是**加载** CSV 的选项（Q49）；BINARY_AS_TEXT 是**加载** Parquet 的选项（Q57）。

</details>

**S7-19**　`3.1`　`INSERT OVERWRITE` 和 COPY 卸载的 `OVERWRITE = TRUE` 各覆盖什么？

<details><summary>答案</summary>

- **INSERT OVERWRITE**：作用在**表**上，先 **truncate（截断）整张表**，再插入新值；表上的权限保留〔🧪S7 Q5 ❌ 错选「覆盖表的最新版本」〕
- **COPY INTO &lt;location&gt; 的 OVERWRITE = TRUE**：作用在 **stage 里的文件**上，覆盖同名文件

**区分**：INSERT OVERWRITE 换掉的是**表里的全部行**，和 Time Travel 的「版本」无关；COPY 的 OVERWRITE 换掉的是**文件**。

**例**：每天用 `INSERT OVERWRITE INTO daily_report SELECT …` 刷新报表表 → 昨天的行全部清掉，只剩今天的结果，表的授权不用重做。

</details>

### 半结构化数据（4.4）

**S7-20**　`4.4`　VARIANT、OBJECT、ARRAY 各是什么？一个 VARIANT 值最大多少？半结构化文件默认怎么加载？

<details><summary>答案</summary>

- **VARIANT**：能装任何类型的值（包括 OBJECT、ARRAY）；一个值最大 **128 MB**（2025-06 起；老题可能写 16 MB）
- **OBJECT**：键值对，像 JSON 的对象；键是字符串
- **ARRAY**：0 个或多个元素，像 JSON 的数组；下标从 **0** 开始
- 支持的格式：JSON、Avro、ORC、Parquet、XML；默认每个顶层对象一行，整个对象进**一个 VARIANT 列**

</details>

**S7-21**　`4.4`　JSON 外层是一个大数组，想让每个元素各占一行，用什么选项？哪三种值放在 VARIANT 里查询更慢、最好拆成单独的列？

<details><summary>答案</summary>

- **STRIP_OUTER_ARRAY = TRUE**
- 另外：STRIP_NULL_VALUES（去掉值为 null 的元素）、MATCH_BY_COLUMN_NAME（按字段名装进对应的列）、INFER_SCHEMA + USING TEMPLATE（自动检测列定义建表，**不支持 XML**）
- 最好拆成单独列的三种：**用字符串存的日期和时间戳**（dates and timestamps as strings）、**字符串里的数字**（numbers within strings）、**数组**（arrays）〔[Q74](题库.md#q74) ⚠️ 题库答案和文档不一致，按文档记这三种〕
- 原因：Snowflake 会把 VARIANT 里常见的元素抽成列存，像普通列一样剪枝；这几种抽不好，查询要扫更多数据

</details>

**S7-22**　`4.4`　VARIANT 列 `v` 存着 `{"name": "Tom", "address": {"city": "Tokyo"}, "tags": ["vip", "new"]}`。怎么取 city 和第一个 tag？结果带不带双引号？键名区分大小写吗？怎么把 tags 展开成两行？

<details><summary>答案</summary>

- `v:address.city` 或 `v:address['city']` → "Tokyo"；`v:tags[0]` → "vip"
- 取出来是 VARIANT，字符串**带双引号**；`v:name::VARCHAR` → Tom（不带）
- **列名不区分大小写，键名区分大小写**
- **GET_PATH**(v, 'address.city') 和 `:` 写法一样，`:` 是它的简写〔[Q75](题库.md#q75)〕
- 展开：`SELECT f.value FROM t, LATERAL FLATTEN(input => v:tags) f` → 两行

**干扰项为什么错**（Q75）：OBJECT_KEYS 返回所有键名的数组；OBJECT_PICK 挑出几个键值对组成新对象；XMLGET 取 XML 元素。

</details>

**S7-23**　`4.4`　空表卡：半结构化函数

| 想做什么 | 用哪个函数 |
|---|---|
| 字符串 → VARIANT | ? |
| 用键值对构造一个对象 | ? |
| 多行聚合成一个数组 | ? |
| 把数组 / 对象展开成多行 | ? |
| 看一个值是什么类型 | ? |

<details><summary>答案</summary>

| 想做什么 | 用哪个函数 |
|---|---|
| 字符串 → VARIANT | **PARSE_JSON** |
| 用键值对构造一个对象 | **OBJECT_CONSTRUCT**〔[Q78](题库.md#q78)〕 |
| 多行聚合成一个数组 | **ARRAY_AGG** |
| 把数组 / 对象展开成多行 | **FLATTEN**（常和 LATERAL 一起用） |
| 看一个值是什么类型 | **TYPEOF** |

- OBJECT_CONSTRUCT：键或值是 SQL NULL 的那一对会被省略；`OBJECT_CONSTRUCT(*)` 把整行变成一个对象

**干扰项为什么错**（Q78）：TO_OBJECT 只接受一个参数；OBJECT_INSERT 是往已有对象里加键。

</details>

---

## S8 数据转换（95～101 讲）

> 覆盖大纲 4.4（structured / unstructured 数据、聚合函数、窗口函数、用 SQL 优化查询：估算函数、抽样）和 3.1 的 directory tables。半结构化数据在 S7 卡。

### 函数（4.4）

**S8-01**　`4.4`　空表卡：函数按输入输出分类

| 类别 | 输入 → 输出 | 例子 |
|---|---|---|
| Scalar | ? | ? |
| Aggregate | ? | ? |
| Window | ? | ? |
| Table | ? | ? |
| System | ? | ? |

<details><summary>答案</summary>

| 类别 | 输入 → 输出 | 例子 |
|---|---|---|
| Scalar | 一行 → 一个值 | UPPER、TO_DATE |
| Aggregate | 多行 → 一行 | SUM、COUNT、APPROX_COUNT_DISTINCT |
| Window | 每行看它所在的窗口 → **每行一个结果** | ROW_NUMBER、RANK、LAG、SUM() OVER |
| Table | 返回一组行，在 FROM 里用 **TABLE(…)** 包起来 | FLATTEN、VALIDATE、INFER_SCHEMA |
| System | 控制或查信息，多数以 **SYSTEM$** 开头 | SYSTEM$CANCEL_QUERY、SYSTEM$CLUSTERING_DEPTH |

</details>

**S8-02**　`4.4`　窗口函数（window function）和 GROUP BY 有什么不同？OVER 里有哪三部分？想按窗口函数的结果过滤，用什么？

<details><summary>答案</summary>

- GROUP BY 把多行**合并**成一行；窗口函数**不合并行**，每一行都有结果（排名、累计、移动平均）
- OVER：**PARTITION BY**（分组）、**ORDER BY**（窗口内排序）、**window frame**（行的范围：从分区开头到当前行的 cumulative，或前后固定几行的 sliding）；三部分都可以不写
- 按窗口函数的结果过滤 → **QUALIFY**（就像 HAVING 之于 GROUP BY）
- 大多数聚合函数加上 OVER 就能当窗口函数用

</details>

**S8-03**　`4.4`　分数 130、120、110、110、100，用 RANK、DENSE_RANK、ROW_NUMBER 排名，结果各是什么？

<details><summary>答案</summary>

- **RANK**：1、2、3、3、**5**（并列后跳号）
- **DENSE_RANK**：1、2、3、3、**4**（不跳号）
- **ROW_NUMBER**：1、2、3、4、5（不并列）

</details>

**S8-04**　`4.4`　字符串列里有些值不是合法日期，想转成 DATE，转不了的返回 NULL、不报错。用什么？为什么 TO_DATE、`::DATE` 不行？

<details><summary>答案</summary>

- **TRY_TO_DATE**〔[Q77](题库.md#q77)〕；TRY_ 系列（TRY_CAST、TRY_TO_NUMBER…）转不了返回 **NULL**
- TRY_ 函数只接受**字符串**输入
- CAST、`::`、TO_DATE、DATE() 转不了都**报错**

</details>

### 估算和抽样（4.4）

**S8-05**　`4.4`　空表卡：估算函数（大数据上更快、更省内存，有一点误差）

| 估算什么 | 函数 | 算法 |
|---|---|---|
| 不同值的个数 | ? | ? |
| 两个集合有多相似 | ? | ? |
| 出现次数最多的前 k 个值 | ? | ? |
| 百分位数、中位数 | ? | ? |

<details><summary>答案</summary>

| 估算什么 | 函数 | 算法 |
|---|---|---|
| 不同值的个数 | **APPROX_COUNT_DISTINCT**（= HLL） | **HyperLogLog** |
| 两个集合有多相似 | **MINHASH** + **APPROXIMATE_SIMILARITY** | **MinHash**（估算 Jaccard 指数） |
| 出现次数最多的前 k 个值 | **APPROX_TOP_K** | Space-Saving |
| 百分位数、中位数 | **APPROX_PERCENTILE** | t-Digest |

- 都是聚合函数
- 增量计算：`_ACCUMULATE` 存中间状态 → `_COMBINE` 合并 → `_ESTIMATE` 算结果。例：每天存一份状态，月底合起来算整月的去重数

</details>

**S8-06**　`4.4`　SAMPLE 的两种方法 BERNOULLI 和 SYSTEM 有什么不同？想每次抽到同样的样本用什么？想固定抽 N 行呢？

<details><summary>答案</summary>

- **BERNOULLI**（= ROW，**默认**）：每一**行**按 p% 的概率入选
- **SYSTEM**（= BLOCK）：每一**块**（通常是一个微分区）按 p% 的概率入选，通常**更快**，小表上可能有偏差
- 每次同样的样本 → **SEED**（= REPEATABLE），**只能用于 SYSTEM / BLOCK**
- 固定 N 行 → `N ROWS`（最多 1,000,000），**只能用 BERNOULLI / ROW**
- 按比例抽，行数只是接近 p%，不是正好；SAMPLE 和 TABLESAMPLE 是同义词

**区分**：SEED 跟 SYSTEM 走，N ROWS 跟 BERNOULLI 走，两者不能放在一起。

</details>

### 结构化和非结构化数据（4.4、3.1）

**S8-07**　`4.4`　Structured、semi-structured、unstructured 三类数据各是什么？在 Snowflake 里各怎么存、怎么用？

<details><summary>答案</summary>

- **Structured**：固定的行和列，每列有数据类型 → 普通表，用标准 SQL 查
- **Semi-structured**：自带结构但不固定（JSON、Avro、Parquet、ORC、XML）→ VARIANT / OBJECT / ARRAY 列，用 `:` 路径和 FLATTEN 查（S7 卡）
- **Unstructured**：没有固定结构（图片、PDF、音频、视频）→ 文件放在 stage，用 URL、directory table、UDF 处理
- 别混：**Structured types**（ARRAY(NUMBER) 这种声明了元素类型的列）是另一个功能；取不存在的键，structured type 报错，半结构化返回 NULL

</details>

**S8-08**　`4.4`　空表卡：访问 stage 里文件的三种 URL

| | Scoped URL | File URL | Pre-signed URL |
|---|---|---|---|
| 函数 | ? | ? | ? |
| 有效期 | ? | ? | ? |
| 谁能用 | ? | ? | ? |
| 用途 | ? | ? | ? |

<details><summary>答案</summary>

| | Scoped URL | File URL | Pre-signed URL |
|---|---|---|---|
| 函数 | BUILD_SCOPED_FILE_URL | BUILD_STAGE_FILE_URL | GET_PRESIGNED_URL |
| 有效期 | **24 小时** | **永久** | 自己设（默认 1 小时，最长 7 天） |
| 谁能用 | **只有生成它的用户** | 对 stage 有权限的角色 | **拿到链接的任何人，不用登录** |
| 用途 | 临时给人看；通过 secure view 共享 | 自建应用要永久链接 | BI 工具、报表 |

- 通过 share 的 secure view 共享文件：用 scoped URL（或 pre-signed），**不能用 file URL**
- 内部 stage 的文件要用 URL 访问，建 stage 时选 **SNOWFLAKE_SSE** 加密

</details>

**S8-09**　`3.1`　Directory table 是什么？怎么开、怎么刷新？能用来做什么？

<details><summary>答案</summary>

- 叠在 stage 上的隐式对象，记录 stage 里的**文件清单**（相对路径、大小、最后修改时间、MD5、FILE_URL 等）；不是单独的数据库对象，**没有自己的权限**
- 内部、外部 stage 都支持；`DIRECTORY = (ENABLE = TRUE)` 开启；用 `DIRECTORY(@stage)` 查
- 刷新：手动 `ALTER STAGE … REFRESH`；外部 stage 可以 AUTO_REFRESH（靠云的事件通知）
- 用途：查 stage 里有哪些文件〔[Q50](题库.md#q50)〕；和表 join，做非结构化数据的 view〔[Q58](题库.md#q58)〕
- 新文件一到就自动处理：在 stage 上建 **stream**（记录 directory table 的变化）+ **task**

**干扰项为什么错**：Information Schema 里没有 stage 的文件清单（Q50）；查外部的结构化数据是 external table（Q58）。

</details>

**S8-10**　`4.4`　非结构化数据（图片、PDF、音频）放在哪、怎么处理？用 REST API 下载 stage 里的文件，调哪个接口、带什么 URL？

<details><summary>答案</summary>

- 放在内部或外部 stage；用 URL 访问；用 directory table 管文件清单
- 处理：Java / Python / Scala 的 UDF、UDTF、存储过程（SnowflakeFile 类读文件）；AI 函数，如 AI_PARSE_DOCUMENT（S3 卡）
- 下载：**GET /api/files/**，请求里带 **scoped URL 或 file URL**（pre-signed URL 直接打开就能下载，不用这个 API）
- 把文件位置传给 UDF 时，文档建议总是用 scoped URL

</details>

---

## S9 存储、数据保护与共享（102～116 讲）

> 覆盖大纲 5.1（Time Travel、Fail-safe、cloning、replication and failover）、5.2（provider / consumer / reader account、direct share、resharing、data clean rooms）、5.3（Marketplace、listings、Native Apps）、2.2 的 replication and failover、2.3 的存储用量视图。微分区的细节在 S2、S6 卡。含官方样题 2 的克隆部分（stream 那张在 S2-37）。

### Time Travel 和 Fail-safe（5.1）

**S9-01**　`5.1`　空表卡：Time Travel 保留期（DATA_RETENTION_TIME_IN_DAYS）

| | Standard | Enterprise 及以上 |
|---|---|---|
| Permanent 表 | ? | ? |
| Transient / Temporary 表 | ? | ? |

默认几天？设成 0 是什么意思？

<details><summary>答案</summary>

| | Standard | Enterprise 及以上 |
|---|---|---|
| Permanent 表 | 0 或 1 天 | **0～90 天**〔[Q4](题库.md#q4)〕 |
| Transient / Temporary 表 | 0 或 1 天 | 0 或 1 天 |

- 默认 **1 天**；设成 0 = 关掉 Time Travel
- 账号、数据库、schema、表上都能设；新建的对象**继承最近的上层**〔[Q16](题库.md#q16)〕
- 账号级的 MIN_DATA_RETENTION_TIME_IN_DAYS 设下限，实际保留期取两者中大的

**例**：表没设，schema 设了 5 天、数据库设了 10 天 → 新表是 **5 天**（最近的上层是 schema）。

</details>

**S9-02**　`5.1`　Time Travel 能做什么？AT / BEFORE 有哪三种参数？UNDROP 能恢复哪些对象、不能恢复哪些？

<details><summary>答案</summary>

- 用途：恢复误删的对象；拷贝过去某个时间点的数据；看数据一段时间内怎么变的
- AT / BEFORE：**TIMESTAMP**、**OFFSET**（距现在多少秒，写负数）、**STATEMENT**（query ID；BEFORE = 那条语句执行之前）
- **UNDROP**：常考 **TABLE / SCHEMA / DATABASE**；Permanent、Transient 表都能〔[Q5](题库.md#q5)〕
- 不能：**view、materialized view**；Temporary 表会话结束就没了；保留期是 0 的对象；同名对象已存在时要先改名

</details>

**S9-03** 🔴　`5.1`　Fail-safe 有几天？能不能改？哪些表有？怎么恢复？

<details><summary>答案</summary>

- Time Travel 结束后紧接着 **7 天**，**不能配置**〔🧪S9 Q8 ❌〕；题里 "non-configurable" 就是 Fail-safe
- 生命周期：Active → Time Travel → Fail-safe〔🧪S9 Q5 ✔〕
- 只有 **Permanent 表**有；Transient、Temporary 没有
- 只能**找 Snowflake Support** 恢复，best effort，要几小时到几天；不是给用户查历史数据用的
- Time Travel 和 Fail-safe 都要额外的存储费

**区分**：Time Travel = **自己**用 SQL 查、恢复，天数可配；Fail-safe = 只有 **Snowflake** 能救，固定 7 天。

**例**：Enterprise 的 permanent 表保留期 30 天：第 1～30 天自己 UNDROP 或 AT 查；第 31～37 天只能开工单找 Support；之后就彻底没了。

</details>

**S9-04**　`5.1`　场景：ETL 中间表每天重建，想降低 Time Travel + Fail-safe 的存储费，但还想留一点保护。建成哪种表？为什么不选 temporary？

<details><summary>答案</summary>

- **Transient 表**：还有 0～1 天的 Time Travel，但**没有 Fail-safe**，省掉 Fail-safe 的费用〔[Q19](题库.md#q19)〕
- Temporary 表：会话结束就没了，谈不上保护
- External 表：数据不在 Snowflake 里
- 长期用的表（比如事实表）要用 permanent

</details>

### 克隆（5.1）

**S9-05**　`5.1`　Zero-copy clone 刚克隆完占多少存储？之后改了克隆的 10%，存储怎么算？改克隆会不会影响源表？

<details><summary>答案</summary>

- 刚克隆完：和源对象共用同一批微分区，**不占额外存储**（只有元数据）
- 改了 10%：改过的部分写成新的微分区，**只有这部分另算存储**〔[Q10](题库.md#q10)〕
- 克隆可写，和源对象**互相独立**，改一边另一边不变
- 可以和 Time Travel 合用：`CREATE … CLONE … AT / BEFORE (…)`

</details>

**S9-06**　`5.1`　克隆后这些东西是什么状态：task、stream、自动聚类、load metadata？哪些对象不会被克隆？

<details><summary>答案</summary>

- **Task**：默认 **suspended**〔[Q86](题库.md#q86)〕
- **Stream**：克隆里**读不到原来没消费的记录**（官方样题 2，见 S2-37）
- **自动聚类**：默认暂停
- **Load metadata 不跟着克隆**：源表加载过的文件，克隆表还能再加载一次
- 不克隆：**external table**、**内部 named stage**（默认）、引用内部 stage 的 pipe
- 权限：克隆数据库 / schema 时，子对象的授权跟着过去；单独克隆一张表默认不带授权（加 COPY GRANTS 才带）

</details>

### 复制和故障切换（5.1、2.2）

**S9-07**　`5.1`　Replication group 和 failover group 有什么不同？各要什么版本？目标账号里的对象能不能写？

<details><summary>答案</summary>

- 复制到**同一组织**的其他账号，**能跨区域、跨云**
- **Replication group**：一组对象整体复制；目标账号里**只读**；数据库、share 的复制所有版本都能用
- **Failover group**：能**故障切换**的 replication group；目标账号里只读，**提升（promote）**成 primary 后可读写；**Business Critical 及以上**
- 复制账号级对象（用户、角色、仓库等）也要 Business Critical
- 用 REPLICATION_SCHEDULE 定时刷新；费用（数据传输 + 刷新的算力 + 副本存储）算在**目标账号**上
- 不复制：temporary 表、external table、从 share 建的数据库

</details>

**S9-08**　`5.1`　场景：整个云厂商出故障，业务也要能切换过去，客户端还不用改连接地址。怎么配？

<details><summary>答案</summary>

- **Failover group**，复制到**另一个区域 + 另一个云**的账号〔[Q20](题库.md#q20)〕〔[Q104](题库.md#q104)〕
- 客户端不改地址 → **Client Redirect**：用 connection 对象生成不带账号名的 URL；故障时把另一个区域的 connection 提升为 primary；Business Critical 及以上

**干扰项为什么错**：同区域同云的复制挡不住云厂商故障；克隆还在同一个账号里；Snowgrid 是 Snowflake 跨云跨区域技术的名字，不是要配置的功能；data clean room 是合作分析用的。

</details>

### 存储计费（2.3）

**S9-09**　`2.3`　存储费按什么算？Time Travel / Fail-safe 一般存多少？想看一张表最详细的存储信息（包括 Time Travel、Fail-safe 字节），查哪个视图？

<details><summary>答案</summary>

- 按每天**压缩后**的存储量算**月平均**；stage 里的文件、表数据、Time Travel、Fail-safe、克隆还在引用的已删数据都收费
- Time Travel / Fail-safe 一般只存**改过的部分**；表被 DROP 或 TRUNCATE 时才存整张表
- **TABLE_STORAGE_METRICS**〔[Q26](题库.md#q26)〕：每张表的 ACTIVE_BYTES、TIME_TRAVEL_BYTES、FAILSAFE_BYTES、RETAINED_FOR_CLONE_BYTES；已删但还在收费的表也在里面
- 克隆的字节归**最初写入它的那张表**

**干扰项为什么错**：STORAGE_USAGE 是整个账号每天的；SHOW TABLES、DESC TABLE 看不到 Time Travel、Fail-safe 的字节数。

</details>

### Secure Data Sharing（5.1、5.2）

**S9-10** 🔴　`5.2`　Secure Data Sharing 会不会复制数据？Provider 和 consumer 各付什么钱？Consumer 从 share 建什么？能对共享的数据做什么？

<details><summary>答案</summary>

- **不复制、不移动数据**：consumer 直接读 provider 的数据，provider 一改 consumer 马上看到
- **Provider** 付**存储**；**Consumer** 只付**自己仓库的算力**，不占存储〔[Q116](题库.md#q116)〕
- Consumer 用 `CREATE DATABASE … FROM SHARE` 建**只读数据库（database）**〔🧪S9 Q10 ❌〕；一个 share 在一个账号里只能建一个数据库（"A share can only be consumed once per account."）
- 不能：增删改、在里面建对象、克隆、Time Travel、复制
- 让本账号其他角色能查：授 **IMPORTED PRIVILEGES**
- share 的个数、每个 share 加的账号数：**没有硬性上限**（No hard limit）〔🧪S9 Q9 ✔〕

**区分**：provider 往 share 里**放**的是数据库 / schema / 表 / secure view 的权限；consumer 从 share **建**的永远是一个**数据库**，schema、表、view 都在它里面。

**例**：provider 把 sales_db.public.v_orders（secure view）放进 share → consumer 执行 `CREATE DATABASE partner_sales FROM SHARE prov_acct.sales_share` → 在 partner_sales.public 里看到 v_orders，只能 SELECT。

</details>

**S9-11**　`5.2`　空表卡：看场景选共享方式

| 场景 | 选什么 |
|---|---|
| 同区域的另一个账号要你的数据 | ? |
| 对方**没有** Snowflake 账号 | ? |
| 对方在**别的区域 / 别的云** | ? |
| 让**所有账号**都能拿到 | ? |
| 要**收费**，或客户在很多区域 | ? |
| 只给**指定的几个账号**，Marketplace 里**搜不到** | ? |
| 双方合起来分析，但都不让对方看原始数据 | ? |
| 把数据 + 代码逻辑打包，装进别人的账号 | ? |

<details><summary>答案</summary>

| 场景 | 选什么 |
|---|---|
| 同区域的另一个账号要你的数据 | **Direct share**〔[Q100](题库.md#q100)〕 |
| 对方**没有** Snowflake 账号 | **Reader account**（provider 付算力） |
| 对方在**别的区域 / 别的云** | 先 **replication**，或用带 **Cross-Cloud Auto-Fulfillment** 的 listing |
| 让**所有账号**都能拿到 | **Public listing**（Snowflake Marketplace）〔[Q96](题库.md#q96) ⚠️〕 |
| 要**收费**，或客户在很多区域 | **Listing**（direct share 不能收费、只能同区域）〔新题库 第 109 题〕 |
| 只给**指定的几个账号**，Marketplace 里**搜不到** | **Private listing**〔[Q115](题库.md#q115)〕〔新题库 第 65、113 题 ❌〕 |
| 双方合起来分析，但都不让对方看原始数据 | **Data clean room** |
| 把数据 + 代码逻辑打包，装进别人的账号 | **Native App** |

</details>

**S9-12** 🔴　`5.2`　只想共享一张表的一部分行和列，用什么？Share 里能不能放普通（非 secure）的 view？Secure view 引用了另一个数据库的表，要给 share 授什么？

<details><summary>答案</summary>

- 共享一部分 → **secure view**〔[Q97](题库.md#q97)〕；官方强烈推荐共享 secure view / secure UDF，不要直接共享表
- 非 secure 的 view：share 的 **SECURE_OBJECTS_ONLY** 默认 TRUE，只能放 secure 对象；设成 **FALSE** 才能放，设了就改不回来〔[Q94](题库.md#q94) ⚠️〕
- 一个 share 只能对**一个**数据库授 USAGE；引用的其他数据库授 **REFERENCE_USAGE**〔[Q113](题库.md#q113)〕〔[Q98](题库.md#q98) ⚠️〕
- 谁能建 share：**ACCOUNTADMIN** 或有 **CREATE SHARE** 权限的角色

**区分**：USAGE = 这个库的对象能**直接**放进 share，一个 share 只能给**一个**库；REFERENCE_USAGE = 其他库，对象**不能直接放**，只能被那个 USAGE 库里的 secure view 引用。CREATE SHARE 默认只有 ACCOUNTADMIN；SYSADMIN（管仓库和库）、SECURITYADMIN（管授权）默认都不能建 share。〔Q98 变体 V2、V3、V6 ❌（12-22）〕

**例**：share 对 SALES 授 USAGE；`SALES.public.v` 是 secure view，join 了 `CRM.public.customers` → 再 `GRANT REFERENCE_USAGE ON DATABASE crm TO SHARE s`。CRM 的表本身不进 share。

</details>

**S9-13**　`5.2`　Reader account 是给谁用的？谁建、谁付钱？它能做什么、不能做什么？

<details><summary>答案</summary>

- 给**没有 Snowflake 账号**的 consumer 用
- **Provider** 建（CREATE MANAGED ACCOUNT … TYPE = READER）、拥有、管理
- **Provider 付** reader account 里仓库的全部算力（可以用 resource monitor 限制）
- 只能读建它的那个 provider 共享的数据；**不能加载、修改数据**（INSERT、UPDATE、COPY INTO 表都不行）

</details>

**S9-14**　`5.2`　Resharing 是什么？能不能再共享给组织外的账号？

<details><summary>答案</summary>

Provider 允许的话，consumer 可以在自己的库里建 secure view，把共享来的数据**再共享给同一组织**的账号。**组织外不行**。

</details>

### Marketplace、listing、Native App、clean room（5.2、5.3）

**S9-15** 🔴　`5.3`　Listing 比 direct share 多了什么？Private 和 public listing 有什么不同？三种访问方式是什么？

<details><summary>答案</summary>

- Listing = share（或 Native App）+ 标题、描述、样例 SQL 等元数据（metadata）；能**跨区域 / 跨云**、能**收费**、能上 Marketplace 让人搜到
- **Private listing**：只有**指定的账号**能看到，**不出现在 Marketplace 搜索里**；发布前在 **Who can access** 里填 consumer 的**组织名和账号名**〔[Q115](题库.md#q115)〕〔新题库 第 113 题 ❌〕
- **Public listing**：发在 **Snowflake Marketplace** 上，所有账号都能搜到、都能拿〔[Q96](题库.md#q96) ⚠️〕；要先建 **provider profile**，要经过 Snowflake 审核
- 访问方式：**Free**（private / public 都行）/ **Limited trial**（只在 Marketplace；先用一部分，完整的要 **Request**，试用期 1～90 天）〔[Q114](题库.md#q114)〕/ **Paid**（private / public 都行）〔新题库 第 65 题 ❌〕

**区分**：收费**不是** private 和 public 的区别，两种都能收费。分它们只看**谁能看到**：几个指定的 → private；所有人 → public。

**干扰项为什么错**：「Personalized Data Exchange」「Provider profile listing」不是 listing 的类型，listing 只有 private 和 public 两种。〔新题库 第 113 题 ❌〕

</details>

**S9-16**　`5.3`　Consumer 从 Marketplace 拿 listing 要什么权限？Get 和 Request 有什么不同？拿到后能做什么？哪些是 provider 才能做的？

<details><summary>答案</summary>

- 权限：**ACCOUNTADMIN**，或有 **CREATE DATABASE + IMPORT SHARE** 的角色
- **Get**：listing 已经在自己的区域 → 马上拿到，变成自己账号里的一个**只读**数据库；用自己的仓库查，能和自己的数据 join〔[Q95](题库.md#q95)〕
- **Request**：向 provider 申请——数据还没复制到自己的区域，或 limited trial 想要完整数据〔[Q99](题库.md#q99)〕
- 给本账号的其他角色用：授 **IMPORTED PRIVILEGES**

**干扰项为什么错**：发布 listing、拿它再做成 listing、改 provider 的结构、设置访问的安全参数，都是 **provider** 的事。

</details>

**S9-17**　`5.3`　Native App Framework 打包了什么？Application package 和 application 对象各在哪一边？怎么发布？

<details><summary>答案</summary>

- 把**数据 + 业务逻辑**（Streamlit 界面、存储过程、函数）打包成应用，装进别的 Snowflake 账号
- **Application package**：在 **provider** 这边；装着数据、逻辑、**manifest file**（配置）、**setup script**（consumer 安装、升级时执行的 SQL）、版本和补丁
- **Application 对象**：装在 **consumer 账号**里
- 通过 **Snowflake Marketplace** 或 **private listing** 发布，可以免费也可以收费

</details>

**S9-18**　`5.2`　Data clean room 解决什么问题？能跑哪些分析由什么决定？版本要求是什么？

<details><summary>答案</summary>

- 多方数据放在一起分析，**谁都看不到对方的原始数据**，只拿到**聚合结果**
- 能跑哪些分析由事先定好的**模板（template）**决定
- 用 Snowsight 的界面，或者开发者 API
- 提供数据的一方要 **Enterprise**；只跑分析的一方 Standard 也行；费用由跑分析的一方付

</details>

**S9-19** 🔴　`5.3`　Secure Data Sharing、direct share、listing 是什么关系？Direct share 和 listing 哪几点不同？选项里的「Secure Data Sharing」指哪种？

<details><summary>答案</summary>

- **Secure Data Sharing** 是底层技术：不复制数据、只读、provider 付存储、consumer 付算力
- direct share 和 listing 都用它；**listing 里装的还是 share**（或 Native App）

| | **Direct share** | **Listing** |
|---|---|---|
| 给谁 | provider 一个个加的**指定账号** | private：指定账号；public：Marketplace 上**所有账号** |
| 跨区域 / 跨云 | ❌ 只能**同区域**（要跨就先自己做 replication） | ✅ **Cross-Cloud Auto-Fulfillment** 自动复制 |
| 收费 | ❌ | ✅ private、public 都能收费；还有 limited trial |
| 元数据 | 没有 | 标题、描述、样例 SQL 等 |
| 能搜到吗 | 不能 | public 能在 Marketplace 搜到；private 搜不到 |
| Consumer 怎么拿 | `CREATE DATABASE … FROM SHARE` | **Get**，或向 provider **Request** |
| 能装什么 | 数据 | 数据，或 **Native App** |

**陷阱**：选项里的「Secure Data Sharing」「direct share」= **不能收费、只能同区域**的直接共享。题目里有收费、别的区域、Marketplace，就不选它。〔新题库 第 65、109 题〕

</details>

**S9-20** 🔴　`5.3`　给 listing 设复制计划（replication schedule / refresh schedule）时报错，说设不了。怎么解决？为什么？

<details><summary>答案</summary>

- 请 **ORGADMIN**（组织管理员，organization administrator）给这个账号**开启 Cross-Cloud Auto-Fulfillment**
- 为什么：listing 跨区域靠 auto-fulfillment，复制计划 = 多久同步一次到 consumer 的区域；auto-fulfillment 是**账号级**的开关，开启的函数 `SYSTEM$ENABLE_GLOBAL_DATA_SHARING_FOR_ACCOUNT` **只有 ORGADMIN 能执行**。没开 → 计划根本设不了

**干扰项为什么错**：
- 「找出并修改不兼容的数据库引用」「把不支持的对象从 listing 里拿掉」→ 修的是 listing 里**某个对象**的问题，会报某个对象复制失败，不是整个计划设不了
- 「用 primary database 建，不用 global database」→「global」是跟函数名撞词的陷阱，问题不在数据库种类

〔新题库 第 50 题 ❌〕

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
