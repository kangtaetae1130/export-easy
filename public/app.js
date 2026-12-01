/**
 * EXPORT EASY - Client Application Logic
 */

// Global State
const state = {
  currentTab: 'trends',
  selectedCountry: 'US',
  selectedCategory: 'all',
  trendsData: {},
  communityPosts: [],
  communityCategory: 'all',
  communitySearch: '',
  selectedTrendItem: null,
  
  // User Profile & Subscription
  user: {
    nickname: '길가영 사장님',
    bizName: '케이코스메틱 이지',
    item: 'K-뷰티 기초화장품 (선크림/앰플)',
    plan: 'FREE', // FREE | BASIC | PRO | PREMIUM
    chatCount: 0,
    geminiApiKey: ''
  },

  // Tariff State
  tariff: {
    country: 'US',
    countryName: '미국 (USA)',
    deMinimisUsd: 800,
    categoryName: 'K-뷰티 기초/색조 화장품',
    hsCode: '3304.99',
    tariffRate: 0,
    vatRate: 7.5,
    priceUsd: 150,
    shippingUsd: 25,
    insuranceUsd: 0,
    exchangeRate: 1380
  },

  // Shipping State
  shipping: {
    destCountry: 'US',
    length: 25,
    width: 20,
    height: 15,
    grossWeight: 1.2,
    selectedPlanCost: 38594,
    saleUsd: 45,
    costKrw: 15000,
    feeRate: 12,
    exchangeRate: 1380
  }
};

// Initialize Application
document.addEventListener('DOMContentLoaded', () => {
  loadLocalState();
  initInvoiceDate();
  fetchTrends();
  fetchCommunity();
  calculateTariff();
  calculateShipping();
  calculateMargin();
  loadChecklistProgress();
  searchOverseasAuth();
  updateUserUI();
});

// Load persistent data from localStorage
function loadLocalState() {
  const savedUser = localStorage.getItem('export_easy_user');
  if (savedUser) {
    try {
      state.user = { ...state.user, ...JSON.parse(savedUser) };
    } catch (e) {}
  }
  const savedChatCount = localStorage.getItem('export_easy_chat_count');
  if (savedChatCount) {
    state.user.chatCount = parseInt(savedChatCount, 10) || 0;
  }
  const savedApiKey = localStorage.getItem('export_easy_gemini_key');
  if (savedApiKey) {
    state.user.geminiApiKey = savedApiKey;
  }
}

function saveLocalState() {
  localStorage.setItem('export_easy_user', JSON.stringify(state.user));
  localStorage.setItem('export_easy_chat_count', state.user.chatCount.toString());
}

// -------------------------------------------------------------
// TAB NAVIGATION
// -------------------------------------------------------------
function switchTab(tabId) {
  state.currentTab = tabId;

  // Update tab buttons
  document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.classList.remove('active');
  });
  const activeNav = document.getElementById(`nav-${tabId}`);
  if (activeNav) activeNav.classList.add('active');

  // Update tab contents
  document.querySelectorAll('.tab-content').forEach(content => {
    content.classList.remove('active');
  });
  const activeContent = document.getElementById(`tab-${tabId}`);
  if (activeContent) activeContent.classList.add('active');

  // Scroll to top
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function toggleMobileMenu() {
  const menu = document.getElementById('mobileMenu');
  menu.classList.toggle('hidden');
}

// -------------------------------------------------------------
// MODALS
// -------------------------------------------------------------
function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.remove('hidden');
}

function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.add('hidden');
}

// -------------------------------------------------------------
// USER PROFILE & SUBSCRIPTION (Slide 10 & Flowchart)
// -------------------------------------------------------------
function updateUserUI() {
  const badge = document.getElementById('userPlanBadge');
  if (badge) badge.textContent = state.user.plan;

  const modalTag = document.getElementById('userModalPlanTag');
  if (modalTag) modalTag.textContent = state.user.plan;

  const displayName = document.getElementById('userDisplayName');
  if (displayName) displayName.textContent = state.user.nickname;

  const displayBiz = document.getElementById('userDisplayBiz');
  if (displayBiz) displayBiz.textContent = state.user.bizName;

  const postAuthor = document.getElementById('postAuthorBadge');
  if (postAuthor) postAuthor.textContent = state.user.nickname;

  // Quota in chat
  updateChatQuotaBadge();
}

function updateChatQuotaBadge() {
  const quotaBadge = document.getElementById('chatQuotaBadge');
  if (!quotaBadge) return;

  if (state.user.plan === 'FREE') {
    const remain = Math.max(0, 3 - state.user.chatCount);
    quotaBadge.textContent = `${remain}회 / 3회`;
    quotaBadge.className = remain === 0 ? 'text-red-600 font-bold' : 'text-blue-600 font-bold';
  } else {
    quotaBadge.textContent = '무제한 (PRO)';
    quotaBadge.className = 'text-purple-600 font-bold';
  }
}

function setUserPlan(newPlan) {
  state.user.plan = newPlan;
  saveLocalState();
  updateUserUI();
  closeModal('pricingModal');
  alert(`축하합니다! ${newPlan} 멤버십 플랜으로 전환되었습니다.\n해당 혜택이 즉시 적용됩니다.`);
}

function saveUserProfile() {
  state.user.nickname = document.getElementById('settingNickname').value;
  state.user.bizName = document.getElementById('settingBizName').value;
  state.user.item = document.getElementById('settingItem').value;
  saveLocalState();
  updateUserUI();
  closeModal('userModal');
  alert('프로필 정보가 저장되었습니다.');
}

