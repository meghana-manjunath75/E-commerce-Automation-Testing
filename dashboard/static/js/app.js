const state = {
  project:null, agentHistory:[], suiteHistory:[], cases:[], run:null,
  currentPlan:null, currentExecution:null, eventSource:null,
  suiteTimer:null, suiteRunId:null, suiteScreenshotSignature:null
};

const titles={overview:"Overview",agent:"AI Testing Agent",runner:"Test Runner","test-cases":"Test Cases",history:"Execution History",reports:"Reports & Analytics",settings:"Settings"};
const templates={
  duplicate:{url:"http://127.0.0.1:3000/register",prompt:"Register a user using a valid email address. Attempt registration again using the same email address. Verify that duplicate registration is prevented and an appropriate error is displayed.",expected:"Duplicate registration must be rejected with a meaningful validation message.",data:{name:"Test User",email:"testuser@example.com",password:"StrongPassword@123",confirm_password:"StrongPassword@123"}},
  empty:{url:"http://127.0.0.1:3000/register",prompt:"Submit the registration form with empty fields and verify that required validation errors are displayed.",expected:"Application prevents submission and shows required-field validation.",data:{}},
  invalid:{url:"http://127.0.0.1:3000/login",prompt:"Attempt to sign in to Morrow Market using invalid credentials and verify that an authentication error is shown.",expected:"Sign-in is rejected and an error message is displayed.",data:{username:"invalid_user",password:"wrong_password"}},
  search:{url:"http://127.0.0.1:3000/login",prompt:"Sign in to Morrow Market and search or sort the local product catalogue.",expected:"Matching storefront products are displayed after searching or sorting.",data:{username:"standard_user",password:"secret_sauce"}},
  checkout:{url:"http://127.0.0.1:3000/login",prompt:"Sign in to Morrow Market, add a product, complete the safe demo checkout, and verify the order confirmation.",expected:"The local demo checkout completes and displays its confirmation.",data:{first_name:"Niveditha",last_name:"BN",postal_code:"560001"}},
  logout:{url:"http://127.0.0.1:3000/login",prompt:"Sign in to Morrow Market, sign out, and verify that the local sign-in page is shown.",expected:"Signing out returns to the Morrow Market sign-in page.",data:{username:"standard_user",password:"secret_sauce"}}
};

async function fetchJson(url,options={}) {
  const response=await fetch(url,options);
  let data;
  try{data=await response.json()}catch{data={}}
  if(!response.ok)throw new Error(data.detail||`Request failed (${response.status})`);
  return data;
}
function toast(message,type="info"){
  const el=document.createElement("div");el.className=`toast ${type}`;el.textContent=message;
  document.getElementById("toastContainer").appendChild(el);setTimeout(()=>el.remove(),4200);
}
function esc(value){
  return String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[c]));
}
function switchSection(key){
  document.querySelectorAll(".nav-item").forEach(b=>b.classList.toggle("active",b.dataset.section===key));
  document.querySelectorAll(".view-section").forEach(s=>s.classList.toggle("active",s.id===`section-${key}`));
  document.getElementById("headerTitle").textContent=titles[key]||"Workspace";
  document.getElementById("sidebar").classList.remove("open");
  history.replaceState(null,"",`#${key}`);
  window.scrollTo({top:0,behavior:"smooth"});
}
function statusClass(status){
  const s=String(status||"");
  if(["PASS","Passed","Completed","llm","success"].includes(s))return "success";
  if(["FAIL","Failed","ERROR","Error","fail"].includes(s))return "fail";
  if(["Skipped","BLOCKED","Running","Pending"].includes(s))return s.toLowerCase();
  return "neutral";
}
function pill(status){return `<span class="status-pill status-${esc(status)}">${esc(status||"Pending")}</span>`}
function duration(value){if(value===null||value===undefined||value==="")return "-";return `${Number(value).toFixed(1)}s`}
function formatDate(value){if(!value)return "-";const d=new Date(value);return Number.isNaN(d.valueOf())?"-":d.toLocaleString()}

async function loadProject(){
  try{
    const [project,agent]=await Promise.all([fetchJson("/api/project"),fetchJson("/api/agent/status")]);
    state.project=project;
    document.getElementById("topProjectName").textContent=project.project_name.replace(" Automation"," Suite");
    document.getElementById("settingProject").textContent=project.project_name;
    document.getElementById("settingTarget").textContent=project.target_website||"-";
    document.getElementById("settingFramework").textContent=project.framework||"-";
    document.getElementById("settingRunner").textContent=project.test_runner||"-";
    document.getElementById("settingBrowser").textContent=project.browser||"Chrome";
    document.getElementById("settingDimensions").textContent=project.window_width&&project.window_height?`${project.window_width} × ${project.window_height}`:"-";
    document.getElementById("settingWait").textContent=project.explicit_wait_seconds?`${project.explicit_wait_seconds}s`:"-";
    document.getElementById("headedToggle").checked=true;
    document.getElementById("settingsHeaded").checked=true;
    document.getElementById("kpiTotal").textContent=project.total_tests||"-";
    document.getElementById("kpiTotalMeta").textContent=`${project.browser||"Browser"} · ${project.test_runner||"Pytest"}`;
    document.getElementById("engineLabel").textContent=project.is_running?"Running":"Ready";
    document.getElementById("engineDot").style.background=project.is_running?"var(--running)":"var(--success)";
    const label=agent.llm_configured?`LLM · ${agent.model||"configured"}`:"Rule-based fallback";
    document.getElementById("agentModePill").textContent=label;
    document.getElementById("agentModePill").className=`status-pill status-${agent.llm_configured?"llm":"rule_based_fallback"}`;
    document.getElementById("providerLabel").textContent=agent.llm_configured?"LLM provider configured":"Rule-based planner active";
    document.getElementById("providerDetail").textContent=agent.llm_configured?"Server environment provides API access":"No LLM API key detected";
  }catch(error){toast(`Failed to load project: ${error.message}`,"error")}
}

