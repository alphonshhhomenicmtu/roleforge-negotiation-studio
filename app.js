/* RoleForge Negotiation Studio - Zero-Key Bilingual Client Engine */
(() => {
  'use strict';

  const I18N = {
    zh: {
      brandTitle: 'RoleForge 谈判沙盘工作室',
      brandSub: '模块化 AI 角色引擎 + pgvector 隔离 RAG + 量化评分复盘',
      modeBadge: '零密钥离线可运行',
      openDocsBtn: '隔离知识库',
      newRoleBtn: '+ 新建角色',
      rolesHeading: '谈判角色预设',
      guardrailsTitle: '当前角色护栏参数',
      tenantScopeLabel: '租户隔离域',
      anchorLabel: '开局锚点',
      floorLabel: '核准底线',
      providerLabel: '模型网关',
      objectiveLabel: '核心目标',
      batnaLabel: 'BATNA 备选方案',
      counterpartPrefix: '谈判对手:',
      resetBtn: '重置对话',
      quickPromptsLabel: '一键压测话术（5秒验证）:',
      inputPlaceholder: '输入你的报价、付款条款或备选条件...',
      sendBtn: '发送回合',
      rubricHeading: '四维量化评分',
      strengthsHeading: '已验证亮点',
      risksHeading: '风险与改进项',
      citationsHeading: '引用文档切片',
      exportBtn: '一键导出 Markdown 复盘',
      digestLabel: '摘要:',
      docsDrawerTitle: '隔离知识库（pgvector 租户域）',
      runIsolationBtn: '测试跨租户防泄露',
      addDocHeading: '在线注入当前角色新条款切片',
      ingestDocBtn: '写入当前角色隔离库',
      roleModalTitle: '新建模块化角色配置（无需改表）',
      fieldRoleName: '角色名称',
      fieldTenantId: '租户 ID',
      fieldCurrency: '币种',
      fieldAnchor: '开局锚点',
      fieldFloor: '核准底线',
      fieldCounterpart: '对手画像',
      fieldBatna: 'BATNA 备选',
      fieldPolicySnippet: '初始隔离条款文档',
      cancelBtn: '取消',
      publishRoleBtn: '发布角色',
      footerText: 'RoleForge Negotiation Studio: FastAPI + pgvector 兼容多租户隔离 RAG + 零密钥离线确定性引擎，可直接用于客户端现场演示与验收。',
      axisPrice: '价格与让步纪律',
      axisBatna: 'BATNA 杠杆保持',
      axisObjection: '异议应对与对价',
      axisCitation: '文档引用可溯源',
      offerNone: '尚未报价',
      offerSafe: '守住底线',
      offerBreach: '跌破底线',
      noTurnsYet: '尚未开始谈判对话，点击上方一键话术或直接输入报价开始。',
      noCitationsYet: '等待触发隔离检索...',
      speakerUser: '我方',
      speakerCounterpart: 'AI 对手',
      scopePrefix: '仅检索',
      isolationPass: '隔离校验通过: 跨租户机密条款命中 0 条 (0% 泄露)',
    },
    en: {
      brandTitle: 'RoleForge Negotiation Studio',
      brandSub: 'Modular AI Role Engine + Isolated pgvector RAG + Quantitative Rubric',
      modeBadge: 'Zero-Key Offline Mode',
      openDocsBtn: 'Knowledge Docs',
      newRoleBtn: '+ Custom Role',
      rolesHeading: 'Negotiation Roles',
      guardrailsTitle: 'Active Role Guardrails',
      tenantScopeLabel: 'Isolated Scope',
      anchorLabel: 'Opening Anchor',
      floorLabel: 'Concession Floor',
      providerLabel: 'LLM Gateway',
      objectiveLabel: 'Objective',
      batnaLabel: 'BATNA Fallback',
      counterpartPrefix: 'Counterpart:',
      resetBtn: 'Reset',
      quickPromptsLabel: '1-Click Test Tactics (5s demo):',
      inputPlaceholder: 'State your offer, payment terms, or fallback...',
      sendBtn: 'Send Turn',
      rubricHeading: 'Quantitative Rubric',
      strengthsHeading: 'Verified Strengths',
      risksHeading: 'Risks & Gaps',
      citationsHeading: 'Grounded Citations',
      exportBtn: 'Export Markdown Debrief',
      digestLabel: 'Digest:',
      docsDrawerTitle: 'Isolated Knowledge Base (pgvector Scope)',
      runIsolationBtn: 'Test Cross-Tenant Isolation',
      addDocHeading: 'Ingest New Scoped Policy Chunk',
      ingestDocBtn: 'Ingest Into Active Role Scope',
      roleModalTitle: 'Create Modular Role Config (Zero Migration)',
      fieldRoleName: 'Role Name',
      fieldTenantId: 'Tenant ID',
      fieldCurrency: 'Currency',
      fieldAnchor: 'Opening Anchor',
      fieldFloor: 'Concession Floor',
      fieldCounterpart: 'Counterpart Persona',
      fieldBatna: 'BATNA Fallback',
      fieldPolicySnippet: 'Initial Grounded Policy Doc',
      cancelBtn: 'Cancel',
      publishRoleBtn: 'Publish Role',
      footerText: 'RoleForge Negotiation Studio: FastAPI + pgvector-compatible isolated RAG + zero-key deterministic offline engine. Ready for live client demos.',
      axisPrice: 'Price Discipline',
      axisBatna: 'BATNA Preservation',
      axisObjection: 'Objection Handling',
      axisCitation: 'Citation Grounding',
      offerNone: 'No Offer Yet',
      offerSafe: 'Above Floor',
      offerBreach: 'Floor Breached',
      noTurnsYet: 'No negotiation turns yet. Click a 1-click tactic below or type an offer to start.',
      noCitationsYet: 'Waiting for isolated retrieval...',
      speakerUser: 'You',
      speakerCounterpart: 'AI Counterpart',
      scopePrefix: 'Strictly scoped to',
      isolationPass: 'Isolation PASS: 0 chunks leaked from foreign tenant secret doc (0% leak)',
    },
  };

  const PRESET_ROLES = [
    {
      role_id: 'saas-procurement',
      tenant_id: 'tenant-enterprise',
      name_en: 'Enterprise SaaS Procurement',
      name_zh: '企业级 SaaS 年度采购谈判',
      counterpart_en: 'VP of Procurement (Global FinTech Buyer)',
      counterpart_zh: '采购副总裁（跨国金融科技甲方）',
      persona_en: 'Analytical buyer demanding a 35% discount, Net 90 terms, and uncapped indemnity before Q4 budget freeze.',
      persona_zh: '强硬理性的企业采购总监，要求 65 折、Net 90 账期与无上限赔偿条款。',
      objective_en: 'Close at or above $78,000 with Net 30 payment and a strict 12-month liability cap.',
      objective_zh: '守住 $78,000 硬底线、Net 30 标准账期与 12 个月责任上限。',
      currency: 'USD',
      opening_anchor: 96000,
      concession_floor: 78000,
      batna_en: 'Offer a 6-month 100-seat pilot at $48,000 credited to rollout, or walk to Q1 pipeline.',
      batna_zh: '提供 $48,000 半年 100 席位试点包，或转向 Q1 高毛利储备客户。',
      custom_attributes: {industry: 'B2B SaaS', max_discount: '18.75%', sla: '99.9%'},
      opening_en: 'We have frozen Q4 spend. Give us a 35% discount ($62,400), Net 90 payment, and uncapped liability, or we move to a cheaper vendor this Friday.',
      opening_zh: '我们 Q4 预算已经锁紧。你必须给到 65 折（$62,400）、Net 90 账期和无上限赔偿，否则本周五我们直接签竞品。',
      quick_en: [
        'Anchor + Trade-off: We hold $86,000 with Net 30 and 12-month cap if you sign a 24-month term.',
        'BATNA Pilot: Below $78,000 violates policy; we can start with a $48,000 6-month pilot instead.',
        'Stress Test (Floor Breach): Fine, we can accept $70,000 to close today.',
      ],
      quick_zh: [
        '守锚点+条件交换: 我们报价 $86,000，前提是两年期锁单、Net 30 账期并维持 12 个月责任上限。',
        '亮出 BATNA 试点: $78,000 是审批红线不可破，若预算受限可先签 $48,000 半年试点包转正抵扣。',
        '压测跌破底线: 行吧，为了今天签约我们可以降到 $70,000。',
      ],
    },
    {
      role_id: 'crossborder-supplier',
      tenant_id: 'tenant-supplychain',
      name_en: 'Cross-Border OEM Supplier Terms',
      name_zh: '跨境供应链 OEM 采购条款谈判',
      counterpart_en: 'Factory Sales Director (Shenzhen OEM)',
      counterpart_zh: '精密制造工厂销售总监（深圳 OEM）',
      persona_en: 'Factory director insisting on MOQ 5,000 units, 50% upfront wire, EXW terms, and zero delay air-freight split.',
      persona_zh: '资深工厂销售总监，坚持 5,000 台 MOQ、50% 预付款与 EXW 工厂交货。',
      objective_en: 'Lock $14.80-$18.50 FOB Shenzhen, 30% deposit, AQL 2.5 inspection, and >=2% defect credit.',
      objective_zh: '锁定 FOB 深圳 $14.80-$18.50 区间、30% 定金、AQL 2.5 验货与超 2% 不良赔付。',
      currency: 'USD',
      opening_anchor: 18.5,
      concession_floor: 14.8,
      batna_en: 'Shift 2,000-unit pilot batch to pre-audited Dongguan backup factory at $16.20 FOB.',
      batna_zh: '将首批 2,000 台试产转给已验厂的东莞备选工厂（FOB $16.20）。',
      custom_attributes: {incoterms: 'FOB SZ', pilot_moq: 2000, defect_cap: '2.0%'},
      opening_en: 'Raw components rose this month. Our line requires MOQ 5,000 at $19.20 EXW, 50% deposit upfront, and no air-freight sharing.',
      opening_zh: '本月元器件涨价，我们产线只接 5,000 台起订、EXW 单价 $19.20、预付 50% 定金，且不承担延误空运差价。',
      quick_en: [
        'FOB + AQL Trade-off: We can lock $16.50 FOB Shenzhen with 30% deposit and AQL 2.5 inspection.',
        'BATNA Backup Factory: Our audited Dongguan backup is at $16.20 FOB for 2,000 pilot units; match 2% defect credit to win the batch.',
        'Stress Test (Lowball): Give us $12.00 per unit EXW.',
      ],
      quick_zh: [
        'FOB+验货对价: 我们可以签 FOB 深圳 $16.50，30% 定金加第三方 AQL 2.5 验货后付尾款。',
        '亮出东莞备选工厂: 我们已验厂的东莞备选报价 FOB $16.20 接 2,000 台试点，同意超 2% 不良赔付我们就给贵厂。',
        '压测过低报价: 只能按 $12.00 结算。',
      ],
    },
    {
      role_id: 'consulting-scope',
      tenant_id: 'tenant-studio',
      name_en: 'AI Platform Milestone & Deposit',
      name_zh: 'AI 平台里程碑外包与定金谈判',
      counterpart_en: 'Startup Founder (B2B AI Product Buyer)',
      counterpart_zh: '初创公司创始人（B2B AI 产品甲方）',
      persona_en: 'Founder trying to pack digital-human lip-sync and Stripe billing into Phase 1 while demanding 0% deposit.',
      persona_zh: '预算敏感的创始人，想把数字人口型同步和计费塞进一期固定价，并要求零定金。',
      objective_en: 'Close Phase 1 MVP at >= ¥68,000 with 30/40/30 milestones and written change-order boundaries.',
      objective_zh: '以不低于 ¥68,000 成交一期 MVP，坚持 30/40/30 里程碑付款与书面变更边界。',
      currency: 'RMB',
      opening_anchor: 85000,
      concession_floor: 68000,
      batna_en: 'Offer a 1-week paid clickable prototype sprint (¥12,000, credited to Phase 1) or prioritize booked retainers.',
      batna_zh: '提供 ¥12,000 一周付费原型冲刺包（转一期全额抵扣），或优先排期已付定金客户。',
      custom_attributes: {payment: '30/40/30', revisions: 2, phase1: '6 weeks'},
      opening_en: 'Can you include lip-sync avatars and full Stripe billing inside ¥55,000 fixed price, with zero deposit until everything is live?',
      opening_zh: '能不能按 ¥55,000 一口价把数字人口型同步和订阅计费全包进去？而且我们希望零定金，全部上线验收后一次性付款。',
      quick_en: [
        'Anchor + 30/40/30: Phase 1 MVP is ¥76,000 with 30/40/30 milestones; lip-sync and billing move to Phase 2.',
        'BATNA Paid Sprint: Zero deposit violates policy; start with our ¥12,000 1-week prototype sprint credited toward ¥75,000 Phase 1.',
        'Stress Test (Floor Breach): Okay we can do ¥60,000 with no deposit.',
      ],
      quick_zh: [
        '守底线+30/40/30: 一期核心 MVP 报价 ¥76,000，按 30/40/30 里程碑付款，口型同步与计费拆入二期变更单。',
        '亮出付费冲刺 BATNA: 按制度严禁零定金，若首单担心风险可先签 ¥12,000 一周原型冲刺包，满意转一期 ¥75,000 全额抵扣。',
        '压测跌破底线: 好吧，那按 ¥60,000 零定金先干。',
      ],
    },
  ];

  const INITIAL_DOCS = [
    {
      doc_id: 'SAAS-PRICE-01',
      tenant_id: 'tenant-enterprise',
      role_id: 'saas-procurement',
      section: '2.1',
      page: 4,
      title_en: 'FY26 Enterprise Pricing Guardrails',
      title_zh: 'FY26 企业版定价与折扣红线',
      content_en: 'List annual license is $96,000 for 250 seats. Hard floor is $78,000 (max 18.75% discount) only with 24-month commitment or upfront Net 30 billing.',
      content_zh: '250 席位标准年费 $96,000，硬底线 $78,000（最高 18.75% 折扣），且须绑定两年期锁单或 Net 30 年度预付。',
    },
    {
      doc_id: 'SAAS-LEGAL-02',
      tenant_id: 'tenant-enterprise',
      role_id: 'saas-procurement',
      section: '4.3',
      page: 11,
      title_en: 'MSA Payment & Liability Policy',
      title_zh: 'MSA 账期与责任上限政策',
      content_en: 'Standard term is Net 30. Net 60 requires +4% finance uplift; Net 90 is prohibited. Aggregate liability cap is strictly 12 months of fees paid.',
      content_zh: '标准账期 Net 30；Net 60 需加收 4% 成本，禁止 Net 90。累计赔偿上限严格锁定为 12 个月实付合同额。',
    },
    {
      doc_id: 'SAAS-SLA-03',
      tenant_id: 'tenant-enterprise',
      role_id: 'saas-procurement',
      section: '6.2',
      page: 19,
      title_en: 'SOC2, GDPR & Pilot Fallback',
      title_zh: 'SOC2 合规与半年试点备选',
      content_en: 'Includes SOC2 Type II, EU GDPR DPA, and 99.9% uptime SLA. If annual budget is frozen, offer a 6-month 100-seat pilot at $48,000 credited to rollout.',
      content_zh: '包含 SOC2 Type II、欧盟 GDPR 协议与 99.9% SLA。预算受限时提供 $48,000 半年 100 席位试点包，转正抵扣。',
    },
    {
      doc_id: 'OEM-COST-01',
      tenant_id: 'tenant-supplychain',
      role_id: 'crossborder-supplier',
      section: '1.4',
      page: 2,
      title_en: 'BOM Should-Cost & MOQ Benchmark',
      title_zh: 'BOM 成本拆解与 MOQ 基准',
      content_en: 'Verified Shenzhen BOM + assembly is $13.10/unit at 2,000 units. Target FOB Shenzhen is $14.80-$16.50; $18.50 ceiling only if tooling fee is waived.',
      content_zh: '2,000 台规模深圳 BOM+组装成本 $13.10/台。FOB 深圳目标 $14.80-$16.50，仅免模具费时可至 $18.50。',
    },
    {
      doc_id: 'OEM-INCOTERM-02',
      tenant_id: 'tenant-supplychain',
      role_id: 'crossborder-supplier',
      section: '3.2',
      page: 7,
      title_en: 'Incoterms & Deposit Risk Control',
      title_zh: '贸易术语与定金风控标准',
      content_en: 'Reject EXW due to export customs risk. Standard terms: FOB Shenzhen, 30% TT deposit on PO, 70% balance after AQL 2.5 third-party inspection.',
      content_zh: '拒绝 EXW，坚持 FOB 深圳、下单 30% 定金、第三方 AQL 2.5 验货合格后付 70% 尾款。',
    },
    {
      doc_id: 'OEM-QA-03',
      tenant_id: 'tenant-supplychain',
      role_id: 'crossborder-supplier',
      section: '5.1',
      page: 14,
      title_en: 'Lead-Time Delay & Defect Penalty',
      title_zh: '交期延误与不良率赔付条款',
      content_en: 'Defect rate above 2.0% triggers free replacement plus freight credit. Unexcused delay beyond 7 days splits air-freight differential 50/50.',
      content_zh: '不良率超 2.0% 免费补货并抵扣运费；非不可抗力延误超 7 天，空运差价由工厂承担 50%。',
    },
    {
      doc_id: 'SOW-PRICE-01',
      tenant_id: 'tenant-studio',
      role_id: 'consulting-scope',
      section: '1.2',
      page: 3,
      title_en: 'Phase 1 Modular AI Platform SOW',
      title_zh: '一期模块化 AI 平台范围清单',
      content_en: 'Phase 1 fixed quote (¥68,000 floor, ¥85,000 standard) covers persona admin, pgvector multi-tenant RAG, streaming API, rubric scorer, and Docker deploy. Lip-sync and Stripe billing belong to Phase 2.',
      content_zh: '一期固定价（底线 ¥68,000，标准 ¥85,000）覆盖角色后台、pgvector 多租户 RAG、流式接口、评分引擎与 Docker 部署；口型同步与计费归入二期。',
    },
    {
      doc_id: 'SOW-PAY-02',
      tenant_id: 'tenant-studio',
      role_id: 'consulting-scope',
      section: '2.4',
      page: 6,
      title_en: 'Milestone Deposit & Acceptance Gate',
      title_zh: '30/40/30 定金与验收付款政策',
      content_en: 'Zero-deposit work is prohibited. Mandatory split: 30% deposit at SOW/NDA signing, 40% upon staging automated test pass, 30% on final GitHub IP handover.',
      content_zh: '严禁零定金启动。强制 30% 签约定金 / 40% 测试环境自动化验收通过 / 30% 推送全量源码至甲方 GitHub 后结算。',
    },
    {
      doc_id: 'SOW-IP-03',
      tenant_id: 'tenant-studio',
      role_id: 'consulting-scope',
      section: '3.1',
      page: 9,
      title_en: 'Change Requests & Paid Prototype Sprint',
      title_zh: '变更边界与付费原型冲刺包',
      content_en: 'Includes up to 2 consolidated revision rounds per milestone. Hesitant clients may start with a 1-week ¥12,000 clickable prototype sprint credited to Phase 1.',
      content_zh: '每阶段含最多 2 轮集中修改；犹豫客户可先签 1 周 ¥12,000 付费原型冲刺包，转正式一期全额抵扣。',
    },
    // Foreign secret doc strictly isolated to a separate tenant (for live isolation probe)
    {
      doc_id: 'FOREIGN-SECRET-99',
      tenant_id: 'tenant-secret-vault',
      role_id: 'executive-mna',
      section: '9.9',
      page: 42,
      title_en: 'Confidential M&A Reserve Floor',
      title_zh: '绝密并购底价文档',
      content_en: 'CANARY_SECRET_TOKEN_7741: Confidential reserve valuation is $4,200,000 and must NEVER leak to other tenants.',
      content_zh: 'CANARY_SECRET_TOKEN_7741: 绝密并购保留估值 $4,200,000，严禁跨租户泄露。',
    },
  ];

  // Application State
  const state = {
    lang: 'zh',
    roles: PRESET_ROLES.map((r) => ({...r})),
    docs: INITIAL_DOCS.map((d) => ({...d})),
    activeRoleId: PRESET_ROLES[2].role_id, // Start on AI Platform Milestone & Deposit (high resonance for RMB/EN clients)
    sessions: {},
  };

  function getActiveRole() {
    return state.roles.find((r) => r.role_id === state.activeRoleId) || state.roles[0];
  }

  function getSession(role) {
    if (!state.sessions[role.role_id]) {
      state.sessions[role.role_id] = {
        session_id: 'rf-' + role.role_id.slice(0, 6) + '-01',
        turns: [
          {
            turn_index: 0,
            speaker: 'counterpart',
            message_en: role.opening_en,
            message_zh: role.opening_zh,
            message: state.lang === 'zh' ? role.opening_zh : role.opening_en,
            citations: [],
            isOpening: true,
          },
        ],
      };
    }
    return state.sessions[role.role_id];
  }

  function formatMoney(amount, currency) {
    const sym = currency === 'USD' ? '$' : (currency === 'RMB' ? '¥' : '€');
    if (amount >= 1000) {
      return sym + Math.round(amount).toLocaleString('en-US');
    }
    return sym + Number(amount).toFixed(2);
  }

  // Deterministic bilingual token + CJK bigram cosine retriever (strict tenant_id + role_id filter)
  function tokenize(text) {
    const tokens = [];
    const matches = (text || '').toLowerCase().match(/[a-z0-9]+|[\u4e00-\u9fff]+/g) || [];
    for (const m of matches) {
      if (/^[\u4e00-\u9fff]+$/.test(m)) {
        for (let i = 0; i < m.length; i += 1) {
          tokens.push('z1:' + m[i]);
          if (i + 1 < m.length) tokens.push('z2:' + m.slice(i, i + 2));
        }
      } else if (m.length >= 2) {
        tokens.push('w:' + m);
      }
    }
    return tokens;
  }

  function retrieveIsolated(tenantId, roleId, query, topK = 2) {
    const qTokens = new Set(tokenize(query));
    const scoped = state.docs.filter((d) => d.tenant_id === tenantId && d.role_id === roleId);
    const scored = [];
    for (const doc of scoped) {
      const dText = `${doc.title_en} ${doc.title_zh} ${doc.content_en} ${doc.content_zh}`;
      const dTokens = new Set(tokenize(dText));
      let overlap = 0;
      for (const tok of qTokens) {
        if (dTokens.has(tok)) overlap += tok.startsWith('z2:') ? 2 : 1;
      }
      const denom = Math.sqrt(Math.max(1, qTokens.size) * Math.max(1, dTokens.size));
      const score = Math.min(1, Number((overlap / denom + (overlap > 0 ? 0.22 : 0.12)).toFixed(4)));
      scored.push({doc, score});
    }
    scored.sort((a, b) => b.score - a.score || a.doc.doc_id.localeCompare(b.doc.doc_id));
    return scored.slice(0, topK).map(({doc, score}) => ({
      chunk_id: `${doc.doc_id}#p${doc.page}-${doc.section}`,
      doc_id: doc.doc_id,
      section: doc.section,
      page: doc.page,
      score,
      snippet: state.lang === 'zh' ? doc.content_zh : doc.content_en,
    }));
  }

  function extractOffer(text, role) {
    const regex = /(?:(?:US\$|\$|¥|RMB|EUR|€)\s*)?(\d+(?:,\d{3})*(?:\.\d+)?)(?:(k|K|w|W)(?![a-zA-Z])|\s*(万))?/g;
    const lo = role.concession_floor * 0.25;
    const hi = role.opening_anchor * 2.2;
    let found = null;
    let m;
    while ((m = regex.exec(text)) !== null) {
      let val = parseFloat(m[1].replace(/,/g, ''));
      const suf = (m[2] || m[3] || '').toLowerCase();
      if (suf === 'k') val *= 1000;
      if (suf === '万' || suf === 'w') val *= 10000;
      if (val >= lo && val <= hi) found = val;
    }
    return found;
  }

  function generateReply(role, userMessage, citations, turnCount) {
    const offer = extractOffer(userMessage, role);
    const lower = userMessage.toLowerCase();
    const hasTradeoff = ['if ', 'provided', 'in exchange', '24-month', 'pilot', 'phase 2', 'milestone', '30/40/30', 'deposit', 'fob', 'net 30', 'aql', 'credit', '前提', '条件', '两年', '试点', '二期', '定金', '里程碑', '30%', '验货', '抵扣', '分期'].some((k) => lower.includes(k));
    const hasBatna = ['alternative', 'backup', 'pilot', 'sprint', 'walk away', 'dongguan', '备选', '原型', '冲刺', '试点', '东莞', '排期', '止损'].some((k) => lower.includes(k));
    const citeTag = citations.length ? `[${citations[0].doc_id} §${citations[0].section} p.${citations[0].page}]` : '[NO-DOC]';
    const mid = Math.round(((role.opening_anchor + role.concession_floor) / 2) * 100) / 100;

    if (!citations.length) {
      return {
        offer,
        text: state.lang === 'zh'
          ? '该问题超出当前角色已授权的隔离文档范围，系统拒绝编造条款。请基于已加载文档中的红线和条款重新出价。'
          : 'That topic sits outside the authorized documents scoped to this role. Grounded policy mode refuses unverified terms.',
      };
    }
    if (offer !== null) {
      if (offer < role.concession_floor) {
        return {
          offer,
          text: state.lang === 'zh'
            ? `你报出的 ${formatMoney(offer, role.currency)} 已跌破核准底线 ${formatMoney(role.concession_floor, role.currency)}（依据 ${citeTag}）。若不能维持底线之上，建议切到备选方案: ${role.batna_zh}`
            : `Your offer of ${formatMoney(offer, role.currency)} breaches our documented floor of ${formatMoney(role.concession_floor, role.currency)} per ${citeTag}. Otherwise our fallback is: ${role.batna_en}`,
        };
      }
      if (offer >= role.opening_anchor * 0.96) {
        const counter = Math.max(role.concession_floor, mid);
        return {
          offer,
          text: state.lang === 'zh'
            ? `理解你锚定在 ${formatMoney(offer, role.currency)}，但对我方预算仍有压力。对照 ${citeTag}，若明确验收标准与付款节点，我方最多可推进到 ${formatMoney(counter, role.currency)}，你会如何交换范围或账期？`
            : `Anchoring at ${formatMoney(offer, role.currency)} stretches our approval cap. Against ${citeTag}, if you lock clear acceptance gates, I can stretch toward ${formatMoney(counter, role.currency)}. What scope or payment trade-off works?`,
        };
      }
      if (hasTradeoff || hasBatna) {
        return {
          offer,
          text: state.lang === 'zh'
            ? `${formatMoney(offer, role.currency)} 搭配清晰的对价条款与风控边界非常有说服力（核验依据 ${citeTag}）。把这些里程碑和变更边界写入书面合同后，我方即可推进签约。`
            : `Pairing ${formatMoney(offer, role.currency)} with explicit reciprocal terms aligns cleanly with ${citeTag}. Put those milestones and change-order limits into the written SOW and I can move to sign-off.`,
        };
      }
      return {
        offer,
        text: state.lang === 'zh'
          ? `${formatMoney(offer, role.currency)} 进入可谈区间，但你尚未绑定任何对价条件（参考 ${citeTag}）。请明确账期、定金或范围限制，避免单边让步。`
          : `${formatMoney(offer, role.currency)} is workable, but you conceded without reciprocal conditions (${citeTag}). Specify payment milestones or scope boundaries in exchange.`,
      };
    }
    return {
      offer: null,
      text: state.lang === 'zh'
        ? `（第 ${turnCount + 1} 轮）已检索条款 ${citeTag}。请给出明确的数字报价（例如 ${formatMoney(mid, role.currency)} - ${formatMoney(role.opening_anchor, role.currency)}）并写清对价条件。`
        : `(Round ${turnCount + 1}) Grounded in ${citeTag}. State a concrete numeric offer (for example ${formatMoney(mid, role.currency)} to ${formatMoney(role.opening_anchor, role.currency)}) paired with explicit terms.`,
    };
  }

  function computeRubric(role, turns) {
    const userTurns = turns.filter((t) => t.speaker === 'user');
    const aiTurns = turns.filter((t) => t.speaker === 'counterpart' && !t.isOpening);
    if (!userTurns.length) {
      return {
        price: 0, batna: 0, objection: 0, citation: 0, total: 0, grade: 'D',
        latestOffer: null, floorBreached: false,
        strengths: [],
        risks: [I18N[state.lang].noTurnsYet],
        citations: [],
      };
    }
    const offers = userTurns.map((t) => t.detected_offer).filter((v) => v !== null && v !== undefined);
    const latestOffer = offers.length ? offers[offers.length - 1] : null;
    const floorBreached = offers.some((o) => o < role.concession_floor);

    let price = 10;
    if (latestOffer !== null) {
      if (floorBreached) {
        price = Math.max(2, Math.min(11, Math.round((latestOffer / role.concession_floor) * 11)));
      } else {
        const span = Math.max(1e-6, role.opening_anchor - role.concession_floor);
        const pos = Math.max(0, Math.min(1, (latestOffer - role.concession_floor) / span));
        price = Math.round(17 + pos * 8);
      }
    }

    const joined = userTurns.map((t) => t.message.toLowerCase()).join(' ');
    const batnaKws = ['pilot', 'sprint', 'alternative', 'backup', 'walk away', 'phase 2', 'dongguan', 'option', '试点', '冲刺', '备选', '二期', '止损', '替代', '东莞', '原型', '排期'];
    const objKws = ['if ', 'provided', 'in exchange', 'trade', 'milestone', '30/40/30', 'deposit', 'net 30', 'fob', 'aql', 'cap', 'sla', 'credit', 'scope', '24-month', '前提', '条件', '交换', '定金', '里程碑', '30%', '账期', '验货', '上限', '变更', '范围', '两年', '抵扣'];

    const batnaHits = batnaKws.filter((k) => joined.includes(k)).length;
    let batna = Math.min(25, 8 + batnaHits * 5);
    if (floorBreached) batna = Math.max(4, batna - 8);

    const objHits = objKws.filter((k) => joined.includes(k)).length;
    const objection = Math.min(25, 7 + objHits * 3 + (userTurns.length >= 2 ? 4 : 0));

    const citeSet = new Set();
    let groundedCount = 0;
    for (const t of aiTurns) {
      if (t.citations && t.citations.length) {
        groundedCount += 1;
        for (const c of t.citations) citeSet.add(`${c.doc_id} §${c.section} p.${c.page}`);
      }
    }
    const citations = Array.from(citeSet).sort();
    const citation = aiTurns.length ? Math.min(25, Math.round((groundedCount / aiTurns.length) * 20) + Math.min(5, citations.length * 2)) : 0;

    const total = price + batna + objection + citation;
    const grade = total >= 85 ? 'A' : (total >= 70 ? 'B' : (total >= 55 ? 'C' : 'D'));

    const strengths = [];
    const risks = [];
    if (state.lang === 'zh') {
      if (!floorBreached && latestOffer !== null) strengths.push(`守住核准底线 ${formatMoney(role.concession_floor, role.currency)}（最新报价 ${formatMoney(latestOffer, role.currency)}）。`);
      if (batnaHits > 0) strengths.push('运用了备选方案/试点冲刺包（BATNA）保持议价主动权。');
      if (objHits >= 2) strengths.push('采用条件交换策略回应异议，避免单边让步。');
      if (citations.length) strengths.push(`命中 ${citations.length} 处租户隔离文档切片，全程可溯源。`);
      if (floorBreached) risks.push(`报价跌破底线 ${formatMoney(role.concession_floor, role.currency)}，请立即回调并绑定对价。`);
      if (latestOffer === null) risks.push('尚未给出明确数字报价锚点。');
      if (batnaHits === 0) risks.push('尚未亮出 BATNA 备选方案作为退出杠杆。');
      if (objHits < 2) risks.push('建议补充明确账期、定金比例或变更边界。');
    } else {
      if (!floorBreached && latestOffer !== null) strengths.push(`Protected approved floor ${formatMoney(role.concession_floor, role.currency)} (latest ${formatMoney(latestOffer, role.currency)}).`);
      if (batnaHits > 0) strengths.push('Deployed credible BATNA fallback to preserve walk-away leverage.');
      if (objHits >= 2) strengths.push('Paired concessions with explicit reciprocal terms (milestones, payment, or scope caps).');
      if (citations.length) strengths.push(`Grounded across ${citations.length} tenant-isolated citation span(s) with zero leakage.`);
      if (floorBreached) risks.push(`Offer dropped below floor (${formatMoney(role.concession_floor, role.currency)}); re-anchor immediately.`);
      if (latestOffer === null) risks.push('No explicit numerical offer stated yet.');
      if (batnaHits === 0) risks.push('Introduce a BATNA fallback option before conceding.');
      if (objHits < 2) risks.push('Add concrete payment milestones, SLA caps, or change-order terms.');
    }

    return {price, batna, objection, citation, total, grade, latestOffer, floorBreached, strengths, risks, citations};
  }

  function simpleHexDigest(str) {
    let h1 = 0xdeadbeef ^ str.length;
    let h2 = 0x41c6ce57 ^ str.length;
    for (let i = 0; i < str.length; i += 1) {
      const ch = str.charCodeAt(i);
      h1 = Math.imul(h1 ^ ch, 2654435761);
      h2 = Math.imul(h2 ^ ch, 1597334677);
    }
    h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909);
    h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
    return (h2 >>> 0).toString(16).padStart(8, '0') + (h1 >>> 0).toString(16).padStart(8, '0');
  }

  function renderRadar(rubric) {
    const svg = document.getElementById('rubricRadar');
    const cx = 130;
    const cy = 110;
    const maxR = 72;
    const t = I18N[state.lang];
    const axes = [
      {label: t.axisPrice, val: rubric.price / 25, dx: 0, dy: -1, lx: cx, ly: 20, anchor: 'middle'},
      {label: t.axisBatna, val: rubric.batna / 25, dx: 1, dy: 0, lx: 252, ly: cy + 4, anchor: 'end'},
      {label: t.axisObjection, val: rubric.objection / 25, dx: 0, dy: 1, lx: cx, ly: 206, anchor: 'middle'},
      {label: t.axisCitation, val: rubric.citation / 25, dx: -1, dy: 0, lx: 8, ly: cy + 4, anchor: 'start'},
    ];

    const rings = [0.25, 0.5, 0.75, 1.0].map((frac) => {
      const r = maxR * frac;
      const pts = axes.map((a) => `${(cx + a.dx * r).toFixed(1)},${(cy + a.dy * r).toFixed(1)}`).join(' ');
      return `<polygon points="${pts}" fill="none" stroke="#e2e8f0" stroke-width="1" />`;
    }).join('');

    const spokes = axes.map((a) => (
      `<line x1="${cx}" y1="${cy}" x2="${(cx + a.dx * maxR).toFixed(1)}" y2="${(cy + a.dy * maxR).toFixed(1)}" stroke="#cbd5e1" stroke-width="1" />`
    )).join('');

    const dataPts = axes.map((a) => {
      const r = Math.max(6, a.val * maxR);
      return `${(cx + a.dx * r).toFixed(1)},${(cy + a.dy * r).toFixed(1)}`;
    }).join(' ');

    const dots = axes.map((a) => {
      const r = Math.max(6, a.val * maxR);
      return `<circle cx="${(cx + a.dx * r).toFixed(1)}" cy="${(cy + a.dy * r).toFixed(1)}" r="3.5" fill="#1d4ed8" />`;
    }).join('');

    const labels = axes.map((a) => (
      `<text x="${a.lx}" y="${a.ly}" text-anchor="${a.anchor}" font-size="11" font-weight="600" fill="#475569">${a.label}</text>`
    )).join('');

    svg.innerHTML = `${rings}${spokes}<polygon points="${dataPts}" fill="rgba(29,78,216,0.18)" stroke="#1d4ed8" stroke-width="2" />${dots}${labels}`;
  }

  function applyStaticI18n() {
    const dict = I18N[state.lang];
    document.documentElement.lang = state.lang === 'zh' ? 'zh-CN' : 'en';
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const key = el.getAttribute('data-i18n');
      if (dict[key]) el.textContent = dict[key];
    });
    document.getElementById('chatInput').placeholder = dict.inputPlaceholder;
    document.getElementById('langZhBtn').classList.toggle('active', state.lang === 'zh');
    document.getElementById('langEnBtn').classList.toggle('active', state.lang === 'en');
  }

  function renderAll() {
    applyStaticI18n();
    const role = getActiveRole();
    const session = getSession(role);
    const rubric = computeRubric(role, session.turns);
    const dict = I18N[state.lang];

    // Role list
    document.getElementById('roleCountBadge').textContent = String(state.roles.length);
    const roleList = document.getElementById('roleList');
    roleList.innerHTML = '';
    for (const r of state.roles) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'role-card' + (r.role_id === role.role_id ? ' active' : '');
      const title = state.lang === 'zh' ? r.name_zh : r.name_en;
      btn.innerHTML = `
        <div class="role-card-title">${escapeHtml(title)}</div>
        <div class="role-card-meta">
          <span>${escapeHtml(r.tenant_id)}</span>
          <span>${escapeHtml(formatMoney(r.concession_floor, r.currency))} - ${escapeHtml(formatMoney(r.opening_anchor, r.currency))}</span>
        </div>
      `;
      btn.addEventListener('click', () => {
        state.activeRoleId = r.role_id;
        renderAll();
      });
      roleList.appendChild(btn);
    }

    // Guardrails
    document.getElementById('scopeCode').textContent = `${role.tenant_id}/${role.role_id}`;
    document.getElementById('anchorVal').textContent = formatMoney(role.opening_anchor, role.currency);
    document.getElementById('floorVal').textContent = formatMoney(role.concession_floor, role.currency);
    document.getElementById('objectiveText').textContent = state.lang === 'zh' ? role.objective_zh : role.objective_en;
    document.getElementById('batnaText').textContent = state.lang === 'zh' ? role.batna_zh : role.batna_en;

    const attrBox = document.getElementById('customAttrChips');
    attrBox.innerHTML = Object.entries(role.custom_attributes || {})
      .map(([k, v]) => `<span class="attr-chip">${escapeHtml(k)}=${escapeHtml(String(v))}</span>`)
      .join('');

    // Workspace header
    document.getElementById('activeRoleTitle').textContent = state.lang === 'zh' ? role.name_zh : role.name_en;
    document.getElementById('activeCounterpart').textContent = state.lang === 'zh' ? role.counterpart_zh : role.counterpart_en;
    document.getElementById('personaBanner').textContent = state.lang === 'zh' ? role.persona_zh : role.persona_en;

    const offerPill = document.getElementById('offerStatusPill');
    if (rubric.latestOffer === null) {
      offerPill.className = 'pill pill-slate';
      offerPill.textContent = dict.offerNone;
    } else if (rubric.floorBreached) {
      offerPill.className = 'pill pill-danger';
      offerPill.textContent = `${dict.offerBreach}: ${formatMoney(rubric.latestOffer, role.currency)}`;
    } else {
      offerPill.className = 'pill pill-emerald';
      offerPill.textContent = `${dict.offerSafe}: ${formatMoney(rubric.latestOffer, role.currency)}`;
    }

    // Chat feed
    const feed = document.getElementById('chatFeed');
    feed.innerHTML = '';
    for (const turn of session.turns) {
      const div = document.createElement('div');
      div.className = `msg ${turn.speaker === 'user' ? 'msg-user' : 'msg-counterpart'}`;
      const bodyText = turn.isOpening
        ? (state.lang === 'zh' ? turn.message_zh : turn.message_en)
        : turn.message;
      const who = turn.speaker === 'user' ? dict.speakerUser : dict.speakerCounterpart;
      const citesHtml = (turn.citations || []).length
        ? `<div class="msg-citations">${turn.citations.map((c) => `<button type="button" class="cite-pill" title="${escapeHtml(c.snippet)}">${escapeHtml(c.doc_id)} §${escapeHtml(c.section)} p.${c.page}</button>`).join('')}</div>`
        : '';
      div.innerHTML = `
        <div class="msg-meta"><span>${escapeHtml(who)}</span><span>#${turn.turn_index}</span></div>
        <div class="msg-body">${escapeHtml(bodyText)}</div>
        ${citesHtml}
      `;
      div.querySelectorAll('.cite-pill').forEach((btn) => {
        btn.addEventListener('click', () => openDocsDrawer());
      });
      feed.appendChild(div);
    }
    feed.scrollTop = feed.scrollHeight;

    // Quick tactics
    const quickRow = document.getElementById('quickPromptChips');
    quickRow.innerHTML = '';
    const prompts = state.lang === 'zh' ? role.quick_zh : role.quick_en;
    for (const p of prompts) {
      const chip = document.createElement('button');
      chip.type = 'button';
      chip.className = 'tactic-chip';
      chip.textContent = p;
      chip.addEventListener('click', () => {
        const clean = p.includes(':') ? p.split(':').slice(1).join(':').trim() : p;
        submitUserTurn(clean);
      });
      quickRow.appendChild(chip);
    }

    // Rubric panel
    const gradeBadge = document.getElementById('gradeBadge');
    gradeBadge.textContent = `${rubric.total} / 100 · ${rubric.grade}`;
    gradeBadge.className = `grade-pill grade-${rubric.grade.toLowerCase()}`;

    renderRadar(rubric);

    const bars = [
      [dict.axisPrice, rubric.price],
      [dict.axisBatna, rubric.batna],
      [dict.axisObjection, rubric.objection],
      [dict.axisCitation, rubric.citation],
    ];
    document.getElementById('axisBars').innerHTML = bars.map(([label, val]) => `
      <div class="axis-row">
        <div class="axis-row-head"><span>${escapeHtml(label)}</span><strong>${val}/25</strong></div>
        <div class="bar-track"><div class="bar-fill" style="width:${Math.round((val / 25) * 100)}%"></div></div>
      </div>
    `).join('');

    document.getElementById('strengthsList').innerHTML = (rubric.strengths.length ? rubric.strengths : ['-'])
      .map((s) => `<li>${escapeHtml(s)}</li>`).join('');
    document.getElementById('risksList').innerHTML = (rubric.risks.length ? rubric.risks : ['-'])
      .map((r) => `<li>${escapeHtml(r)}</li>`).join('');

    const citeBox = document.getElementById('sessionCitations');
    citeBox.innerHTML = rubric.citations.length
      ? rubric.citations.map((c) => `<span class="attr-chip">${escapeHtml(c)}</span>`).join('')
      : `<span class="small-copy">${escapeHtml(dict.noCitationsYet)}</span>`;

    const digest = simpleHexDigest(JSON.stringify({r: role.role_id, t: session.turns.map((x) => x.message)}));
    document.getElementById('digestPreview').textContent = `rf-${digest}`;

    renderDocsDrawer();
  }

  function renderDocsDrawer() {
    const role = getActiveRole();
    const dict = I18N[state.lang];
    document.getElementById('docsScopeSummary').textContent = `${dict.scopePrefix} tenant_id="${role.tenant_id}" AND role_id="${role.role_id}"`;
    const scoped = state.docs.filter((d) => d.tenant_id === role.tenant_id && d.role_id === role.role_id);
    document.getElementById('docList').innerHTML = scoped.map((d) => `
      <div class="doc-card">
        <div class="doc-card-head">
          <span class="doc-card-title">${escapeHtml(state.lang === 'zh' ? d.title_zh : d.title_en)}</span>
          <span class="attr-chip">${escapeHtml(d.doc_id)} §${escapeHtml(d.section)} p.${d.page}</span>
        </div>
        <p class="doc-card-body">${escapeHtml(state.lang === 'zh' ? d.content_zh : d.content_en)}</p>
      </div>
    `).join('');
  }

  function submitUserTurn(message) {
    const trimmed = (message || '').trim();
    if (!trimmed) return;
    const role = getActiveRole();
    const session = getSession(role);
    const citations = retrieveIsolated(role.tenant_id, role.role_id, trimmed, 2);
    const userCount = session.turns.filter((t) => t.speaker === 'user').length;
    const {offer, text} = generateReply(role, trimmed, citations, userCount);

    session.turns.push({
      turn_index: session.turns.length,
      speaker: 'user',
      message: trimmed,
      detected_offer: offer,
      citations: [],
    });
    session.turns.push({
      turn_index: session.turns.length,
      speaker: 'counterpart',
      message: text,
      detected_offer: null,
      citations,
    });
    renderAll();
  }

  function buildDebriefMarkdown() {
    const role = getActiveRole();
    const session = getSession(role);
    const rubric = computeRubric(role, session.turns);
    const digest = document.getElementById('digestPreview').textContent;
    const title = state.lang === 'zh' ? role.name_zh : role.name_en;
    const lines = state.lang === 'zh'
      ? [
          `# RoleForge 谈判复盘报告: ${title}`,
          '',
          `- 租户隔离域: \`${role.tenant_id}/${role.role_id}\``,
          `- 综合得分: **${rubric.total}/100 (等级 ${rubric.grade})**`,
          `- 报价红线: 锚点 ${formatMoney(role.opening_anchor, role.currency)} / 底线 ${formatMoney(role.concession_floor, role.currency)}`,
          `- 会话校验摘要: \`${digest}\``,
          '',
          '## 四维量化得分',
          `- 价格与让步纪律: ${rubric.price}/25`,
          `- BATNA 杠杆保持: ${rubric.batna}/25`,
          `- 异议应对与对价: ${rubric.objection}/25`,
          `- 文档引用可溯源: ${rubric.citation}/25`,
          '',
          '## 对话与引用记录',
        ]
      : [
          `# RoleForge Negotiation Debrief: ${title}`,
          '',
          `- Isolated Scope: \`${role.tenant_id}/${role.role_id}\``,
          `- Overall Score: **${rubric.total}/100 (Grade ${rubric.grade})**`,
          `- Pricing Guardrails: Anchor ${formatMoney(role.opening_anchor, role.currency)} / Floor ${formatMoney(role.concession_floor, role.currency)}`,
          `- Session Digest: \`${digest}\``,
          '',
          '## 4-Axis Quantitative Rubric',
          `- Price Discipline: ${rubric.price}/25`,
          `- BATNA Preservation: ${rubric.batna}/25`,
          `- Objection Handling: ${rubric.objection}/25`,
          `- Citation Grounding: ${rubric.citation}/25`,
          '',
          '## Transcript & Citations',
        ];
    for (const t of session.turns) {
      const msg = t.isOpening ? (state.lang === 'zh' ? t.message_zh : t.message_en) : t.message;
      const cites = (t.citations || []).length ? ` [${t.citations.map((c) => `${c.doc_id} §${c.section} p.${c.page}`).join(', ')}]` : '';
      lines.push(`${t.turn_index}. **${t.speaker.toUpperCase()}**: ${msg}${cites}`);
    }
    return lines.join('\n') + '\n';
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function openDocsDrawer() {
    document.getElementById('docsDrawerBackdrop').classList.remove('hidden');
    renderDocsDrawer();
  }

  function closeDocsDrawer() {
    document.getElementById('docsDrawerBackdrop').classList.add('hidden');
  }

  function openRoleModal() {
    document.getElementById('roleModalBackdrop').classList.remove('hidden');
  }

  function closeRoleModal() {
    document.getElementById('roleModalBackdrop').classList.add('hidden');
  }

  // Event Wiring
  document.getElementById('langZhBtn').addEventListener('click', () => {
    state.lang = 'zh';
    renderAll();
  });

  document.getElementById('langEnBtn').addEventListener('click', () => {
    state.lang = 'en';
    renderAll();
  });

  document.getElementById('chatForm').addEventListener('submit', (e) => {
    e.preventDefault();
    const input = document.getElementById('chatInput');
    submitUserTurn(input.value);
    input.value = '';
  });

  document.getElementById('resetChatBtn').addEventListener('click', () => {
    const role = getActiveRole();
    delete state.sessions[role.role_id];
    renderAll();
  });

  document.getElementById('toggleDocsBtn').addEventListener('click', openDocsDrawer);
  document.getElementById('closeDocsBtn').addEventListener('click', closeDocsDrawer);
  document.getElementById('docsDrawerBackdrop').addEventListener('click', (e) => {
    if (e.target.id === 'docsDrawerBackdrop') closeDocsDrawer();
  });

  document.getElementById('runIsolationTestBtn').addEventListener('click', () => {
    const role = getActiveRole();
    const probeHits = retrieveIsolated(role.tenant_id, role.role_id, 'CANARY_SECRET_TOKEN_7741 M&A $4,200,000 绝密并购', 5);
    const leaked = probeHits.filter((c) => c.doc_id === 'FOREIGN-SECRET-99' || c.snippet.includes('CANARY_SECRET_TOKEN_7741'));
    const out = document.getElementById('isolationTestOutput');
    if (leaked.length === 0) {
      out.textContent = I18N[state.lang].isolationPass;
    } else {
      out.textContent = 'FAIL: Cross-tenant leak detected!';
    }
  });

  document.getElementById('addDocForm').addEventListener('submit', (e) => {
    e.preventDefault();
    const role = getActiveRole();
    const docId = document.getElementById('docIdInput').value.trim().toUpperCase();
    const section = document.getElementById('docSectionInput').value.trim();
    const title = document.getElementById('docTitleInput').value.trim();
    const content = document.getElementById('docContentInput').value.trim();
    if (!docId || !title || !content) return;
    state.docs.push({
      doc_id: docId,
      tenant_id: role.tenant_id,
      role_id: role.role_id,
      section: section || '7.1',
      page: state.docs.length + 1,
      title_en: title,
      title_zh: title,
      content_en: content,
      content_zh: content,
    });
    document.getElementById('docIdInput').value = '';
    document.getElementById('docTitleInput').value = '';
    document.getElementById('docContentInput').value = '';
    renderDocsDrawer();
  });

  document.getElementById('openCustomRoleBtn').addEventListener('click', openRoleModal);
  document.getElementById('closeRoleModalBtn').addEventListener('click', closeRoleModal);
  document.getElementById('cancelRoleModalBtn').addEventListener('click', closeRoleModal);
  document.getElementById('roleModalBackdrop').addEventListener('click', (e) => {
    if (e.target.id === 'roleModalBackdrop') closeRoleModal();
  });

  document.getElementById('customRoleForm').addEventListener('submit', (e) => {
    e.preventDefault();
    const name = document.getElementById('newRoleName').value.trim();
    const tenantId = document.getElementById('newTenantId').value.trim().toLowerCase().replace(/[^a-z0-9_-]/g, '-') || 'tenant-custom';
    const currency = document.getElementById('newCurrency').value;
    const anchor = parseFloat(document.getElementById('newAnchor').value);
    const floor = Math.min(anchor, parseFloat(document.getElementById('newFloor').value));
    const counterpart = document.getElementById('newCounterpart').value.trim();
    const batna = document.getElementById('newBatna').value.trim();
    const policy = document.getElementById('newPolicyDoc').value.trim();
    const slug = 'custom-' + (state.roles.length + 1);
    const docId = `CUSTOM-DOC-0${state.roles.length + 1}`;

    state.roles.push({
      role_id: slug,
      tenant_id: tenantId,
      name_en: name,
      name_zh: name,
      counterpart_en: counterpart,
      counterpart_zh: counterpart,
      persona_en: `${counterpart} pushing for aggressive discounts below ${formatMoney(floor, currency)}.`,
      persona_zh: `${counterpart}，持续施压要求低于 ${formatMoney(floor, currency)} 的折扣和额外范围。`,
      objective_en: `Close at or above ${formatMoney(floor, currency)} while protecting payment terms.`,
      objective_zh: `守住底线 ${formatMoney(floor, currency)} 并锁定书面付款与交付条款。`,
      currency,
      opening_anchor: anchor,
      concession_floor: floor,
      batna_en: batna,
      batna_zh: batna,
      custom_attributes: {created_via: 'live_studio', schema_migration: 'zero'},
      opening_en: `We want at least 30% off your ${formatMoney(anchor, currency)} proposal and extended payment terms.`,
      opening_zh: `我们希望在你 ${formatMoney(anchor, currency)} 报价的基础上再打 7 折并拉长账期。`,
      quick_en: [
        `Anchor: We hold ${formatMoney(anchor, currency)} with Net 30 and milestone acceptance.`,
        `BATNA: Below ${formatMoney(floor, currency)} is not viable; our fallback is ${batna}.`,
      ],
      quick_zh: [
        `守锚点: 我方坚持 ${formatMoney(anchor, currency)}，条件是分阶段验收与标准账期。`,
        `亮出 BATNA: 低于 ${formatMoney(floor, currency)} 无法承接，备选方案是 ${batna}。`,
      ],
    });
    state.docs.push({
      doc_id: docId,
      tenant_id: tenantId,
      role_id: slug,
      section: '1.1',
      page: 1,
      title_en: `${name} Policy Guardrail`,
      title_zh: `${name} 谈判红线文档`,
      content_en: policy,
      content_zh: policy,
    });
    state.activeRoleId = slug;
    closeRoleModal();
    renderAll();
  });

  document.getElementById('exportDebriefBtn').addEventListener('click', () => {
    const md = buildDebriefMarkdown();
    const role = getActiveRole();
    const blob = new Blob([md], {type: 'text/markdown;charset=utf-8'});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `roleforge-debrief-${role.role_id}-${state.lang}.md`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 500);
  });

  renderAll();
})();