function saveGeminiKey() {
  const key = document.getElementById('geminiApiKeyInput').value.trim();
  state.user.geminiApiKey = key;
  localStorage.setItem('export_easy_gemini_key', key);
  closeModal('geminiApiKeyModal');
  alert(key ? 'Gemini API Key가 안전하게 저장되었습니다.' : 'API Key가 삭제되었습니다. 내장 무역 엔진을 사용합니다.');
}

// -------------------------------------------------------------
// TAB 1: TRENDS & HOT ITEMS (Slide 6)
// -------------------------------------------------------------
async function fetchTrends() {
  try {
    const res = await fetch('/api/trends');
    if (res.ok) {
      state.trendsData = await res.json();
    }
  } catch (e) {
    console.warn('API offline or using static data');
  }
  renderTrends();
}

function selectCountry(countryCode) {
  state.selectedCountry = countryCode;

  // Update pills UI
  document.querySelectorAll('#countryPills .country-pill').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.country === countryCode);
  });

  renderTrends();
}

function filterCategory(cat) {
  state.selectedCategory = cat;

  document.querySelectorAll('.cat-pill').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.cat === cat);
  });

  renderTrends();
}

function renderTrends() {
  const cData = state.trendsData[state.selectedCountry];
  if (!cData) return;

  // Title update
  document.getElementById('currentCountryTitle').textContent = `${cData.name} 실시간 급상승 키워드 & 유망 아이템`;
  document.getElementById('platformHeader').textContent = `${cData.name} 주요 온라인 플랫폼별 픽 상품 및 공략 전략`;

  // Filter items
  let items = cData.hotItems || [];
  if (state.selectedCategory !== 'all') {
    items = items.filter(it => it.category === state.selectedCategory);
  }

  const grid = document.getElementById('trendsGrid');
  grid.innerHTML = '';

  if (items.length === 0) {
    grid.innerHTML = `<div class="col-span-3 text-center py-12 text-slate-400 text-xs">해당 카테고리의 트렌드 품목이 없습니다.</div>`;
    return;
  }

  items.forEach(item => {
    const card = document.createElement('div');
    card.className = 'bg-white rounded-2xl p-5 border border-slate-200 shadow-sm hover:border-blue-300 hover:shadow-md transition flex flex-col justify-between';
    card.innerHTML = `
      <div>
        <div class="flex items-center justify-between">
          <span class="text-[10px] font-black px-2 py-0.5 rounded-full ${item.tag === '급상승' ? 'bg-red-100 text-red-700' : 'bg-blue-100 text-blue-700'}">${item.tag}</span>
          <span class="text-xs font-black text-emerald-600 flex items-center">
            <i class="fa-solid fa-arrow-trend-up mr-1 text-[11px]"></i>검색량 ${item.growth}
          </span>
        </div>
        <h3 class="font-extrabold text-slate-900 text-base mt-2">${item.title}</h3>
        <p class="text-xs text-slate-500 mt-1 line-clamp-2">${item.desc}</p>
        <div class="mt-3 flex items-center space-x-2 text-[11px] text-slate-600">
          <span class="bg-slate-100 px-2 py-0.5 rounded font-mono font-bold text-blue-700">HS ${item.hsCode}</span>
          <span class="text-slate-400">|</span>
          <span>${item.category}</span>
        </div>
      </div>

      <div class="mt-4 pt-3 border-t border-slate-100 flex items-center space-x-2">
        <button onclick="openTrendDetail('${item.id}')" class="flex-1 py-1.5 px-3 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs rounded-xl transition">
          <i class="fa-solid fa-chart-pie mr-1 text-[11px]"></i>AI 분석글 보기
        </button>
        <button onclick="jumpToCalculator('${item.hsCode}', '${item.title}')" class="py-1.5 px-3 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-xl transition shadow-sm">
          비용 계산하기
        </button>
      </div>
    `;
    grid.appendChild(card);
  });

  // Platforms
  const platCards = document.getElementById('platformCards');
  platCards.innerHTML = '';
  (cData.platforms || []).forEach(p => {
    const el = document.createElement('div');
    el.className = 'p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs flex items-center justify-between';
    el.innerHTML = `
      <div class="flex items-center space-x-2">
        <span class="font-bold text-slate-900 bg-white px-2 py-0.5 rounded border border-slate-200">${p.platform}</span>
        <span class="text-slate-600">${p.strategy}</span>
      </div>
      <button onclick="sendQuickPrompt('${p.platform} 입점 및 물류 전략 알려줘')" class="text-blue-600 font-bold hover:underline whitespace-nowrap ml-2">전략 상담 &gt;</button>
    `;
    platCards.appendChild(el);
  });

  // Niche Items
  const nicheList = document.getElementById('nicheList');
  nicheList.innerHTML = '';
  (cData.nichePicks || []).forEach((pick, idx) => {
    const li = document.createElement('li');
    li.className = 'flex items-start space-x-2';
    li.innerHTML = `
      <span class="w-4 h-4 rounded-full bg-amber-200 text-amber-800 flex items-center justify-center font-bold text-[10px] flex-shrink-0 mt-0.5">${idx + 1}</span>
      <span class="text-slate-800">${pick}</span>
    `;
    nicheList.appendChild(li);
  });
}

function openTrendDetail(itemId) {
  const cData = state.trendsData[state.selectedCountry];
  if (!cData) return;
  const item = (cData.hotItems || []).find(i => i.id === itemId);
  if (!item) return;

  state.selectedTrendItem = item;
  document.getElementById('modalTrendCat').textContent = item.category;
  document.getElementById('modalTrendTitle').textContent = item.title;
  document.getElementById('modalTrendHs').textContent = item.hsCode;
  document.getElementById('modalTrendDesc').textContent = item.desc;
  document.getElementById('modalTrendTarget').textContent = item.targetAudience || '글로벌 온라인 역직구 소비자';
  document.getElementById('modalTrendMargin').textContent = item.marginTip || '원가 구조 및 마진율이 우수한 품목입니다.';

  openModal('trendDetailModal');
}

