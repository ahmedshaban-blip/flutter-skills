# Domain sourcing

## Domain ground truth

Find a rule a practitioner uses to choose between two actions. Check the units and a boundary case against a reliable source, then show what the player can observe when that boundary is crossed.

Domain ground truth


## Domain ground truth

Check sources before concept pitches. Start from the practitioner, verb and stakes chosen in [activity first](game-design.md). Source the constraints that distinguish the concept pitches. After the owner picks, bind the rules, values, units and exception cases needed for the chosen slice. A bakery shift starts with weighing, mixing and baking under time pressure. It gives the player a counter, tools and orders to work with.

### 1. Open the sources

- Start with the source that governs the decision in this setting. Use the applicable regulation or standard for an obligation, the maker's manual for a tool, a reference text or dataset with documented methods for a physical or empirical rule, and a practitioner guide or observation for a workflow.
- Read the relevant passage and its exceptions. Record author or issuing body, title, edition or effective date when available, section or page, and URL or a retrievable local reference. For datasets, include release, variable, units and population. For observation, record the role, setting, date and observed decision without private details.
- Check which version, location and operating conditions apply. When sources disagree, resolve the difference by scope or ask the domain expert to review the competing evidence. An unresolved rule that changes an outcome stays open. Narrow the scenario to cases the available evidence supports.
- For regulated or safety-sensitive rules, record `jurisdiction` and `asOf` (YYYY-MM-DD date) and review the applicable primary source. Keep governing values and units in one sourced data table or rules module. Use synthetic scenarios and keep the scope and limits accessible in the release notes or credits.

For an external or fictional system, open the author's versioned rule pack and treat its
conditions and constraints as the source. Register it in
`requirements.json.ruleSources` with its ID, publisher,
URL or package-relative file, version or date, summary and `scope` (`public` or `private`).
Keep private tables outside the playable directory and use a private package.

#### Evidence on a concept card

Use the kickoff's object and judgement goal to choose the deciding rule. Put the following in
`card.knowledge` for each concept you will offer.

| Field | What to write |
| --- | --- |
| `claim` | The part of the rule this concept uses and the conditions under which it applies. |
| `passage` | `sourceId` from `requirements.json.ruleSources`, `revision` equal to the registered version (or date if there is no version), `section` naming the original page, clause, heading or table location, `lines` with the one-based inclusive line range in the local text, and `quote` containing that exact range. |
| `normal`, `contrast` | Two cases, each with a `situation` and `outcome`. Set `contrast.kind` to `boundary` or `misconception`. Choose a contrast that changes the outcome. |
| `consequence` | The change the player can see on the game object or at the result. |
| `shape`, `fit` | A rule shape from the [structure vocabulary](game-design.md) and why both examples fit the chosen object and judgement. Carry them into the template slot or engine rule. |

Use the registered package file for a local source. For a URL, open the cited version and save a
lawfully retained UTF-8 excerpt under `design/sources/`. Add its package-relative path as
`passage.snapshot`, and use the original document's location as `section`. Keep private sources
and excerpts outside the playable directory. Keep the concept evidence and review in the private
working package. Share the two situations, outcomes and visible consequence on the choice card.

Ask a separate reviewer to open the original source from the registration, confirm the version and
location, and explain whether it supports the claim, the ordinary case and the contrast within
their stated limits. Use a distinct `builder` and `reviewer` identity in the concept's
`sourceReview`, plus `verdict` (`supports` when supported) and a `reason`. Use the `digest` printed
by `ga next <dir>` for the reviewed inputs. The tool checks the registration, locator and text
bytes. The reviewer supplies the judgement. A URL response alone establishes no rule support.

### 2. Write the rule table

Keep the internal table in `design/knowledge.json` using the schema. Set `player` to the intended player. Write the `goal` as a decision that gets better over repeated play under a stated condition. Keep shipped `K` IDs stable across rewrites. Use one row per rule.

| Field | What to record |
| --- | --- |
| `id`, `kind`, `statement` | Stable ID such as `K1`. Use `skill` when a decision affects play and `fact` for context. State the condition and what follows in the real domain. |
| `sourceId`, `section`, `boundary`, `boundaryNote` | Cite the registered source and section, page, constraint ID or table column and choose `exact` (matches the source throughout the stated scope), `simplified` (name what was omitted and what causal relationship remains), or `fictionalised` (name the borrowed relationship and the invented value, behaviour or setting). Distinguish real parameters from game tuning. |
| `misconception`, `misconceptionSource` | Name the tempting move and the belief behind it. Prefer evidence from recurring practitioner errors, troubleshooting guides, field observations or incident reports. Write `hypothesised` until observation supports the guess. |
| `dependsOn`, `mechanic` | Reference only rules the decision needs, with `[]` for none. Describe the situation, the action on a world object, the rule's state change, the response players see and the result that state can change. |
| `verification` | For each deciding rule, name the state, replay or property test located by file and case name. |