async function loadCases(){
  try{
    const [data,latest]=await Promise.all([fetchJson("/api/test-cases"),fetchJson("/api/latest-results")]);
    const latestById=new Map((latest.test_cases||[]).map(result=>[result.test_case_id,result]));
    state.cases=(data.test_cases||[]).map(tc=>{
      const result=latestById.get(tc.test_id);
      return {...tc,...(result||{}),test_id:tc.test_id,name:tc.name,module:tc.module,nodeid:tc.nodeid,status:result?.status||"Pending",duration:result?.duration||0,error_message:result?.error_message||""};
    });
    document.getElementById("suiteTotalCount").textContent=state.cases.length;
    const completed=state.cases.filter(tc=>["Passed","Failed","Skipped"].includes(tc.status)).length;
    const passed=state.cases.filter(tc=>tc.status==="Passed").length;
    const failed=state.cases.filter(tc=>tc.status==="Failed").length;
    const skipped=state.cases.filter(tc=>tc.status==="Skipped").length;
    document.getElementById("suiteTotalCount").textContent=state.cases.length;
    document.getElementById("suiteCompleted").textContent=`${completed} / ${state.cases.length}`;
    document.getElementById("suitePassed").textContent=passed;
    document.getElementById("suiteFailed").textContent=failed;
    document.getElementById("suiteSkipped").textContent=skipped;
    document.getElementById("suiteProgress").style.width=`${state.cases.length?Math.round(completed/state.cases.length*100):0}%`;
    document.getElementById("suitePassBar").style.width=`${state.cases.length?passed/state.cases.length*100:0}%`;
    document.getElementById("suiteFailBar").style.width=`${state.cases.length?failed/state.cases.length*100:0}%`;
    document.getElementById("suiteSkipBar").style.width=`${state.cases.length?skipped/state.cases.length*100:0}%`;
    if(latest.overall_journey?.status){
      const overall=latest.overall_journey;
      document.getElementById("suiteStatus").textContent=overall.status;
      document.getElementById("suiteStatus").className=`status-pill status-${overall.status}`;
      document.getElementById("suiteDuration").textContent=duration(overall.duration);
      document.getElementById("currentTestName").textContent=overall.failed_stage?`Customer journey stopped at ${overall.failed_stage}`:"12-stage customer journey";
      document.getElementById("currentTestStatus").textContent=overall.status;
      document.getElementById("currentTestStatus").className=`status-pill status-${overall.status}`;
      document.getElementById("currentTestDescription").textContent=overall.failure_reason||"Latest result from the complete ordered journey.";
      document.getElementById("currentTestAction").textContent=overall.failed_stage?"Execution stopped at the failed stage.":"All 12 stages completed.";
      document.getElementById("currentExpectedResult").textContent="All 12 ordered customer journey stages pass.";
      document.getElementById("currentActualResult").textContent=overall.status==="Passed"?"All 12 stages passed.":overall.failure_reason||overall.status;
      const error=document.getElementById("currentTestError");
      error.textContent=overall.failure_reason||"";
      error.classList.toggle("hidden",!error.textContent);
    }
    populateCategoryFilter();renderCases();renderRunnerCases();
  }catch(error){toast(`Failed to load test cases: ${error.message}`,"error")}
}
function categoryFromTest(tc){
  const n=tc.name.toLowerCase();
  if(n.includes("login")||n.includes("registration"))return "Authentication";
  if(n.includes("browse")||n.includes("search")||n.includes("sort"))return "Catalogue";
  if(n.includes("cart")||n.includes("product"))return "Cart";
  if(n.includes("checkout")||n.includes("order"))return "Checkout";
  if(n.includes("logout"))return "Session";
  if(n.includes("inventory"))return "Inventory";
  return "Regression";
}
function populateCategoryFilter(){
  const select=document.getElementById("caseCategoryFilter");const categories=[...new Set(state.cases.map(categoryFromTest))];
  select.innerHTML='<option value="All">All categories</option>'+categories.map(c=>`<option>${esc(c)}</option>`).join("");
}
function filteredCases(){
  const search=(document.getElementById("caseSearch")?.value||"").toLowerCase();
  const status=document.getElementById("caseStatusFilter")?.value||"All";
  const category=document.getElementById("caseCategoryFilter")?.value||"All";
  return state.cases.filter(tc=>{
    const hay=`${tc.test_id} ${tc.name} ${tc.description}`.toLowerCase();
    return hay.includes(search)&&(status==="All"||tc.status===status)&&(category==="All"||categoryFromTest(tc)===category);
  });
}
function renderCases(){
  const body=document.getElementById("testCasesBody");const rows=filteredCases();
  body.innerHTML=rows.length?rows.map(tc=>`<tr><td><strong>${esc(tc.test_id)}</strong></td><td class="mono">${esc(tc.name)}</td><td>${esc(tc.description||"-")}</td><td>${esc(categoryFromTest(tc))}</td><td>${pill(tc.status)}</td><td class="mono">${tc.duration?`${Number(tc.duration).toFixed(2)}s`:"-"}</td><td><button class="table-action" onclick='openCase("${esc(tc.test_id)}")'>Details</button></td></tr>`).join(""):`<tr><td colspan="7" class="empty-cell">No test cases match the selected filters.</td></tr>`;
}
function renderRunnerCases(){
  const body=document.getElementById("runnerCasesBody");
  const activeTest=(state.run?.tests||[]).find(test=>test.status==="Running")||[...(state.run?.tests||[])].find(test=>test.status==="Failed")||[...(state.run?.tests||[])].reverse().find(test=>test.status==="Passed");
  const activeId=activeTest?.test_id;
  body.innerHTML=state.cases.length?state.cases.map(tc=>{
    const active=tc.test_id===activeId;
    const statusResult={
      Passed:"Passed",
      Failed:"Failed",
      Skipped:"Skipped",
      Running:"Executing",
      Pending:"Not run"
    }[tc.status]||tc.status;
    const actual=tc.error_message?tc.error_message.split("\n").slice(-1)[0]:(tc.actual_result||statusResult);
    const screenshot=tc.screenshot&&state.run?.run_id
      ?`<a class="table-action" href="/api/test-runs/${encodeURIComponent(state.run.run_id)}/screenshots/${encodeURIComponent(tc.screenshot)}" target="_blank" rel="noopener">View</a>`
      :"-";
    const runAction="-";
    return `<tr class="${active?"active-test-row":""}"><td><strong>${esc(tc.test_id)}</strong></td><td><strong>${esc(tc.name)}</strong><div class="mono" style="color:var(--secondary);font-size:10.5px">${esc(tc.module||"")}</div></td><td>${esc(tc.description||"-")}</td><td>${pill(tc.status)}</td><td>${esc(tc.current_action||"-")}</td><td>${esc(tc.expected_result||"-")}</td><td class="${tc.error_message?"result-error":""}" title="${esc(tc.actual_result||tc.error_message||"")}">${esc(actual)}</td><td>${screenshot}</td><td class="mono">${tc.duration?`${Number(tc.duration).toFixed(2)}s`:"-"}</td><td>${runAction}</td></tr>`;
  }).join(""):`<tr><td colspan="10" class="empty-cell">No test cases were returned by the backend.</td></tr>`;
}
window.openCase=testId=>{
  const tc=state.cases.find(c=>c.test_id===testId);if(!tc)return;
  document.getElementById("modalTitle").textContent=`${tc.test_id} · ${tc.name}`;
  document.getElementById("modalBody").textContent=JSON.stringify({test_id:tc.test_id,name:tc.name,description:tc.description,module:tc.module,nodeid:tc.nodeid,status:tc.status,duration:tc.duration,expected_result:tc.expected_result||"",actual_result:tc.actual_result||"",error_message:tc.error_message||"",screenshot:tc.screenshot||null},null,2);
  document.getElementById("detailModal").classList.remove("hidden");
};