function jumpToCalculatorFromModal() {
  closeModal('trendDetailModal');
  if (state.selectedTrendItem) {
    jumpToCalculator(state.selectedTrendItem.hsCode, state.selectedTrendItem.title);
  }
}

function jumpToCalculator(hsCode, title) {
  // Set tariff calculator inputs
  document.getElementById('manualHsCode').value = hsCode;
  switchTab('tariff');
  calculateTariff();
}

// -------------------------------------------------------------
// TAB 2: 사장님 커뮤니티 (Slide 8) - Supabase 실시간 연동
// -------------------------------------------------------------
async function fetchCommunity() {
  // 1) Supabase 클라이언트에서 실시간 게시글 조회 시도
  if (window.ExportEasySupabase && window.ExportEasySupabase.isInitialized) {
    const sbPosts = await window.ExportEasySupabase.getPosts();
    if (sbPosts && sbPosts.length > 0) {
      state.communityPosts = sbPosts;
      renderCommunityPosts();
      return;
    }
  }

  // 2) 백엔드 API (Supabase 연동 또는 로컬 백업) 호출
  try {
    const res = await fetch('/api/community');
    if (res.ok) {
      const data = await res.json();
      state.communityPosts = data.posts || [];
    }
  } catch (e) {
    console.warn('API error');
  }
  renderCommunityPosts();
}

function filterCommunityCategory(cat) {
  state.communityCategory = cat;
  document.querySelectorAll('.comm-cat-pill').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.cat === cat);
  });
  renderCommunityPosts();
}

function searchCommunityPosts() {
  state.communitySearch = document.getElementById('communitySearch').value.trim().toLowerCase();
  renderCommunityPosts();
}

function renderCommunityPosts() {
  const container = document.getElementById('communityPostsList');
  container.innerHTML = '';

  let list = state.communityPosts;
  if (state.communityCategory !== 'all') {
    list = list.filter(p => p.category === state.communityCategory);
  }
  if (state.communitySearch) {
    list = list.filter(p => 
      p.title.toLowerCase().includes(state.communitySearch) ||
      p.content.toLowerCase().includes(state.communitySearch) ||
      (p.keyTip && p.keyTip.toLowerCase().includes(state.communitySearch))
    );
  }

  if (list.length === 0) {
    container.innerHTML = `<div class="bg-white rounded-2xl p-12 text-center text-slate-400 text-xs border border-slate-200">등록된 게시글이 없습니다. 첫 번째 실전 후기를 공유해보세요!</div>`;
    return;
  }

  list.forEach(post => {
    const card = document.createElement('div');
    card.className = 'bg-white rounded-2xl p-5 border border-slate-200 shadow-sm hover:border-blue-300 transition space-y-3';
    card.innerHTML = `
      <div class="flex items-center justify-between">
        <div class="flex items-center space-x-2">
          <span class="text-[10px] font-bold px-2 py-0.5 rounded ${post.badge.includes('공지') ? 'bg-blue-100 text-blue-700' : 'bg-slate-100 text-slate-700'}">${post.badge}</span>
          <span class="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-50 text-emerald-700">${post.category}</span>
          <span class="text-xs text-slate-400">${post.country}</span>
        </div>
        <span class="text-xs text-slate-400">${post.date}</span>
      </div>

      <h3 class="font-bold text-slate-900 text-base leading-snug">${post.title}</h3>

      ${post.keyTip ? `
        <div class="p-3 bg-blue-50/70 border border-blue-100 rounded-xl text-xs text-blue-900 leading-relaxed">
          <i class="fa-solid fa-lightbulb text-amber-500 mr-1.5"></i>
          <strong>사장님의 1줄 핵심 꿀팁:</strong> ${post.keyTip}
        </div>
      ` : ''}

      <div class="text-xs text-slate-600 leading-relaxed whitespace-pre-line line-clamp-3" id="post-body-${post.id}">
        ${post.content}
      </div>

      <div class="pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
        <div class="flex items-center space-x-2">
          <span class="font-bold text-slate-700">${post.author}</span>
          <span class="text-slate-400 text-[11px]">(${post.authorRole})</span>
        </div>

        <div class="flex items-center space-x-2">
          <button onclick="likeCommunityPost('${post.id}')" class="px-2.5 py-1 bg-slate-50 hover:bg-slate-100 border border-slate-200 rounded-lg text-slate-700 font-semibold transition flex items-center space-x-1">
            <i class="fa-solid fa-thumbs-up text-blue-600 text-[11px]"></i>
            <span>도움돼요</span>
            <span class="font-bold text-blue-600" id="likes-${post.id}">${post.likes}</span>
          </button>
          <button onclick="askDoctorAboutPost('${post.title.replace(/'/g, "\\'")}')" class="px-2.5 py-1 bg-purple-50 hover:bg-purple-100 border border-purple-200 rounded-lg text-purple-700 font-bold transition flex items-center space-x-1">
            <i class="fa-solid fa-robot text-[11px]"></i>
            <span>AI 검증 질문</span>
          </button>
        </div>
      </div>
    `;
    container.appendChild(card);
  });
}

async function likeCommunityPost(postId) {
  // Supabase 클라이언트 직접 업데이트 시도
  if (window.ExportEasySupabase && window.ExportEasySupabase.isInitialized) {
    const newLikes = await window.ExportEasySupabase.likePost(postId);
    if (newLikes !== null) {
      const el = document.getElementById(`likes-${postId}`);
      if (el) el.textContent = newLikes;
      const post = state.communityPosts.find(p => p.id === postId);
      if (post) post.likes = newLikes;
      return;
    }
  }

  // 백엔드 API 호출
  try {
    const res = await fetch('/api/community/like', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ postId })
    });
    if (res.ok) {
      const data = await res.json();
      const el = document.getElementById(`likes-${postId}`);
      if (el) el.textContent = data.likes;
    }
  } catch (e) {
    const post = state.communityPosts.find(p => p.id === postId);
    if (post) {
      post.likes += 1;
      renderCommunityPosts();
    }
  }
}