Give players a low-cost encounter, then vary the cues or combine the rule with another constraint. Let players encounter prerequisites before a combined decision. Where the template has `design/levels.json`, link rule IDs in each relevant beat's `rules` list. Keep exact formulas and citations in design and QA. Put readable prompts and feedback at the place where they help the current action. For a larger game, assign the remaining rule families to jobs, builds, maps or encounters in the release milestones. Record the rule IDs and a representative scenario for each increment.

When adopting a compatible mechanic with an authored fill, keep title, role names, cases and rule parameters in the project content. [Material adoption](materials.md#adopt-into-the-owners-project)

Check citations and local files with `node "$(npx --no-install ga where)/integrations/skills/ga-domain/rule-sources.mjs" <package>`.
Add `--public` when checking a release candidate. The command reports whether it found current
independent source support. A pass on declarations alone describes only the registered references.

### 3. Review what the game does

The domain expert checks the scope and source at clarify, the deciding transitions in the greybox, and the implemented outcomes in the slice. Hand over the rule IDs, citations, claimed boundaries and the actual cases to run.

- Check the source independently. Compare the rule's conditions, exceptions, units and effective date with the implementation. Confirm that the mistake is credible and that the player can see the cues needed to avoid it.
- For each deciding rule, run the normal action path on an ordinary case, an applicable boundary or exception, and the tempting error. Assert the deciding state and the ending or other meaningful consequence. Derive the expected results from the source or independently worked cases. Verifier pattern
- Change one deciding rule in a test copy and replay the same seed and actions. Record the changed state and outcome. Run `npx --no-install ga verify <package> --only groundTruth` for the existing internal comparison between informed play and play that makes the tagged mistake. For author-defined rules, the same seed and actions should verify the changed constraint and its consequences. The policy comparison measures decisions for games with tagged skill rules.
- Keep `qa/source-review.json` in the working package. Use `version: 1`, the current `buildDigest`
  and `runtimeDigest` from verification, and `rules` with one `{ruleId, passage, review}` row for
  every deciding or fixed rule (legacy skill rules included). The passage uses the same format as
  the concept evidence and matches the rule's registered `sourceId` and `section`. Put `builder`,
  `reviewer`, `verdict`, `reason` and `digest` inside each `review`. Run the source check again for the
  expected digest once the rest of the row is ready. If a passage is missing, disputed or unreviewed,
  report the gap at handover. Revisions to the source, rule, playable build or runtime need new review.
- Hand over the source and boundary, the current rule check result, and the scope of any measured
  human learning. For a learning claim, follow the learning record.
  Rule-only projects can use the same rule evidence without running a learning assessment.

Use the same shared rules in the browser and the headless environment. State the agent capability in terms of decisions over a run. Build difficulty around those decisions, keep held-out cases separate, and expose only the evidence a player could see at that point.

See worked rules from eight domains for bounded source claims, shortcuts and playable consequences. For a job or trade brief, the profession map lists each role's shift, hand-offs and visible results.


## Rules that change play across domains

Each row sketches one deciding rule in a different game. IDs are local to that game. The accuracy label covers the stated rule in its scoped simulation. Game targets, scoring and timing belong to the design. A mistake labelled **hypothesised** needs observation before anyone treats it as common in practice. Sources were reviewed on 2026-12-02.

| Rule and practitioner action | Accuracy and scope | Tempting mistake | What happens in play and what to check |
| --- | --- | --- | --- |
| **Cooking, K1.** A baker weighs flour for a recipe. The kitchen in the source measures its reference cup of all-purpose flour at 120 g, and a packed scoop can hold more. | **Simplified.** The bakery sim uses that recipe convention and two authored scoop loads. The loads and allowable deviation are game parameters. | A full cup looks right, so pack it and skip the scale. The test kitchen documents the excess from a packed cup. | The player pours into the mixing bowl. An overweight pour consumes surplus stock and places the batch outside the order's flour spec. Compare weighed and packed pours for the same order, checking actual flour mass, remaining stock and order acceptance. [the baking guide, “How to measure flour the right way”](https://www.kingarthurbaking.com/blog/2023/10/13/how-to-measure-flour) |
| **Logistics, K1.** A dispatch clerk chooses cartons. In the cited carrier calculator, chargeable weight is the greater of actual and dimensional weight. | **Simplified.** The fare uses that comparison with a parcel class and divisor set by the game. Carrier rounding, minimums and surcharges are outside this case. | Pick based on the scale alone because the lighter parcel looks cheaper (**hypothesised**). | A bulky light carton takes the margin off a delivery. The invoice uses dimensional weight for that carton and actual weight for a compact heavy one. Check both sides of the crossover and the equal-weight case. [Carrier calculator for chargeable and volumetric weight](https://www.ups.com/ca/en/supplychain/freight/chargeable-and-volumetric-weight-calculator) |
| **First aid, K1.** A venue response lead coordinates a crew. The cited first-aid guide puts a scene-safety check at the start of its first-aid sequence. | **Simplified.** United States, reviewed 2026-12-02. Synthetic incidents use authored safety flags and abstract coordination. Assessment and treatment are outside this simulation. | Send everyone down the shortest route even when a hazard remains visible (**hypothesised**). | A crew member stops at a blocked access point, while a clear route allows the handoff. Replay the same assignment with the route flagged unsafe and safe. Check crew position and whether the handoff actually occurs. [the first-aid guide, “First Aid Steps,” step 1](https://www.redcross.org/take-a-class/first-aid/performing-first-aid/first-aid-steps) |
| **Retail, K1.** A stock lead receives a new pack size. The traceability standard requires a new retail-unit identifier when the legally required declared net content printed on the pack changes. | **Exact.** The case covers a change in declared content for a retail consumer unit. The stockroom models unit-level identification. | Reuse the old record because the packaging looks familiar (**hypothesised**). | Scan the new pack into the receiving bay. The new ID creates separate stock, so a sale of one size debits that size. Check that 500 g → 450 g rejects the reused ID and that changing the ID keeps the two inventories independent. [Trade-item identifier management standard, §2.3, release 1.1](https://www.gs1.org/sites/default/files/docs/barcodes/GS1_GTIN_Management_Standard.pdf#page=12) |
| **Wildlife, K1.** A reserve steward surveys candidate nest sites. Some cavity-nesting birds use cavities in standing dead trees, and suitable sites vary by species and tree condition. | **Simplified.** The game models nest-site availability for one local group in an authored stand. Habitat availability affects the chance of a sighting. The game supplies the probability and excludes other habitat needs. | Clear every standing dead tree in a low-risk restoration plot because it looks unused (**hypothesised**). | Removing the last suitable cavity removes one class of nest site from that plot. Compare retaining and removing a surveyed cavity tree at the same seed. Assert site availability before checking sightings across a fixed set of seeds. [Forest service field protocol, “A field protocol to monitor cavity-nesting birds,” nest-search examples](https://www.fs.usda.gov/rm/pubs/rmrs_rp044.pdf#page=8) |
| **Electronics, K1.** A bench technician connects two ideal positive resistors in parallel. Their equivalent resistance is the reciprocal of the sum of reciprocal branch resistances. | **Exact.** Fixed DC terminal voltage with ideal wires and resistors. The current range on each job ticket is authored. | Choose a layout assuming the same parts always draw the same current (**hypothesised**). | The bench meter shows the resulting current. At 6 V, two 60 Ω resistors give 200 mA in parallel and 50 mA in series. Run the same job with either layout and check the meter and the job result. [the cited textbook, §10.2, “Resistors in Series and Parallel”](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel) |
| **Contract law, K1.** A buyer replies to a covered offer and changes the price. Under Article 19 of the governing convention, a purported acceptance with a material change is a counter-offer. | **Exact** within this case. The parties and sale are stipulated to fall under the CISG, with the other formation conditions held fixed. The game models the material price-change case. Non-material changes and objection timing under Article 19(2) are outside the case. Regime reviewed 2026-12-02. | Treat an “accepted” heading as proof the deal closed even though the price changed (**hypothesised**). | A revised-price reply keeps the deal open for the other party. An otherwise valid, unchanged acceptance closes it. Replay both replies from the same offer and inspect the contract state before any goods are released. [the trade law convention, CISG, Article 19(1)–(3)](https://uncitral.un.org/sites/default/files/media-documents/uncitral/en/v1056997-cisg-e-book.pdf#page=16) |
| **Farming, K1.** A grower schedules irrigation. Rain and irrigation that infiltrate replenish root-zone water, while evapotranspiration depletes it. | **Fictionalised.** A made-up crop uses invented water units, a compressed weather cycle and a preset stress threshold. The direction of the water balance comes from the source. | Use a fixed watering schedule because yesterday's plot looked fine (**hypothesised**). | During a dry spell, soil reserves cross the stress threshold and harvest quality falls. Pair a fixed schedule with timely irrigation under identical weather. Check depleted reserves, first stress turn and harvest quality. [the irrigation reference Irrigation and Drainage Paper 56, chapter 8, root-zone water balance, equation 85](https://www.fao.org/4/X0490E/x0490e0e.htm) |

The circuit rule table and checks show how an example row maps to the files a domain expert and tester use.


## 职业与岗位地图

把用户说的岗位当作职业活动来做游戏。先跟着一班真实工作走，找到能反复操作的物件、交接对象、业务约束和一次可见的交付。职业在这里以工作流程组织，以超市为例，店长订货、摆货、排班，顾客在场上走、等、买或离开。保鲜期、到货时差、排队和毛利改变经营结果。[从活动推导玩法](game-design.md)

| 职业或岗位 | 日常活动、系统与可见结果 | 商业类型 | Agent 能力 |
| --- | --- | --- | --- |
| 超市店长与零售理货 | 查早班库存、收冷链货、转近效期商品、调整排面与收银，闭店清点。空架和队列使顾客转身。 | 超市经营 | 跨班联合优化补货、陈列、工时与损耗 |
| 餐厅厨师与备餐 | 备料、开火、协调工位、齐菜出餐及清场。每桌的菜须在保温及卫生约束下同时送达。 | 烹饪时间管理、餐厅经营 | 在设备竞争和到单波动下编排多道工序 |
| 仓库拣选与收发 | 扫码收货、上架、拣选、复核和交接。近的货位有时会堵，错批会在下游亮红灯。 | 仓储经营、工厂自动化 | 在时窗和安全约束下协调路径、库位和追溯 |
| 客户服务与呼叫中心 | 听问、核授权、查订单、分级转交并回访。跨渠道记录决定是否重复排队。 | 对话 RPG、客服经营 | 保持多轮工单状态，澄清并按权限闭环 |
| 病房护理岗位 | 核人与记录、巡床观察、复评、通知主管和交班，保证下一班接住未决动作。 | 病房经营、照护调度 | 跨患者与班次管理优先级和责任移交 |
| 电工与设施维护 | 接工单、隔离模型内设备、测虚拟读数、换模块、验收并复位。设施负荷恢复时人流和照明回到原位。 | 维修仿真沙盒 | 用有限测点定位故障并验证恢复 |
| 货车、公交与场内驾驶 | 检车、行车、应对路况，在模拟时窗内完成停靠、交接和休息。 | 驾驶仿真、运输经营 | 在路线、能耗、车辆限制和工时下滚动计划 |
| 种植与农事服务 | 测地、轮作、灌溉、采收和分级装车。不同地块的长势与土壤跨季变化。 | 农场经营 | 在天气不确定下分期分配水、劳力和设备 |
| 渔民与鱼塘运营 | 看风季、水色与鱼情，选点、下竿、起鱼或换水域。栖息地、深度和饵改变渔获。 | 钓鱼、渔场经营 | 用稀疏环境信号更新目标与地点选择 |
| 旅店前台与客房运营 | 核房、办理入住、排清洁、处理换房与晚退。站在大堂观察客人和房态的变化。 | 酒店经营 | 在入住不确定和清洁产能受限时重调资源 |
| 快递末端配送 | 分拨、装车、预约、签收和重投，处理客户临时改时。 | 配送经营、路线解谜 | 在有限重试窗口内完成高可靠交付 |
| 自行车维修 | 试骑复现异响，用虚拟量具标记问题、换件和复测。 | 维修仿真、工坊经营 | 用最少测试区分症状相同的机械问题 |
| 木工与家具安装 | 量房、排料、加工、试装和现场校正。误差累积会在合拢时暴露。 | 制作沙盒、工坊经营 | 在材料限制下规划装配及尺寸误差 |
| 焊装与质检 | 依据虚构工装夹持、安排工序并量测，在反馈中返工或隔离批次。 | 制造仿真、生产链经营 | 跟踪工序与变形，在质量与节拍间调度 |
| 建筑工地班组 | 布置隔离、搬料、搭入模型构件、等待复核并移交下一工种。 | 施工经营、桥梁建造 | 依工序和阶段安全条件协调共享设备 |
| 设备维修调度 | 查异常工单、派工、预留备件，排故后回访。重复停机会把同一备件池耗空。 | 维修经营 | 跨站分配处理窗口和备用件以减少重复失效 |
| 园林与公园养护 | 巡绿地、调浇灌、补植、分时闭园，来客沿仍开放的路段活动。 | 公园经营、生态修复经营 | 在季节与客流波动下做预防性维护 |
| 后厨与零售食品质检 | 按批次收货、查虚拟冷藏记录、隔离、追单与清点。 | 食品经营、调查推理 | 在部分流转信息下追踪与封存问题批次 |
| 公共场馆与活动运营 | 布展、调入口、放行、跟进改期和撤场，来客流线暴露设施瓶颈。 | 活动经营、设施管理 | 在时序依赖与密度约束下分期组织人流 |
| 卖场与社区采购 | 比报价、核交货窗口、替代供应、验收并记账。现场欠货会影响下一期服务。 | 商贸经营、零售经营 | 在价格、交期和质量不确定下分散供货风险 |

整段岗位流程可扩到多店、跨地区或整季。先做一次完整值班。超市切片可以从早班收货开始，让玩家在晚高峰前发现短期冷藏容量不足，重排上架和班组，再从夜间实物盘点、现金和顾客离场看结果。后续加周末、不同店型、供应故障与多店调拨。职业游戏界面使用实际工作现场和角色，简中与英语均能完成同一任务。

在立项时核实当班职责、工具、交接、评价与当地安全边界。把工具简化为能操作、能追溯的场内物件。病房使用合成病例与抽象照护协调，电工和驾驶使用封闭虚拟设施与路线。隐私、授权、工时和安全隔离可直接进入规则验证器。相关专业可联读临床医学、电气、工商管理和物流。

每款职业游戏都同时交付无界面环境。能力卡点明一项可因练习改善的能力。训练任务随机化订单、人员与扰动，按基线实测校准难度，留出新店型、路线、班组组合等任务家族。观察是岗位当时能见到的库存、工单、传感或交接。改变隐藏需求和未来事件检查泄漏。由共享规则核对真正交付、积压、损耗和合规事件，并比较单步追快与跨班规划的成绩。环境契约


## Verify that a rule decides outcomes

A rule test answers whether the simulation implements the cited relationship. The rule-change replay asks whether changing that relationship changes an outcome. The existing internal policy comparison asks whether a player can benefit from acting on the relationship. Keep the three pieces of evidence with check #5, “Real rules decide the outcome.”

### State and outcome

1. Pick a rule ID and the transition that reads it. Fix the starting seed, scenario and actions. Write expected values or invariants from the source or a worked example before running the code.
2. Drive ordinary legal moves through the shared rules via a seeded state check or the headless API. Assert the deciding value or event and the outcome that reads it. Use a tolerance with stated units when the source value or implementation uses floating-point precision.
3. Include an ordinary case, the first value on either side of a threshold or a source exception where applicable, and the tempting mistake. For a broad relationship, test a property across valid inputs. For a stochastic relationship, compare across a fixed seed set and report the sample and spread.
4. In an isolated copy, change or remove just the target rule. Repeat the same seed and legal moves, then record the original and changed state and result. Keep this variant in test data or scratch space so browser play and agent observations use the unchanged rule.

The electronics example checks work orders through `reset`, `step`, `snapshot` and `verify`. K1 references the parallel-resistance formula. Independent fixtures expect results in mA and confirm the bench target is inclusive. With the parallel calculation replaced by the series calculation, the identical 6 V, 60 Ω + 60 Ω job changes from 200 mA / won to 50 mA / lost. The current kernel and environment loader exercise the pattern in `node --test harness/cli/test/domain-ground-truth.test.mjs` from the repo root.

### Internal play comparison

For each deciding row with `kind: "skill"`, expose the legacy action tags `K1:follow` and `K1:violate` on that decision. Tag the move in context and leave neutral moves untagged. The same move can be sound on one job and a mistake on another. Give the informed and misconception policies comparable starts and a real choice between legal moves. Place the rule's effect in the shared simulation and let the policy act on what a player can observe.

Run `node harness/cli/ga.mjs verify <package> --only groundTruth`. Today the `groundTruth` suite measures how often the tagged mistake is offered and chosen, and how the informed and misconception win rates differ. Use its actual thresholds and report the sample. The isolated rule-change replay above supplies the code-level comparison. Where players should carry the decision to a new situation, use another job or layout with the same underlying constraint and new surface cues.

Keep any unresolved conflict, uncovered material exception or failed case in the disposition for check #5.