async function loadLatest(){
  try{
    const data=await fetchJson("/api/latest-results");
    const openReport=document.getElementById("latestHtmlOpen");
    const downloadReport=document.getElementById("latestHtmlDownload");
    if(data.report_available){
      openReport.href=data.report_url;openReport.classList.remove("disabled");
      downloadReport.href=data.report_url;downloadReport.classList.remove("disabled");
      const runnerReport=document.getElementById("suiteReportLink");
      runnerReport.href=data.report_url;runnerReport.classList.remove("hidden");
    }else{
      openReport.classList.add("disabled");downloadReport.classList.add("disabled");
    }
    const total=data.total||data.test_cases?.length||0,passed=data.passed||0,failed=data.failed||0,skipped=data.skipped||0;
    document.getElementById("kpiPassed").textContent=passed;
    document.getElementById("kpiFailed").textContent=failed;
    const rate=total?Math.round(passed/total*100):0;
    document.getElementById("kpiRate").textContent=`${rate}%`;
    document.getElementById("kpiPassedMeta").textContent=total?`${passed} of ${total} cases`:"No latest result";
    document.getElementById("kpiFailedMeta").textContent=failed?`${failed} failing cases`:"No failing cases";
    document.getElementById("kpiRateMeta").textContent=skipped?`${skipped} skipped`:"Current suite";
    document.getElementById("healthRate").textContent=`${rate}%`;
    document.getElementById("healthPassed").textContent=passed;document.getElementById("healthFailed").textContent=failed;document.getElementById("healthSkipped").textContent=skipped;
    document.getElementById("healthRing").style.setProperty("--health-angle",`${rate*3.6}deg`);
    document.getElementById("healthStatus").textContent=failed?"Attention needed":total?"Healthy":"No results";
    document.getElementById("healthStatus").className=`status-pill ${failed?"status-FAIL":total?"status-PASS":"status-neutral"}`;
    document.getElementById("reportTotal").textContent=total;
    document.getElementById("reportPass").textContent=`${rate}%`;
    document.getElementById("reportFail").textContent=`${total?Math.round(failed/total*100):0}%`;
    document.getElementById("reportDuration").textContent=duration(data.total_duration);
  }catch(error){
    document.getElementById("kpiPassed").textContent="-";document.getElementById("kpiFailed").textContent="-";document.getElementById("kpiRate").textContent="-";
  }
}