async function handleNewPostSubmit(e) {
  e.preventDefault();
  const payload = {
    category: document.getElementById('postCatInput').value,
    country: document.getElementById('postCountryInput').value,
    badge: '실전후기',
    title: document.getElementById('postTitleInput').value.trim(),
    keyTip: document.getElementById('postTipInput').value.trim(),
    content: document.getElementById('postContentInput').value.trim(),
    author: state.user.nickname,
    authorRole: state.user.bizName
  };

  // 1) Supabase 클라이언트 직접 등록 시도
  let registeredPost = null;
  if (window.ExportEasySupabase && window.ExportEasySupabase.isInitialized) {
    registeredPost = await window.ExportEasySupabase.createPost(payload);
  }

  // 2) 백엔드 API 호출
  if (!registeredPost) {
    try {
      const res = await fetch('/api/community/post', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (res.ok) {
        const result = await res.json();
        registeredPost = result.post;
      }
    } catch (e) {}
  }

  if (registeredPost) {
    state.communityPosts.unshift(registeredPost);
  } else {
    state.communityPosts.unshift({
      id: `post-local-${Date.now()}`,
      date: new Date().toISOString().substring(0, 10),
      likes: 1,
      commentsCount: 0,
      ...payload
    });
  }

  closeModal('newPostModal');
  document.getElementById('newPostForm').reset();
  renderCommunityPosts();
  alert('게시글이 성공적으로 등록되었습니다!');
}

function askDoctorAboutPost(title) {
  switchTab('chatbot');
  sendQuickPrompt(`커뮤니티 글 "${title}" 내용이 사실인가요? 초보 입장에서 확인해야 할 점을 알려주세요.`);
}

// -------------------------------------------------------------
// TAB 3: 필수 서류 & 체크리스트 (Slide 4)
// -------------------------------------------------------------
function toggleDocAccordion(docId) {
  const body = document.getElementById(`body-${docId}`);
  const icon = document.getElementById(`icon-${docId}`);
  if (body) {
    body.classList.toggle('hidden');
  }
  if (icon) {
    icon.classList.toggle('rotate-180');
  }
}

function updateProgress(changedDocId, isChecked) {
  const checkboxes = document.querySelectorAll('.doc-checkbox');
  let checkedCount = 0;
  const stateObj = {};

  checkboxes.forEach((cb) => {
    if (cb.checked) checkedCount++;
    stateObj[cb.id] = cb.checked;
  });

  const total = checkboxes.length;
  const pct = Math.round((checkedCount / total) * 100);

  const bar = document.getElementById('checklistProgressBar');
  const txt = document.getElementById('checklistProgressText');

  if (bar) bar.style.width = `${pct}%`;
  if (txt) txt.textContent = `${checkedCount} / ${total} 완료 (${pct}%)`;

  localStorage.setItem('export_easy_checklist', JSON.stringify(stateObj));

  // 2) Supabase checklist_progress 실시간 저장 연동
  if (changedDocId) {
    if (window.ExportEasySupabase && window.ExportEasySupabase.isInitialized) {
      window.ExportEasySupabase.saveChecklistItem(state.user.nickname, changedDocId, isChecked);
    }
    // 백엔드 API 동기화
    fetch('/api/checklist', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        userId: state.user.nickname,
        docId: changedDocId,
        isCompleted: isChecked
      })
    }).catch(() => {});
  }
}

async function loadChecklistProgress() {
  let loadedFromSupabase = false;

  // 1) Supabase에서 원격 체크리스트 조회 시도
  if (window.ExportEasySupabase && window.ExportEasySupabase.isInitialized) {
    const sbMap = await window.ExportEasySupabase.getChecklist(state.user.nickname);
    if (sbMap && Object.keys(sbMap).length > 0) {
      Object.keys(sbMap).forEach(docId => {
        const el = document.getElementById(docId);
        if (el) el.checked = sbMap[docId];
      });
      loadedFromSupabase = true;
    }
  }

  // 2) 로컬 스토리지 백업
  if (!loadedFromSupabase) {
    const saved = localStorage.getItem('export_easy_checklist');
    if (saved) {
      try {
        const obj = JSON.parse(saved);
        Object.keys(obj).forEach(id => {
          const el = document.getElementById(id);
          if (el) el.checked = obj[id];
        });
      } catch (e) {}
    }
  }
  updateProgress();
}

// -------------------------------------------------------------
// TAB 4: 예상 관세 & 세금 계산기 (Slide 5 Right)
// -------------------------------------------------------------
function setTariffCountry(code, deMinimis, name) {
  state.tariff.country = code;
  state.tariff.countryName = name;
  state.tariff.deMinimisUsd = deMinimis;

  document.querySelectorAll('#tariffCountryOptions .tariff-ctry-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.ctry === code);
  });

  calculateTariff();
}

function setTariffCategory(catName, hsCode, tariffRate, vatRate) {
  state.tariff.categoryName = catName;
  state.tariff.hsCode = hsCode;
  state.tariff.tariffRate = tariffRate;
  state.tariff.vatRate = vatRate;

  document.getElementById('manualHsCode').value = hsCode;
  document.getElementById('manualTariffRate').value = tariffRate;

  document.querySelectorAll('#tariffCategoryPreset .tariff-preset-btn').forEach(btn => {
    btn.classList.toggle('active', btn.textContent.includes(catName));
  });

  calculateTariff();
}