async function loadHistory(){
  try{
    const [agentData,suiteData]=await Promise.all([fetchJson("/api/history"),fetchJson("/api/test-runs/history")]);
    state.agentHistory=agentData.history||[];state.suiteHistory=suiteData.history||[];
    renderHistory();renderOverviewActivity();renderAgentReports();renderSuiteReports();renderTrend();
    await restoreLatestSuite();
  }catch(error){toast(`Failed to load history: ${error.message}`,"error")}
}
function combinedHistory(){
  const agent=state.agentHistory.map(h=>({id:h.execution_id,type:"AI agent",timestamp:h.timestamp,duration:h.duration,passed:h.verdict==="PASS"?1:0,failed:h.verdict==="FAIL"?1:h.verdict==="ERROR"?1:0,result:h.verdict,raw:h}));
  const suite=state.suiteHistory.map(h=>({id:h.run_id,type:"Pytest suite",timestamp:h.timestamp,duration:h.duration,passed:h.passed,failed:h.failed,result:h.status,raw:h}));
  return [...agent,...suite].sort((a,b)=>new Date(b.timestamp||0)-new Date(a.timestamp||0));
}
function renderOverviewActivity(){
  const rows=combinedHistory().slice(0,6);const body=document.getElementById("overviewActivity");
  body.innerHTML=rows.length?rows.map(h=>`<tr><td class="mono"><strong>${esc(h.id)}</strong></td><td>${esc(h.type)}</td><td>${esc(formatDate(h.timestamp))}</td><td class="mono">${duration(h.duration)}</td><td>${pill(h.result)}</td><td><button class="table-action" onclick='inspectCombined("${esc(h.id)}","${esc(h.type)}")'>Inspect</button></td></tr>`).join(""):`<tr><td colspan="6" class="empty-cell">No execution activity yet.</td></tr>`;
}
function renderHistory(){
  const search=(document.getElementById("historySearch")?.value||"").toLowerCase();
  const type=document.getElementById("historyTypeFilter")?.value||"All";
  const status=document.getElementById("historyStatusFilter")?.value||"All";
  const rows=combinedHistory().filter(h=>`${h.id} ${h.type} ${h.result}`.toLowerCase().includes(search)&&(type==="All"||h.type===type)&&(status==="All"||h.result===status));
  document.getElementById("historyBody").innerHTML=rows.length?rows.map(h=>`<tr><td class="mono"><strong>${esc(h.id)}</strong></td><td>${esc(h.type)}</td><td>${esc(formatDate(h.timestamp))}</td><td class="mono">${duration(h.duration)}</td><td>${h.passed}</td><td>${h.failed}</td><td>${pill(h.result)}</td><td><button class="table-action" onclick='inspectCombined("${esc(h.id)}","${esc(h.type)}")'>View</button></td></tr>`).join(""):`<tr><td colspan="8" class="empty-cell">No matching executions.</td></tr>`;
}
window.inspectCombined=(id,type)=>{
  if(type==="AI agent")inspectExecution(id);else {
    const url=`/api/test-runs/${encodeURIComponent(id)}/report`;
    window.open(url,"_blank","noopener");
  }
};

async function inspectExecution(id){
  try{
    const rec=await fetchJson(`/api/execution/${encodeURIComponent(id)}`);
    if(rec.generated_plan)renderPlan(rec.generated_plan);
    renderAgentExecution(rec);switchSection("agent");
  }catch(error){toast(error.message,"error")}
}

async function generatePlan(){
  let data={};try{data=JSON.parse(document.getElementById("agentData").value.trim()||"{}")}catch(error){throw new Error(`Invalid JSON test data: ${error.message}`)}
  return fetchJson("/api/plan",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({website_url:document.getElementById("agentUrl").value.trim(),prompt:document.getElementById("agentPrompt").value.trim(),expected_behavior:document.getElementById("agentExpected").value.trim(),test_data:data})}).then(r=>r.plan);
}
function renderPlan(plan){
  state.currentPlan=plan;
  document.getElementById("planBadge").textContent=plan.planner_mode==="llm"?"LLM plan":"Rule-based plan";
  document.getElementById("planBadge").className=`status-pill status-${esc(plan.planner_mode)}`;
  const steps=(plan.browser_actions||[]);
  document.getElementById("planContainer").innerHTML=`<ol class="plan-steps">${steps.map((s,i)=>`<li class="plan-step"><span>${i+1}</span><div><code>${esc(s.action)}</code>${esc(s.description)}</div></li>`).join("")}</ol>`;
  document.getElementById("agentActions").textContent=steps.length;
}

function setAgentRunning(running){
  document.getElementById("executeAgentBtn").disabled=running;
  document.getElementById("agentSpinner").classList.toggle("hidden",!running);
  document.getElementById("executeAgentBtn").querySelector("svg").classList.toggle("hidden",running);
}
function renderAgentExecution(rec){
  state.currentExecution=rec;
  document.getElementById("activeExecutionId").textContent=rec.execution_id;
  const running=rec.status==="Running";
  document.getElementById("agentVerdict").textContent=running?"Running":rec.verdict;
  document.getElementById("agentVerdict").className=`status-pill status-${running?"Running":esc(rec.verdict)}`;
  document.getElementById("agentDuration").textContent=rec.duration?duration(rec.duration):"Running";
  const steps=rec.execution_steps||[];const done=steps.filter(s=>!["Pending","Running"].includes(s.status)).length;
  document.getElementById("agentStepLabel").textContent=`${done} / ${steps.length} steps`;
  document.getElementById("agentProgress").style.width=`${steps.length?Math.round(done/steps.length*100):0}%`;
  document.getElementById("agentActions").textContent=steps.length||"-";
  document.getElementById("agentStepsBody").innerHTML=steps.length?steps.map(s=>`<tr><td>${s.step_number}</td><td><strong>${esc(s.action)}</strong><div style="color:var(--secondary);font-size:10.5px">${esc(s.description||"")}</div></td><td>${pill(s.status)}</td><td class="mono">${s.duration?duration(s.duration):"-"}</td></tr>`).join(""):`<tr><td colspan="4" class="empty-cell">Waiting for execution.</td></tr>`;
  document.getElementById("agentAssertions").innerHTML=(rec.assertion_results||[]).length?(rec.assertion_results||[]).map(a=>`<div class="assertion-item ${a.passed?"pass":"fail"}"><strong>${a.passed?"PASS":"FAIL"}:</strong> ${esc(a.rule)}</div>`).join(""):`<div class="empty-inline">No assertions recorded.</div>`;
  document.getElementById("agentLogs").innerHTML=(rec.logs||[]).length?(rec.logs||[]).map(l=>`<div class="log-line log-${esc(l.level)}">[${esc(l.level)}] ${esc(l.message)}</div>`).join(""):`<div class="console-empty">Waiting for execution...</div>`;
  const shots=rec.screenshots||[];document.getElementById("screenshotCount").textContent=`${shots.length} capture${shots.length===1?"":"s"}`;
  document.getElementById("agentScreenshots").innerHTML=shots.length?shots.map(s=>`<div class="screenshot-card"><a href="${esc(s.url)}" target="_blank" rel="noopener"><img src="${esc(s.url)}" alt="${esc(s.filename)}" /></a><div class="mono">${esc(s.label||s.filename)}</div></div>`).join(""):`<div class="empty-inline">Screenshots will appear here.</div>`;
}
function subscribeExecution(id){
  if(state.eventSource)state.eventSource.close();
  setAgentRunning(true);switchSection("agent");
  state.eventSource=new EventSource(`/api/execution/${encodeURIComponent(id)}/stream`);
  state.eventSource.onmessage=async event=>{
    const rec=JSON.parse(event.data);renderAgentExecution(rec);
    if(rec.status==="Completed"||rec.status==="Error"){state.eventSource.close();state.eventSource=null;setAgentRunning(false);await loadHistory();toast(`Execution finished: ${rec.verdict}`,rec.verdict==="PASS"?"success":"error")}
  };
  state.eventSource.onerror=()=>{if(state.eventSource){state.eventSource.close();state.eventSource=null}setAgentRunning(false)};
}
async function executeAgent(){
  try{
    const plan=await generatePlan();renderPlan(plan);
    let data=JSON.parse(document.getElementById("agentData").value.trim()||"{}");
    const response=await fetchJson("/api/execute",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({website_url:document.getElementById("agentUrl").value.trim(),prompt:document.getElementById("agentPrompt").value.trim(),expected_behavior:document.getElementById("agentExpected").value.trim(),test_data:data,plan,headed:document.getElementById("headedToggle").checked})});
    toast(`Started execution ${response.execution_id}`,"info");subscribeExecution(response.execution_id);
  }catch(error){toast(error.message,"error");setAgentRunning(false)}
}