async function calculateTariff() {
  const price = parseFloat(document.getElementById('tariffPriceUsd').value) || 0;
  const shipping = parseFloat(document.getElementById('tariffShippingUsd').value) || 0;
  const insurance = parseFloat(document.getElementById('tariffInsuranceUsd').value) || 0;
  const manualRate = parseFloat(document.getElementById('manualTariffRate').value);

  const tariffRate = !isNaN(manualRate) ? manualRate : state.tariff.tariffRate;
  const exRate = state.tariff.exchangeRate;

  const payload = {
    country: state.tariff.country,
    priceUsd: price,
    shippingUsd: shipping,
    insuranceUsd: insurance,
    exchangeRate: exRate,
    tariffRate: tariffRate,
    vatRate: state.tariff.vatRate
  };

  try {
    const res = await fetch('/api/calculate/tariff', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (res.ok) {
      const data = await res.json();
      renderTariffResult(data);
      return;
    }
  } catch (e) {}

  // Local fallback calculation
  const cifUsd = price + shipping + insurance;
  const cifKrw = cifUsd * exRate;
  let isExempt = false;

  if (state.tariff.country === 'US' && cifUsd <= 800) isExempt = true;
  if (state.tariff.country === 'JP' && cifUsd <= 90) isExempt = true;
  if (state.tariff.country === 'AU' && cifUsd <= 650) isExempt = true;

  const dutyUsd = isExempt ? 0 : cifUsd * (tariffRate / 100);
  const vatUsd = isExempt ? 0 : (cifUsd + dutyUsd) * (state.tariff.vatRate / 100);
  const totalTaxUsd = dutyUsd + vatUsd;
  const totalTaxKrw = totalTaxUsd * exRate;

  renderTariffResult({
    cifUsd,
    cifKrw,
    isExempt,
    dutyUsd,
    vatUsd,
    totalTaxUsd,
    totalTaxKrw
  });
}

function renderTariffResult(res) {
  document.getElementById('tariffResultCountry').textContent = state.tariff.countryName;
  document.getElementById('resCifUsd').textContent = `$${res.cifUsd.toFixed(2)} USD (약 ${res.cifKrw.toLocaleString()}원)`;
  document.getElementById('resDutyUsd').textContent = `$${res.dutyUsd.toFixed(2)} USD`;
  document.getElementById('resVatUsd').textContent = `$${res.vatUsd.toFixed(2)} USD`;
  document.getElementById('resTotalTaxUsd').textContent = `$${res.totalTaxUsd.toFixed(2)} USD`;
  document.getElementById('resTotalTaxKrw').textContent = `약 ${Math.round(res.totalTaxKrw).toLocaleString()} 원`;

  const badge = document.getElementById('deMinimisBadge');
  if (res.isExempt) {
    badge.className = 'mt-4 p-3 bg-emerald-500/20 border border-emerald-500/40 rounded-xl flex items-center space-x-2 text-emerald-300';
    badge.innerHTML = `
      <i class="fa-solid fa-circle-check text-base"></i>
      <div>
        <span class="text-xs font-black block">소액 면세 (De Minimis) 적용 대상!</span>
        <span class="text-[11px] text-emerald-200/80">${state.tariff.countryName} 기준 면세 한도 이내이므로 관세/세금이 0원입니다.</span>
      </div>
    `;
  } else {
    badge.className = 'mt-4 p-3 bg-amber-500/20 border border-amber-500/40 rounded-xl flex items-center space-x-2 text-amber-300';
    badge.innerHTML = `
      <i class="fa-solid fa-circle-exclamation text-base"></i>
      <div>
        <span class="text-xs font-black block">소액 면세 한도 초과 (과세 대상)</span>
        <span class="text-[11px] text-amber-200/80">면세 범위를 초과하여 현지 수입 관세 및 부가세가 발생합니다. FTA 특혜관세(0%) 적용을 확인하세요.</span>
      </div>
    `;
  }
}

function askDoctorAboutItem() {
  switchTab('chatbot');
  const hs = document.getElementById('manualHsCode').value;
  sendQuickPrompt(`${state.tariff.countryName}에 HS CODE ${hs} 품목을 수출할 때 관세 절감 및 필수 인증 요건을 상담받고 싶습니다.`);
}

// -------------------------------------------------------------
// TAB 5: 배송 물류비 & 마진 계산기 (Slide 5 Left)
// -------------------------------------------------------------
async function calculateShipping() {
  const l = parseFloat(document.getElementById('boxLength').value) || 20;
  const w = parseFloat(document.getElementById('boxWidth').value) || 15;
  const h = parseFloat(document.getElementById('boxHeight').value) || 10;
  const gross = parseFloat(document.getElementById('boxGrossWeight').value) || 1.0;

  const payload = { length: l, width: w, height: h, grossWeight: gross };

  try {
    const res = await fetch('/api/calculate/shipping', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (res.ok) {
      const data = await res.json();
      renderShippingPlans(data);
      return;
    }
  } catch (e) {}

  // Local fallback
  const cbm = (l * w * h) / 1000000;
  const volPost = (l * w * h) / 6000;
  const volExpress = (l * w * h) / 5000;
  const chargeable = Math.max(gross, volPost);

  renderShippingPlans({
    cbm: round(cbm, 4),
    volWeightPost: round(volPost, 2),
    volWeightExpress: round(volExpress, 2),
    chargeableWeight: round(chargeable, 2),
    plans: {
      kpacket: {
        name: '우체국 K-Packet (소상공인 2kg 이하 초저가)',
        days: '7~14 영업일',
        available: gross <= 2.0,
        cost: Math.round(6500 + chargeable * 7000),
        tag: '초보 셀러 강력 추천',
        badge: '최저가'
      },
      ems: {
        name: '우체국 EMS (일반특송)',
        days: '3~5 영업일',
        available: true,
        cost: Math.round(26000 + chargeable * 8500),
        tag: '안정적인 국가 우편망',
        badge: '표준'
      },
      express: {
        name: '상업 특송 (DHL / FedEx / UPS)',
        days: '1~3 영업일',
        available: true,
        cost: Math.round(38000 + Math.max(gross, volExpress) * 16000),
        tag: '가장 빠르고 분실보상 완벽',
        badge: '초고속'
      },
      air_forwarding: {
        name: '항공 포워딩 (대량 30~100kg 이상)',
        days: '3~5 영업일',
        available: true,
        cost: 280250,
        tag: 'FBA 대량 입고 시 유리',
        badge: '대량화물'
      },
      sea_lcl: {
        name: '해상 콘솔 LCL (초대형/중량화물)',
        days: '14~30 영업일',
        available: true,
        cost: 165000,
        tag: '급하지 않은 대형 화물 최저 운임',
        badge: '해상최저가'
      }
    }
  });
}

function renderShippingPlans(data) {
  document.getElementById('resCbm').textContent = `${data.cbm} CBM`;
  document.getElementById('resVolWeightPost').textContent = `${data.volWeightPost} kg`;
  document.getElementById('resVolWeightExpress').textContent = `${data.volWeightExpress} kg`;

  const container = document.getElementById('shippingPlansList');
  container.innerHTML = '';

  const plans = data.plans;
  Object.keys(plans).forEach(key => {
    const p = plans[key];
    const card = document.createElement('div');
    card.className = `p-4 rounded-xl border transition cursor-pointer ${
      key === 'kpacket' && p.available ? 'border-blue-400 bg-blue-50/40 shadow-sm' : 'border-slate-200 bg-white hover:border-slate-300'
    }`;
    card.onclick = () => {
      state.shipping.selectedPlanCost = p.cost;
      calculateMargin();
      alert(`운송 플랜으로 [${p.name}] (예상 운임: ${p.cost.toLocaleString()}원)이 마진 시뮬레이터에 적용되었습니다.`);
    };

    card.innerHTML = `
      <div class="flex items-center justify-between">
        <div class="flex items-center space-x-2">
          <span class="text-xs font-black text-slate-900">${p.name}</span>
          <span class="text-[10px] font-bold px-2 py-0.5 rounded bg-blue-100 text-blue-800">${p.badge}</span>
        </div>
        <div class="text-right">
          <span class="text-base font-black text-slate-900">${p.cost.toLocaleString()} 원</span>
          <span class="text-[11px] text-slate-400 block">약 $${(p.cost / state.shipping.exchangeRate).toFixed(2)}</span>
        </div>
      </div>
      <div class="mt-2 flex items-center justify-between text-xs text-slate-500">
        <span class="flex items-center"><i class="fa-solid fa-clock mr-1 text-slate-400"></i>${p.days}</span>
        <span class="text-blue-600 font-semibold">${p.tag}</span>
      </div>
    `;
    container.appendChild(card);
  });

  calculateMargin();
}

function calculateMargin() {
  const saleUsd = parseFloat(document.getElementById('marginSaleUsd').value) || 45;
  const costKrw = parseFloat(document.getElementById('marginCostKrw').value) || 15000;
  const feeRate = parseFloat(document.getElementById('marginFeeRate').value) || 12;
  const exRate = parseFloat(document.getElementById('marginExchangeRate').value) || 1380;
  const shippingKrw = state.shipping.selectedPlanCost || 38594;

  const totalRevenueKrw = saleUsd * exRate;
  const platformFeeKrw = totalRevenueKrw * (feeRate / 100);
  const netMarginKrw = totalRevenueKrw - costKrw - platformFeeKrw - shippingKrw;
  const netMarginUsd = netMarginKrw / exRate;
  const marginPercent = (netMarginKrw / totalRevenueKrw) * 100;

  const elKrw = document.getElementById('resNetMarginKrw');
  const elPct = document.getElementById('resNetMarginPercent');

  if (elKrw) {
    elKrw.textContent = `${Math.round(netMarginKrw).toLocaleString()} 원 ($${netMarginUsd.toFixed(2)})`;
    elKrw.className = netMarginKrw >= 0 ? 'text-xl font-black text-emerald-700' : 'text-xl font-black text-red-600';
  }

  if (elPct) {
    elPct.textContent = `${marginPercent.toFixed(1)}%`;
    elPct.className = marginPercent >= 20 ? 'text-2xl font-black text-emerald-600' : (marginPercent >= 0 ? 'text-2xl font-black text-amber-600' : 'text-2xl font-black text-red-600');
  }
}

// -------------------------------------------------------------
// TAB 6: AI 수출닥터 상담실 (수출닥터) (Slide 6 Left & Slide 10)
// -------------------------------------------------------------
function sendQuickPrompt(promptText) {
  const input = document.getElementById('chatInput');
  if (input) {
    input.value = promptText;
  }
  handleChatSubmit(new Event('submit'));
}

async function handleChatSubmit(e) {
  if (e && e.preventDefault) e.preventDefault();
  const input = document.getElementById('chatInput');
  const message = input.value.trim();
  if (!message) return;

  // Add user bubble
  appendChatBubble('user', message);
  input.value = '';

  // Check quota locally
  if (state.user.plan === 'FREE' && state.user.chatCount >= 3) {
    appendChatBubble('bot', `⚠️ **[무료 질문 한도 초과 안내]**\n\n사장님! 이번 달에 제공되는 1:1 AI 무료 질문 3회를 모두 사용하셨습니다.\n\n계속해서 **무제한 질문 & 전문 관세사 제휴 혜택**을 이용하시려면 **BASIC 또는 PRO 요금제**로 업그레이드해 주세요!`);
    openModal('pricingModal');
    return;
  }

  // Show typing indicator
  const typingId = showTypingIndicator();

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message,
        userName: state.user.nickname,
        plan: state.user.plan,
        chatCount: state.user.chatCount,
        geminiApiKey: state.user.geminiApiKey
      })
    });

    removeTypingIndicator(typingId);

    if (res.ok) {
      const data = await res.json();
      state.user.chatCount++;
      saveLocalState();
      updateChatQuotaBadge();
      appendChatBubble('bot', data.reply);

      // 3) Supabase ai_consult_logs 저장
      if (window.ExportEasySupabase && window.ExportEasySupabase.isInitialized) {
        window.ExportEasySupabase.logAiConsult(
          state.user.nickname,
          state.user.plan,
          message,
          data.reply,
          data.remainingChats
        );
      }
    } else {
      const err = await res.json();
      if (err.requiresUpgrade) {
        appendChatBubble('bot', `⚠️ **${err.message}**`);
        openModal('pricingModal');
      } else {
        appendChatBubble('bot', '일시적인 네트워크 오류가 발생했습니다. 잠시 후 다시 시도해 주세요.');
      }
    }
  } catch (err) {
    removeTypingIndicator(typingId);
    appendChatBubble('bot', '서버와 통신할 수 없습니다. 로컬 안내 지식을 호출합니다.');
  }
}