async function runPytest(nodeid=null,demoMode=false){
  try{
    const body={headed:true,demo_mode:demoMode};if(nodeid)body.nodeid=nodeid;
    const response=await fetchJson("/api/run-tests",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
    if(!response.run_id)throw new Error("The test runner API did not return a run ID.");
    state.suiteRunId=response.run_id;document.getElementById("suiteRunId").textContent=response.run_id;
    document.getElementById("suiteStatus").textContent="Running";document.getElementById("suiteStatus").className="status-pill status-Running";
    document.getElementById("runSuiteBtn").disabled=true;document.getElementById("runDemoBtn").disabled=true;
    document.getElementById(demoMode?"demoSpinner":"suiteSpinner").classList.remove("hidden");
    document.getElementById("suiteModeLabel").textContent=demoMode?"Visible demo · one continuous customer session":"Atomic 12-stage customer journey";
    document.getElementById("suiteReportLink").classList.add("hidden");
    state.run=null;state.suiteScreenshotSignature=null;
    document.getElementById("suiteScreenshots").innerHTML='<div class="empty-inline">Failure screenshots will appear here.</div>';
    document.getElementById("suiteScreenshotCount").textContent="0 captures";
    state.cases=state.cases.map(tc=>({...tc,status:"Pending",duration:0,current_action:"",error_message:"",expected_result:"",actual_result:"",screenshot:null}));
    document.getElementById("suitePassed").textContent="0";
    document.getElementById("suiteFailed").textContent="0";
    document.getElementById("suiteSkipped").textContent="0";
    document.getElementById("suiteRunningCount").textContent="0";
    document.getElementById("suiteCompleted").textContent=`0 / ${nodeid?1:state.cases.length}`;
    document.getElementById("suiteProgress").style.width="0%";
    renderCases();renderRunnerCases();
    if(state.suiteTimer)clearInterval(state.suiteTimer);
    state.suiteTimer=setInterval(()=>pollSuite(response.run_id),1200);
    await pollSuite(response.run_id);
  }catch(error){toast(error.message,"error")}
}
function renderSuiteState(run){
  state.run=run;
  const tests=run.tests||[];
  const overall=run.overall_journey||{};
  const previousByNodeid=new Map(state.cases.map(tc=>[tc.nodeid,tc]));
  state.cases=tests.map(result=>({
    ...(previousByNodeid.get(result.nodeid)||{}),
    ...result,
    current_action:result.current_action||"",
    error_message:result.error_message||"",
    expected_result:result.expected_result||"",
    actual_result:result.actual_result||"",
    screenshot:result.screenshot||null
  }));
  renderCases();renderRunnerCases();
  const activeTest=tests.find(test=>test.status==="Running")||tests.find(test=>test.status==="Failed")||[...tests].reverse().find(test=>test.status==="Passed");
  document.getElementById("currentTestStatus").textContent=activeTest?.status||"Pending";
  document.getElementById("currentTestStatus").className=`status-pill status-${activeTest?.status||"Pending"}`;
  document.getElementById("currentTestName").textContent=overall.failed_stage?`Customer journey stopped at ${overall.failed_stage}`:activeTest?`${activeTest.test_id} · ${activeTest.name}`:"No test is running";
  document.getElementById("currentTestDescription").textContent=activeTest?.description||"Waiting for execution.";
  document.getElementById("currentTestAction").textContent=activeTest?.current_action||"Waiting for execution.";
  document.getElementById("currentExpectedResult").textContent=activeTest?.expected_result||"-";
  document.getElementById("currentActualResult").textContent=activeTest?.actual_result||"-";
  const testError=document.getElementById("currentTestError");
  testError.textContent=activeTest?.error_message||run.error||"";
  testError.classList.toggle("hidden",!testError.textContent);
  const screenshotLink=document.getElementById("currentTestScreenshot");
  if(activeTest?.screenshot){
    screenshotLink.href=`/api/test-runs/${encodeURIComponent(run.run_id)}/screenshots/${encodeURIComponent(activeTest.screenshot)}`;
    screenshotLink.classList.remove("hidden");
  }else screenshotLink.classList.add("hidden");
  const c=run.counts||{total:tests.length,passed:0,failed:0,skipped:0,running:0,completed:0};
  const total=c.total??state.cases.length;
  document.getElementById("suiteTotalCount").textContent=total;
  document.getElementById("suiteRunningCount").textContent=c.running||0;
  document.getElementById("suitePassed").textContent=c.passed||0;
  document.getElementById("suiteFailed").textContent=c.failed||0;
  document.getElementById("suiteSkipped").textContent=c.skipped||0;
  document.getElementById("suiteCompleted").textContent=`${c.completed||0} / ${total}`;
  document.getElementById("suiteDuration").textContent=duration(run.duration);
  document.getElementById("suiteProgress").style.width=`${total?Math.round((c.completed||0)/total*100):0}%`;
  document.getElementById("suitePassBar").style.width=`${total?c.passed/total*100:0}%`;
  document.getElementById("suiteFailBar").style.width=`${total?c.failed/total*100:0}%`;
  document.getElementById("suiteSkipBar").style.width=`${total?c.skipped/total*100:0}%`;
  const label=run.status==="Running"?"Running":run.status==="Error"?"Error":overall.status==="Passed"?"Passed":overall.status==="Failed"||c.failed?"Failed":"Completed";
  document.getElementById("suiteStatus").textContent=label;
  document.getElementById("suiteStatus").className=`status-pill status-${label==="Failed"?"Failed":label==="Error"?"Error":label==="Running"?"Running":"Completed"}`;
  document.getElementById("runSuiteBtn").disabled=run.status==="Running";
  document.getElementById("runDemoBtn").disabled=run.status==="Running";
  document.getElementById("suiteModeLabel").textContent=run.demo_mode?"Visible demo · one continuous customer session":"Atomic 12-stage customer journey";
  document.getElementById("suiteSpinner").classList.toggle("hidden",run.status!=="Running"||run.demo_mode);
  document.getElementById("demoSpinner").classList.toggle("hidden",run.status!=="Running"||!run.demo_mode);
  document.getElementById("suiteRunId").textContent=run.run_id||"";
  if(run.report_available)setupSuiteReport(run.run_id);
  if(run.run_id)loadSuiteScreenshots(run.run_id).catch(error=>toast(error.message,"error"));
}
async function loadSuiteScreenshots(runId){
  const data=await fetchJson(`/api/test-runs/${encodeURIComponent(runId)}/screenshots`);
  const screenshots=data.screenshots||[];
  const signature=screenshots.map(item=>item.filename).join("|");
  if(signature===state.suiteScreenshotSignature)return;
  state.suiteScreenshotSignature=signature;
  document.getElementById("suiteScreenshotCount").textContent=`${screenshots.length} capture${screenshots.length===1?"":"s"}`;
  document.getElementById("suiteScreenshots").innerHTML=screenshots.length?screenshots.map(item=>`<a class="screenshot-card" href="${esc(item.url)}" target="_blank" rel="noopener"><img src="${esc(item.url)}" alt="Failure screenshot ${esc(item.filename)}" /><div>${esc(item.filename)}</div></a>`).join(""):'<div class="empty-inline">No failure screenshots captured for this run.</div>';
}
async function restoreLatestSuite(){
  const latest=state.project?.active_run_id
    ?{run_id:state.project.active_run_id}
    :state.suiteHistory.find(run=>run.report_available);
  if(!latest||!latest.run_id||!state.cases.length)return;
  const run=await fetchJson(`/api/test-runs/${encodeURIComponent(latest.run_id)}`);
  const expectedIds=state.cases.map(test=>test.test_id);
  const runIds=(run.tests||[]).map(test=>test.test_id);
  if(expectedIds.length!==runIds.length||expectedIds.some((id,index)=>id!==runIds[index]))return;
  renderSuiteState(run);
  if(run.status==="Running"){
    state.suiteRunId=run.run_id;
    if(state.suiteTimer)clearInterval(state.suiteTimer);
    state.suiteTimer=setInterval(()=>pollSuite(run.run_id),1200);
  }
}
async function pollSuite(id){
  try{
    const run=await fetchJson(`/api/test-runs/${encodeURIComponent(id)}`);
    renderSuiteState(run);
    if(run.status!=="Running"){
      clearInterval(state.suiteTimer);state.suiteTimer=null;
      document.getElementById("runSuiteBtn").disabled=false;document.getElementById("runDemoBtn").disabled=false;
      document.getElementById("suiteSpinner").classList.add("hidden");document.getElementById("demoSpinner").classList.add("hidden");
      const counts=run.counts||{passed:0,failed:0};
      await loadHistory();await loadLatest();
      const finalStatus=run.status==="Error"?"Error":counts.failed?"Failed":"Completed";
      toast(`Suite ${finalStatus.toLowerCase()}: ${counts.passed||0} passed, ${counts.failed||0} failed`,counts.failed||run.status==="Error"?"error":"success");
    }
  }catch(error){clearInterval(state.suiteTimer);state.suiteTimer=null;document.getElementById("runSuiteBtn").disabled=false;document.getElementById("runDemoBtn").disabled=false;document.getElementById("suiteSpinner").classList.add("hidden");document.getElementById("demoSpinner").classList.add("hidden");toast(error.message,"error")}
}
function setupSuiteReport(id){
  document.getElementById("latestHtmlOpen").href=`/api/test-runs/${encodeURIComponent(id)}/report`;document.getElementById("latestHtmlOpen").classList.remove("disabled");
  document.getElementById("latestHtmlDownload").href=`/api/test-runs/${encodeURIComponent(id)}/report?download=true`;document.getElementById("latestHtmlDownload").classList.remove("disabled");
  const runnerLink=document.getElementById("suiteReportLink");
  runnerLink.href=`/api/test-runs/${encodeURIComponent(id)}/report`;
  runnerLink.classList.remove("hidden");
}

function renderAgentReports(){
  const body=document.getElementById("agentReportBody");
  body.innerHTML=state.agentHistory.length?state.agentHistory.map(h=>`<tr><td class="mono">${esc(h.execution_id)}</td><td class="mono">${esc(h.website_url)}</td><td>${esc(formatDate(h.timestamp))}</td><td>${pill(h.verdict)}</td><td><a class="table-action" href="/api/execution/${encodeURIComponent(h.execution_id)}/report" target="_blank" rel="noopener">Open report</a></td></tr>`).join(""):`<tr><td colspan="5" class="empty-cell">No AI agent reports available.</td></tr>`;
}
function renderSuiteReports(){
  const body=document.getElementById("suiteReportBody");
  const rows=state.suiteHistory.filter(h=>h.report_available);
  body.innerHTML=rows.length?rows.map(h=>`<tr><td class="mono">${esc(h.run_id)}</td><td>${esc(formatDate(h.timestamp))}</td><td class="mono">${duration(h.duration)}</td><td>${h.passed||0}</td><td>${h.failed||0}</td><td><a class="table-action" href="/api/test-runs/${encodeURIComponent(h.run_id)}/report" target="_blank" rel="noopener">Open report</a></td></tr>`).join(""):`<tr><td colspan="6" class="empty-cell">No persisted suite reports with HTML output.</td></tr>`;
}
function renderTrend(){
  const runs=[...state.suiteHistory].reverse().slice(-8);
  if(!runs.length){
    document.getElementById("reportTrend").innerHTML='<div class="chart-empty"><span></span><p>No persisted suite history</p></div>';
    document.getElementById("trendChart").innerHTML='<div class="chart-empty"><span></span><p>No persisted execution trend</p></div>';
    return;
  }
  const width=620,height=210,padding=24,max=Math.max(...runs.map(r=>r.total||0),1);
  const x=i=>padding+i*(width-padding*2)/Math.max(runs.length-1,1),y=v=>height-padding-(v/max)*(height-padding*2);
  const pass=runs.map((r,i)=>`${x(i)},${y(r.passed||0)}`).join(" ");const fail=runs.map((r,i)=>`${x(i)},${y(r.failed||0)}`).join(" ");
  const chart=`<svg class="chart-svg" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none"><g stroke="var(--border)" stroke-width="1"><line x1="${padding}" y1="${height-padding}" x2="${width-padding}" y2="${height-padding}"/></g><polyline fill="none" stroke="var(--success)" stroke-width="3" points="${pass}"/><polyline fill="none" stroke="var(--failure)" stroke-width="3" points="${fail}"/>${runs.map((r,i)=>`<circle cx="${x(i)}" cy="${y(r.passed||0)}" r="3" fill="var(--success)"/><circle cx="${x(i)}" cy="${y(r.failed||0)}" r="3" fill="var(--failure)"/>`).join("")}</svg>`;
  document.getElementById("reportTrend").innerHTML=chart;
  document.getElementById("trendChart").innerHTML=chart;
}

function applyTheme(theme){
  document.documentElement.dataset.theme=theme==="dark"?"dark":"";
  document.querySelectorAll(".theme-option").forEach(b=>b.classList.toggle("active",b.dataset.theme===theme));
  localStorage.setItem("verityqa-theme",theme);
}
function setGreeting(){
  const hour=new Date().getHours(),greeting=hour<12?"Good morning":hour<18?"Good afternoon":"Good evening";
  document.getElementById("overviewGreeting").textContent=`${greeting}, welcome to VerityQA`;
}

document.addEventListener("DOMContentLoaded",async()=>{
  setGreeting();applyTheme(localStorage.getItem("verityqa-theme")==="dark"?"dark":"light");
  document.querySelectorAll(".nav-item").forEach(b=>b.addEventListener("click",()=>switchSection(b.dataset.section)));
  document.querySelectorAll("[data-goto]").forEach(b=>b.addEventListener("click",()=>switchSection(b.dataset.goto)));
  document.getElementById("mobileMenu").addEventListener("click",()=>document.getElementById("sidebar").classList.toggle("open"));
  document.getElementById("sidebarCollapse").addEventListener("click",()=>document.getElementById("sidebar").classList.toggle("collapsed"));
  document.getElementById("themeToggle").addEventListener("click",()=>applyTheme(document.documentElement.dataset.theme==="dark"?"light":"dark"));
  document.querySelectorAll(".theme-option").forEach(b=>b.addEventListener("click",()=>applyTheme(b.dataset.theme)));
  document.getElementById("closeModal").addEventListener("click",()=>document.getElementById("detailModal").classList.add("hidden"));
  document.getElementById("detailModal").addEventListener("click",e=>{if(e.target.id==="detailModal")e.currentTarget.classList.add("hidden")});
  document.getElementById("notificationBtn").addEventListener("click",()=>toast("No unread execution notifications"));

  document.querySelectorAll("[data-template]").forEach(b=>b.addEventListener("click",()=>{
    const t=templates[b.dataset.template];if(!t)return;
    document.getElementById("agentUrl").value=t.url;document.getElementById("agentPrompt").value=t.prompt;document.getElementById("agentExpected").value=t.expected;document.getElementById("agentData").value=JSON.stringify(t.data,null,2);toast("Prompt template loaded","success");
  }));
  document.getElementById("clearAgentBtn").addEventListener("click",()=>{
    document.getElementById("agentUrl").value="";document.getElementById("agentPrompt").value="";document.getElementById("agentExpected").value="";document.getElementById("agentData").value="{}";
  });
  document.getElementById("generatePlanBtn").addEventListener("click",async()=>{try{renderPlan(await generatePlan());toast("Test plan generated","success")}catch(error){toast(error.message,"error")}});
  document.getElementById("executeAgentBtn").addEventListener("click",executeAgent);
  document.getElementById("runSuiteBtn").addEventListener("click",()=>runPytest());
  document.getElementById("runDemoBtn").addEventListener("click",()=>runPytest(null,true));
  document.getElementById("refreshHistoryBtn").addEventListener("click",loadHistory);
  ["caseSearch","caseStatusFilter","caseCategoryFilter"].forEach(id=>document.getElementById(id).addEventListener(id==="caseSearch"?"input":"change",renderCases));
  ["historySearch","historyTypeFilter","historyStatusFilter"].forEach(id=>document.getElementById(id).addEventListener(id==="historySearch"?"input":"change",renderHistory));
  const initial=location.hash.slice(1);if(titles[initial])switchSection(initial);
  await Promise.all([loadProject(),loadCases(),loadLatest()]);
  await loadHistory();
});