function appendChatBubble(sender, text) {
  const container = document.getElementById('chatMessages');
  const bubbleDiv = document.createElement('div');

  if (sender === 'user') {
    bubbleDiv.className = 'flex items-start justify-end space-x-3';
    bubbleDiv.innerHTML = `
      <div class="chat-user-bubble">
        ${escapeHtml(text)}
      </div>
      <div class="w-8 h-8 rounded-lg bg-slate-800 text-white flex items-center justify-center font-bold text-xs flex-shrink-0">
        나
      </div>
    `;
  } else {
    bubbleDiv.className = 'flex items-start space-x-3';
    bubbleDiv.innerHTML = `
      <div class="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
        <i class="fa-solid fa-robot"></i>
      </div>
      <div class="chat-bot-bubble space-y-2">
        ${formatMarkdown(text)}
      </div>
    `;
  }

  container.appendChild(bubbleDiv);
  container.scrollTop = container.scrollHeight;
}

function showTypingIndicator() {
  const container = document.getElementById('chatMessages');
  const id = `typing-${Date.now()}`;
  const el = document.createElement('div');
  el.id = id;
  el.className = 'flex items-start space-x-3';
  el.innerHTML = `
    <div class="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
      <i class="fa-solid fa-robot"></i>
    </div>
    <div class="bg-white p-3 rounded-2xl rounded-tl-sm border border-slate-200 text-xs text-slate-400 flex items-center space-x-1.5">
      <span class="w-2 h-2 rounded-full bg-slate-400 animate-bounce"></span>
      <span class="w-2 h-2 rounded-full bg-slate-400 animate-bounce" style="animation-delay: 0.15s"></span>
      <span class="w-2 h-2 rounded-full bg-slate-400 animate-bounce" style="animation-delay: 0.3s"></span>
      <span class="ml-1">수출닥터가 무역 규정과 데이터를 분석 중입니다...</span>
    </div>
  `;
  container.appendChild(el);
  container.scrollTop = container.scrollHeight;
  return id;
}

function removeTypingIndicator(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

function resetChat() {
  const container = document.getElementById('chatMessages');
  container.innerHTML = `
    <div class="flex items-start space-x-3">
      <div class="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
        <i class="fa-solid fa-robot"></i>
      </div>
      <div class="bg-white p-4 rounded-2xl rounded-tl-sm border border-slate-200 shadow-sm max-w-2xl text-xs leading-relaxed text-slate-800 space-y-2">
        <p class="font-bold text-slate-900">대화가 초기화되었습니다. 궁금하신 점을 언제든 물어보세요!</p>
        <div class="pt-2 text-[11px] text-slate-400 border-t border-slate-100">
          * 본 안내는 일반적인 무역 가이드라인이며, 최종 세액 및 세법 확정은 관세청 유니패스(UNI-PASS) 및 공인 관세사를 통해 확인하시기 바랍니다.
        </div>
      </div>
    </div>
  `;
}

// -------------------------------------------------------------
// COMMERCIAL INVOICE GENERATOR PREVIEW
// -------------------------------------------------------------
function initInvoiceDate() {
  const dateInput = document.getElementById('invDate');
  if (dateInput) {
    const today = new Date().toISOString().split('T')[0];
    dateInput.value = today;
    document.getElementById('prevDate').textContent = today;
  }

  // Bind live updates
  const fields = [
    ['invShipperName', 'prevShipperName'],
    ['invShipperAddress', 'prevShipperAddress'],
    ['invShipperContact', 'prevShipperContact'],
    ['invBuyerName', 'prevBuyerName'],
    ['invBuyerAddress', 'prevBuyerAddress'],
    ['invBuyerContact', 'prevBuyerContact'],
    ['invNumber', 'prevInvNo'],
    ['invDate', 'prevDate'],
    ['invIncoterms', 'prevTerms']
  ];

  fields.forEach(([inputId, prevId]) => {
    const input = document.getElementById(inputId);
    const prev = document.getElementById(prevId);
    if (input && prev) {
      input.addEventListener('input', () => {
        prev.textContent = input.value;
      });
    }
  });
}

function updateInvoiceTotal() {
  const qty = parseFloat(document.getElementById('invItemQty').value) || 0;
  const price = parseFloat(document.getElementById('invItemPrice').value) || 0;
  const total = qty * price;

  document.getElementById('invItemTotal').textContent = `$${total.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  document.getElementById('prevQty').textContent = `${qty} EA`;
  document.getElementById('prevPrice').textContent = `$${price.toFixed(2)}`;
  document.getElementById('prevAmount').textContent = `$${total.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  document.getElementById('prevTotalAmount').textContent = `$${total.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

// -------------------------------------------------------------
// UTILS
// -------------------------------------------------------------
function round(num, decimals) {
  return Number(Math.round(num + 'e' + decimals) + 'e-' + decimals);
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function formatMarkdown(text) {
  if (!text) return '';
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/\n\n/g, '<br><br>')
    .replace(/\n/g, '<br>');
}

// -------------------------------------------------------------
// OVERSEAS CERTIFICATION (KOTRA overseasAuthInfo Open API)
// -------------------------------------------------------------
async function searchOverseasAuth() {
  const kwInput = document.getElementById('authSearchInput');
  const cntrSelect = document.getElementById('authCountryFilter');
  const kw = kwInput ? kwInput.value.trim() : '';
  const cntr = cntrSelect ? cntrSelect.value : '';

  const container = document.getElementById('overseasAuthContainer');
  if (!container) return;

  container.innerHTML = `
    <div class="col-span-2 text-center py-6 text-slate-400 text-xs flex items-center justify-center space-x-2">
      <span class="w-3 h-3 rounded-full bg-blue-500 animate-ping"></span>
      <span>공공데이터 KOTRA 해외규격인증 정보를 조회 중입니다...</span>
    </div>
  `;

  try {
    const res = await fetch(`/api/overseas-auth?keyword=${encodeURIComponent(kw)}&country=${encodeURIComponent(cntr)}`);
    if (res.ok) {
      const data = await res.json();
      renderOverseasAuth(data);
      return;
    }
  } catch (e) {
    console.warn('Overseas auth API fetch failed');
  }

  // Fallback rendering
  renderOverseasAuth({
    source: 'KOTRA & 중기부 해외인증 표준 데이터셋',
    totalCount: 0,
    items: []
  });
}

function renderOverseasAuth(data) {
  const container = document.getElementById('overseasAuthContainer');
  const sourceEl = document.getElementById('authDataSource');
  const countEl = document.getElementById('authCountBadge');

  if (sourceEl) sourceEl.textContent = `데이터 소스: ${data.source}`;
  if (countEl) countEl.textContent = `조회 결과: ${data.totalCount}건`;

  if (!container) return;
  container.innerHTML = '';

  const items = data.items || [];
  if (items.length === 0) {
    container.innerHTML = `
      <div class="col-span-2 text-center py-8 text-slate-400 text-xs bg-slate-50 rounded-xl border border-slate-200">
        일치하는 해외 규격 인증 정보가 없습니다. 다른 검색어를 입력해 보세요.
      </div>
    `;
    return;
  }

  items.forEach(item => {
    const card = document.createElement('div');
    card.className = 'p-4 bg-slate-50 hover:bg-white rounded-xl border border-slate-200 hover:border-blue-300 hover:shadow-sm transition space-y-2.5 text-xs';
    card.innerHTML = `
      <div class="flex items-start justify-between">
        <div>
          <div class="flex items-center space-x-2">
            <span class="font-extrabold text-sm text-slate-900">${item.authNm}</span>
            <span class="text-[10px] font-bold px-1.5 py-0.5 rounded ${item.mandatory && item.mandatory.includes('필수') ? 'bg-red-100 text-red-700' : 'bg-slate-200 text-slate-700'}">${item.mandatory || '인증요건'}</span>
          </div>
          <div class="flex items-center space-x-2 mt-1 text-[11px] text-slate-500">
            <span><i class="fa-solid fa-earth-americas text-blue-500 mr-1"></i>${item.cntrNm || item.cntrCd}</span>
            <span>•</span>
            <span class="font-medium text-slate-700">${item.field || '전체 품목'}</span>
          </div>
        </div>
      </div>

      <p class="text-slate-600 text-xs leading-relaxed">${item.desc}</p>

      <div class="grid grid-cols-2 gap-2 p-2.5 bg-white rounded-lg border border-slate-200 text-[11px]">
        <div>
          <span class="text-slate-400 block">소요 기간 / 비용:</span>
          <span class="font-bold text-slate-800">${item.period || '-'} / ${item.cost || '-'}</span>
        </div>
        <div>
          <span class="text-slate-400 block">인증 기관:</span>
          <span class="font-bold text-slate-800 truncate block">${item.agency || '-'}</span>
        </div>
      </div>

      ${item.tip ? `
        <div class="p-2 bg-amber-50 rounded-lg border border-amber-200 text-[11px] text-amber-900 leading-snug">
          <i class="fa-solid fa-lightbulb text-amber-500 mr-1"></i>
          <strong>초보 팁:</strong> ${item.tip}
        </div>
      ` : ''}

      <div class="pt-2 border-t border-slate-200 flex items-center justify-between">
        <span class="text-[10px] text-slate-400">정부 지원 바우처 연계 가능</span>
        <button onclick="askDoctorAboutAuth('${item.authNm.replace(/'/g, "\\'")}', '${item.cntrNm || item.cntrCd}')" class="text-blue-600 font-bold hover:underline flex items-center space-x-1">
          <i class="fa-solid fa-robot text-[10px]"></i>
          <span>AI 상세 상담 &gt;</span>
        </button>
      </div>
    `;
    container.appendChild(card);
  });
}

function askDoctorAboutAuth(authNm, cntr) {
  switchTab('chatbot');
  sendQuickPrompt(`${cntr} 시장 진출 시 '${authNm}' 인증 획득 절차와 초보 소상공인이 주의해야 할 점을 알려주세요.`);
}
