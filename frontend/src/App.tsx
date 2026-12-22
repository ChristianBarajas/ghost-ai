import {
  useEffect,
  useState,
} from "react";

import type {
  FormEvent,
} from "react";

import "./App.css";

import {
  checkGhostHealth,
  continueGhostAgent,
  getGhostSkills,
  getGhostTasks,
  importGhostApplications,
  runGhostAgent,
} from "./services/ghostApi";

import type {
  AgentRoute,
  GhostSkill,
  GhostTask,
  GhostTaskResult,
  ProjectVerification,
  ResearchResult,
} from "./types/ghost";


function isResearchResult(
  result: GhostTaskResult | null,
): result is ResearchResult {
  return (
    result !== null
    && "key_terms" in result
    && "summary" in result
  );
}


function isProjectVerification(
  result: GhostTaskResult | null,
): result is ProjectVerification {
  return (
    result !== null
    && "project" in result
    && "checks" in result
    && "summary" in result
  );
}


function questionForVariable(
  variable: string,
  skill: string,
) {
  if (
    skill === "verify_project"
    && variable === "project_path"
  ) {
    return "Which project should I verify?";
  }

  return `Provide ${variable}`;
}


type ResultRecord = Record<string, unknown>;

function asRecord(value: unknown): ResultRecord | null {
  return value !== null && typeof value === "object" && !Array.isArray(value)
    ? value as ResultRecord : null;
}

function displayValue(value: unknown): string {
  return typeof value === "string" || typeof value === "number" ? String(value) : "";
}

function readable(value: string): string {
  return value.replace(/_/g, " ");
}

function ApplicationList({ items }: { items: unknown }) {
  if (!Array.isArray(items)) return <p>Application details are unavailable.</p>;
  const records = items.map(asRecord).filter((item): item is ResultRecord => item !== null);
  if (!records.length) return <p>No applications found.</p>;
  return <div className="application-list">{records.map((item, index) => (
    <article className="application-card" key={displayValue(item.id) || index}>
      <div className="application-top">
        <div><h3>{displayValue(item.company) || "Unknown company"}</h3><p>{displayValue(item.role)}</p></div>
        <span className="application-status">{readable(displayValue(item.status) || "Unknown")}</span>
      </div>
      <div className="application-meta">
        {[ ["Applied", item.applied_at], ["Location", item.location], ["Salary", item.salary], ["Source", item.source], ["Days since application", item.age_days], ["Last recorded activity", item.last_recorded_activity], ["Days without recorded activity", item.inactive_days] ].map(([label, value]) => displayValue(value) ? <span key={String(label)}>{String(label)}: {displayValue(value)}</span> : null)}
      </div>
      {displayValue(item.notes) && <p className="application-notes">{displayValue(item.notes)}</p>}
      {typeof item.job_url === "string" && /^https?:\/\//i.test(item.job_url) && <a className="source-link" href={item.job_url} target="_blank" rel="noreferrer">View job posting</a>}
    </article>
  ))}</div>;
}

function applicationIdentity(company: string, role: string) {
  return JSON.stringify([company, role].map(
    (value) => value.trim().split(/\s+/).join(" ").toLowerCase()
  ));
}

function BulkApplicationReview({ emails, existing }: {
  emails: ResultRecord[];
  existing: unknown;
}) {
  const [rows, setRows] = useState(() => emails.map((email) => ({
    email,
    company: displayValue(email.company),
    role: displayValue(email.role),
    applied_at: displayValue(email.email_date),
    selected: false,
    done: false,
  })));

  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");

  const known = new Set(
    (Array.isArray(existing) ? existing : []).map((item: unknown) => {
      const record = asRecord(item);

      return applicationIdentity(
        displayValue(record?.company), displayValue(record?.role)
      );
    })
  );

  const ready = (row: typeof rows[number]) =>
    !row.done && Boolean(row.company.trim() && row.role.trim() && row.applied_at)
    && !known.has(applicationIdentity(row.company, row.role));

  const selected = rows.filter((row) => row.selected && ready(row));
  const countReady = rows.filter(ready).length;

  function change(index: number, value: Partial<typeof rows[number]>) {
    setRows((previous) => previous.map((row, i) =>
      i === index ? { ...row, ...value } : row
    ));
  }

  function selectReady() {
    const seen = new Set<string>();

    setRows(rows.map((row) => {
      const key = applicationIdentity(row.company, row.role);
      const selected = ready(row) && !seen.has(key);

      if (selected) seen.add(key);

      return { ...row, selected };
    }));
  }

  async function save() {
    if (saving || !selected.length) return;

    setSaving(true);
    setMessage("");

    try {
      const result = await importGhostApplications(selected.map((row) => ({
        company: row.company.trim(),
        role: row.role.trim(),
        applied_at: row.applied_at,
      })));

      setRows((previous) => previous.map((row) =>
        row.selected && ready(row)
          ? { ...row, done: true, selected: false } : row
      ));

      setMessage(`Saved ${result.created} applications; skipped ${result.duplicates} duplicates.`);

    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Import failed.");

    } finally {
      setSaving(false);
    }
  }

  return <section className="application-review">
    <h3>Review discovered applications</h3>

    <p>
      {rows.length} candidate emails ·
      {countReady} ready for review ·
      {selected.length} selected
    </p>

    <p className="response-note">
      Dates are suggested from email receipt. Correct them if needed.
      By approving, you confirm the company, role and application date.
      Already recorded matches are excluded. Incomplete rows need your input.
    </p>

    {rows.map((row, index) => {
      const duplicate = known.has(applicationIdentity(row.company, row.role));

      return <article key={displayValue(row.email.id) || index} className="application-card bulk-row">

        <details>
          <summary>{displayValue(row.email.subject)}</summary>
          <p>{displayValue(row.email.sender)}</p>
          <p>{displayValue(row.email.date)}</p>
          <p>{displayValue(row.email.classification_reason)}</p>
          {displayValue(row.email.requisition) && (
            <p>Requisition: {displayValue(row.email.requisition)}</p>
          )}
        </details>

        <div className="bulk-fields">

          <label>Company
            <input value={row.company} maxLength={200}
              disabled={saving || row.done}
              onChange={(e) => change(index, {
                company: e.target.value, selected: false
              })}/>
          </label>

          <label>Job title
            <input value={row.role} maxLength={250}
              disabled={saving || row.done}
              onChange={(e) => change(index, {
                role: e.target.value, selected: false
              })}/>
          </label>

          <label>Application date
            <input type="date" value={row.applied_at}
              disabled={saving || row.done}
              onChange={(e) => change(index, {
                applied_at: e.target.value, selected: false
              })}/>
          </label>

          <label className="bulk-choice">
            <input type="checkbox"
              checked={row.selected && ready(row)}
              disabled={saving || !ready(row)}
              onChange={(e) => change(index, {
                selected: e.target.checked
              })}/>

            {row.done ? "Processed" : duplicate ? "Already recorded"
              : ready(row) ? "Include" : "Missing details"}
          </label>

        </div>
      </article>;
    })}

    <div className="review-actions">

      <button type="button"
        disabled={saving || !countReady}
        onClick={selectReady}>
        Select complete new records
      </button>

      <button type="button"
        disabled={saving}
        onClick={() => setRows(rows.map((row) => ({
          ...row, selected: false
        })))}>
        Clear selection
      </button>

      <button type="button" className="bulk-save"
        disabled={saving || !selected.length}
        onClick={save}>
        {saving ? "Saving..." : `Approve & save ${selected.length}`}
      </button>

    </div>

    {message && <p role="status">{message}</p>}

  </section>;
}


function GmailResult({ task }: { task: GhostTask }) {
  const result = asRecord(task.result);
  if (!result) return <p>Email results unavailable.</p>;

  const emails = Array.isArray(result.emails)
    ? result.emails.map(asRecord).filter(
        (email): email is ResultRecord => email !== null
      )
    : null;

  const confirmations = (emails || []).filter(
    (email) => email.category === "application_confirmation"
  );

  const otherEmails = (emails || []).filter(
    (email) => email.category !== "application_confirmation"
  );

  return <>
    <h2>{task.skill === "discover_job_applications"
      ? "Job-related emails"
      : "Gmail search results"}</h2>
    <p className="response-copy">
      {displayValue(result.count)} matching messages retrieved.
    </p>
    {result.has_more === true && <p className="response-note">
      More matching messages are available. Scan limit: {displayValue(result.limit)}.
    </p>}
    {task.skill === "discover_job_applications" &&
      <p className="response-note">
        Candidate emails from the last 90 days.
        Review them before assigning application statuses.
      </p>}
    {confirmations.length > 0 && (
      <BulkApplicationReview
        emails={confirmations}
        existing={result.existing_applications}
      />
    )}
    {emails === null ? <p className="response-note">
      Email details are not retained in execution history.
    </p> : emails.length === 0 ? <p>No matching emails found.</p> :
      <div className="application-list">
        {otherEmails.map((email, index) =>
          <article className="application-card"
            key={displayValue(email.id) || index}>
            {displayValue(email.category) && (
              <strong className="response-note">
                {displayValue(email.category)
                  .replace(/_/g, " ")
                  .toUpperCase()}
              </strong>
            )}
            <h3>{displayValue(email.subject)}</h3>
            {displayValue(email.company) && (
              <p className="response-copy">
                Company: {displayValue(email.company)}
              </p>
            )}
            {displayValue(email.role) && (
              <p className="response-copy">
                Role: {displayValue(email.role)}
              </p>
            )}
            {displayValue(email.suggested_status) && (
              <p className="response-note">
                Suggested status: {displayValue(email.suggested_status)}
                {" — review required"}
              </p>
            )}
            {displayValue(email.classification_reason) && (
              <p className="response-note">
                {displayValue(email.classification_reason)}
              </p>
            )}
            <p className="response-copy">{displayValue(email.sender)}</p>
            <p className="response-note">{displayValue(email.date)}</p>

          </article>
        )}
      </div>
    }
    <p className="response-note">
      Read-only Gmail access. Email headers are not saved to GHOST memory.
    </p>
  </>;
}

function PersonalResult({ task }: { task: GhostTask }) {
  if (task.provider === "gmail") {
    return <GmailResult key={task.task_id} task={task}/>;
  }

  const result = asRecord(task.result);
  if (!result) return <p>Application data is unavailable.</p>;
  if (task.skill === "analyze_job_applications") {
    const statusCounts = asRecord(result.status_counts) || {};
    const sources = asRecord(result.source_stats) || {};
    return <>
      <h2>Your job search overview</h2>
      <p className="response-copy">Here's what your recorded applications tell us.</p>
      <div className="personal-metrics">
        {[["Applications", result.total_applications], ["Open", result.open_applications], ["Current interview status", result.interview_count], ["Recorded offers / accepted", result.offer_count]].map(([label, value]) => <div key={String(label)}><strong>{displayValue(value) || "—"}</strong><span>{String(label)}</span></div>)}
      </div>
      <h3>Status breakdown</h3>
      <div className="status-breakdown">{Object.entries(statusCounts).map(([status, count]) => <div key={status}><span>{readable(status)}</span><strong>{displayValue(count)}</strong></div>)}</div>
      <p className="response-copy">Status-based response proxy: {displayValue(result.response_rate) || "—"}% · Current interview-status share: {displayValue(result.interview_rate) || "—"}%.</p>
      <p className="response-note">These metrics use current recorded statuses, not a complete history of recruiter replies or interviews.</p>
      {Object.keys(sources).length > 0 && <><h3>Application sources</h3><div className="status-breakdown">{Object.entries(sources).map(([source, data]) => { const stats = asRecord(data); return <div key={source}><span>{source}</span><strong>{displayValue(stats?.applications)} applications · {displayValue(stats?.response_rate)}% status-based response proxy</strong></div>; })}</div></>}
      <h3>Applications to review</h3>
      <p className="response-note">New results use recorded application dates or status updates, with a 7-day review threshold. Older saved results may use application age only. Review before following up.</p>
      <ApplicationList items={result.follow_up_candidates}/>
    </>;
  }
  if (task.skill === "list_job_applications" || task.skill === "find_stale_job_applications") {
    const stale = task.skill === "find_stale_job_applications";
    return <><h2>{stale ? "Applications to review" : "Your job applications"}</h2><p className="response-copy">{stale ? `Review threshold: ${displayValue(result.days) || "14"} days. New results use recorded activity; older saved results may use application age. This does not establish recruiter silence.` : `${Array.isArray(result.applications) ? result.applications.length : "—"} recorded applications.`}</p><ApplicationList items={result.applications}/></>;
  }
  return <><h2>{task.skill === "track_job_application" ? "Application recorded" : "Application status updated"}</h2><ApplicationList items={[result]}/></>;
}

const personalSkills = new Set([
  "search_emails", "discover_job_applications",
  "track_job_application", "update_job_application_status", "list_job_applications",
  "find_stale_job_applications", "analyze_job_applications",
]);

function App() {
  const [
    request,
    setRequest,
  ] = useState(
    "",
  );

  const [
    provider,
    setProvider,
  ] = useState(
    "duckduckgo",
  );

  const [
    task,
    setTask,
  ] = useState<GhostTask | null>(
    null,
  );

  const [
    route,
    setRoute,
  ] = useState<AgentRoute | null>(
    null,
  );

  const [
    originalRequest,
    setOriginalRequest,
  ] = useState<string | null>(
    null,
  );

  const [
    missingInputs,
    setMissingInputs,
  ] = useState<Record<string, string>>(
    {},
  );

  const [
    taskHistory,
    setTaskHistory,
  ] = useState<GhostTask[]>([]);

  const [
    skills,
    setSkills,
  ] = useState<GhostSkill[]>([]);

  const [
    selectedSkill,
    setSelectedSkill,
  ] = useState<GhostSkill | null>(
    null,
  );

  const [
    isRunning,
    setIsRunning,
  ] = useState(false);

  const [
    backendOnline,
    setBackendOnline,
  ] = useState(false);

  const [
    error,
    setError,
  ] = useState<string | null>(
    null,
  );


  async function loadTaskHistory() {
    try {
      const tasks =
        await getGhostTasks();

      setTaskHistory(tasks);
    } catch {
      // History should not block GHOST.
    }
  }


  async function loadSkills() {
    try {
      const learnedSkills =
        await getGhostSkills();

      setSkills(learnedSkills);

      setSelectedSkill(
        learnedSkills.find(
          (skill) =>
            skill.name === "research_topic",
        )
        ?? learnedSkills[0]
        ?? null,
      );
    } catch {
      // Skills should not block GHOST.
    }
  }


  useEffect(() => {
    async function initializeGhost() {
      try {
        await checkGhostHealth();

        setBackendOnline(true);

        await Promise.all([
          loadTaskHistory(),
          loadSkills(),
        ]);
      } catch {
        setBackendOnline(false);
      }
    }

    initializeGhost();
  }, []);


  function selectRoutedSkill(
    skillName: string,
  ) {
    const selected =
      skills.find(
        (skill) =>
          skill.name === skillName,
      );

    if (selected) {
      setSelectedSkill(selected);
    }
  }


  function prepareMissingInputs(
    routed: AgentRoute,
  ) {
    const inputs:
      Record<string, string> = {};

    for (
      const variable
      of routed.missing_variables
    ) {
      inputs[variable] = "";
    }

    setMissingInputs(inputs);
  }


  async function handleSubmit(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    const cleanRequest =
      request.trim();

    if (!cleanRequest) {
      return;
    }

    setIsRunning(true);
    setTask(null);
    setRoute(null);
    setError(null);
    setOriginalRequest(null);
    setMissingInputs({});

    try {
      const response =
        await runGhostAgent({
          request: cleanRequest,
          provider,
        });

      setRoute(response.route);
      setTask(response.task);

      selectRoutedSkill(
        response.route.skill,
      );

      if (!response.routed) {
        setOriginalRequest(null);
        setMissingInputs({});
        setSelectedSkill(null);
        return;
      }

      if (response.executed) {
        await loadTaskHistory();
      } else {
        setOriginalRequest(
          cleanRequest,
        );

        prepareMissingInputs(
          response.route,
        );
      }
    } catch (requestError) {
      if (
        requestError
        instanceof Error
      ) {
        setError(
          requestError.message,
        );
      } else {
        setError(
          "Unknown GHOST error.",
        );
      }
    } finally {
      setIsRunning(false);
    }
  }


  async function handleContinue(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (
      !route
      || !originalRequest
    ) {
      return;
    }

    const suppliedVariables = {
      ...route.variables,
    };

    for (
      const variable
      of route.missing_variables
    ) {
      const value =
        missingInputs[
          variable
        ]?.trim();

      if (value) {
        suppliedVariables[
          variable
        ] = value;
      }
    }

    setIsRunning(true);
    setTask(null);
    setError(null);

    try {
      const response =
        await continueGhostAgent({
          original_request:
            originalRequest,
          skill:
            route.skill,
          confidence:
            route.confidence,
          reason:
            route.reason,
          variables:
            suppliedVariables,
          provider,
        });

      setRoute(response.route);
      setTask(response.task);

      selectRoutedSkill(
        response.route.skill,
      );

      if (response.executed) {
        setOriginalRequest(null);
        setMissingInputs({});

        await loadTaskHistory();
      } else {
        prepareMissingInputs(
          response.route,
        );
      }
    } catch (requestError) {
      if (
        requestError
        instanceof Error
      ) {
        setError(
          requestError.message,
        );
      } else {
        setError(
          "Unknown GHOST error.",
        );
      }
    } finally {
      setIsRunning(false);
    }
  }


  function formatTaskDate(
    date: string | null,
  ) {
    if (!date) {
      return "Unknown time";
    }

    const parsedDate =
      new Date(
        date.replace(
          " ",
          "T",
        ) + "Z",
      );

    return parsedDate.toLocaleString();
  }


  function openHistoryTask(
    historyTask: GhostTask,
  ) {
    if (isRunning) return;
    setTask(historyTask);

    setRoute(null);
    setError(null);
    setOriginalRequest(null);
    setMissingInputs({});

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  }


  const researchResult =
    task
    && isResearchResult(
      task.result,
    )
      ? task.result
      : null;

  const projectResult =
    task
    && isProjectVerification(
      task.result,
    )
      ? task.result
      : null;

  const verifiedRuns =
    taskHistory.filter(
      (historyTask) =>
        historyTask.verified,
    ).length;


  return (
    <main className="ghost-os">
      <header className="system-header">
        <div className="brand-cluster">
          <div className="ghost-emblem">
            <img
              src="/ghost-logo.png"
              alt=""
            />
          </div>

          <div>
            <div className="header-title">
              GHOST
            </div>

            <div className="header-subtitle">
              OBSERVE. LEARN. AUTOMATE.
            </div>
          </div>
        </div>

        <div
          className={
            backendOnline
              ? "system-pill online"
              : "system-pill offline"
          }
        >
          <span />

          {backendOnline
            ? "GHOST ONLINE"
            : "GHOST OFFLINE"}
        </div>
      </header>


      <section className="presence-stage compact-presence">



        <section className="entity-stage">
          <span className="entity-label">
            GHOST // PRESENCE
          </span>

          <span className="entity-state">
            {isRunning
              ? "PROCESSING"
              : "AWAITING DIRECTIVE"}
          </span>

          <div
            className={
              isRunning
                ? "presence-core active"
                : "presence-core"
            }
          >
            <div className="presence-aura" />

            <div className="arc arc-one" />
            <div className="arc arc-two" />
            <div className="arc arc-three" />
            <div className="arc arc-four" />

            <span className="particle particle-one" />
            <span className="particle particle-two" />
            <span className="particle particle-three" />
            <span className="particle particle-four" />
            <span className="particle particle-five" />

            <div className="ghost-wordmark">
              <span className="ghost-name">
                GHOST
              </span>

              <span className="ghost-chevron">
                ▾
              </span>
            </div>
          </div>

          <div className="entity-status">
            STATE //
            {" "}
            <strong>
              {isRunning
                ? "THINKING"
                : "LISTENING"}
            </strong>
          </div>

        </section>



      </section>


      <h1 className="workspace-heading">What can I handle for you?</h1>
      <section className="command-deck">
        <div className="command-label">
          YOUR REQUEST
        </div>

        <form onSubmit={handleSubmit}>
          <div className="command-entry">
            <span className="command-prefix">
              &gt;
            </span>

            <textarea
              value={request}
              onChange={(event) =>
                setRequest(
                  event.target.value,
                )
              }
              rows={2}
              spellCheck={false}
              placeholder="Tell GHOST what you want..."
            />

            <button
              type="submit"
              className="execute-button"
              disabled={
                isRunning
                || !backendOnline
              }
            >
              {isRunning
                ? "PROCESSING"
                : "EXECUTE"}
            </button>
          </div>

          <div className="command-options">
            <div className="provider-control">
              <label>
                WEB PROVIDER
              </label>

              <select
                value={provider}
                onChange={(event) =>
                  setProvider(
                    event.target.value,
                  )
                }
              >
                <option value="duckduckgo">
                  DuckDuckGo
                </option>

                <option value="bing">
                  Bing
                </option>
              </select>
            </div>

            <span className="command-path">
              UNDERSTAND → CHOOSE →
              ACT → VERIFY → REMEMBER
            </span>
          </div>
        </form>
      </section>


      {isRunning && (
        <section className="execution-trace">
          <span className="trace-label">
            EXECUTION
          </span>

          <span className="trace-step active">
            UNDERSTANDING
          </span>

          <div className="trace-line" />

          <span className="trace-step active">
            RESOLVING
          </span>

          <div className="trace-line" />

          <span className="trace-step">
            VERIFYING
          </span>
        </section>
      )}


      {error && (
        <section className="alert-panel">
          <span className="alert-code">
            !
          </span>

          <div>
            <strong>
              GHOST EXECUTION FAILURE
            </strong>

            <p>
              {error}
            </p>
          </div>
        </section>
      )}


      {route && (
        route.skill === "unsupported_request" ||
        route.skill === "clarification_needed"
      ) && (
        <section className="data-panel personal-response">
          <h2>
            {route.skill === "clarification_needed"
              ? "Let's clarify your request"
              : "GHOST cannot perform this task yet"}
          </h2>
          <p className="response-copy">{route.reason}</p>
          <p className="response-note">
            No workflow was executed.
            Clarify or enter a supported request to continue.
          </p>
        </section>
      )}

      {route
        && originalRequest
        && route.missing_variables.length
        > 0 && (
        <section className="input-request-panel">
          <div className="input-request-header">
            <div>
              <span>
                ADDITIONAL INPUT REQUIRED
              </span>

              <h2>
                {questionForVariable(
                  route
                    .missing_variables[0],
                  route.skill,
                )}
              </h2>
            </div>

            <span>
              {route.skill}
            </span>
          </div>

          <form
            className="continue-form"
            onSubmit={handleContinue}
          >
            {route.missing_variables.map(
              (variable) => (
                <label
                  key={variable}
                  className="missing-field"
                >
                  <span>
                    {variable}
                  </span>

                  <input
                    value={
                      missingInputs[
                        variable
                      ]
                      ?? ""
                    }
                    onChange={(event) =>
                      setMissingInputs(
                        (
                          current,
                        ) => ({
                          ...current,
                          [variable]:
                            event.target
                              .value,
                        }),
                      )
                    }
                    placeholder={
                      variable
                      === "project_path"
                        ? "~/Desktop/ghost"
                        : variable
                    }
                  />
                </label>
              ),
            )}

            <button
              type="submit"
              className="continue-button"
              disabled={
                isRunning
                || !backendOnline
              }
            >
              CONTINUE
            </button>
          </form>
        </section>
      )}


      {task && <section className="response-heading" aria-live="polite">
        <div><span className="micro-label">YOUR REQUEST</span><p>{task.query}</p></div>
        <div className="response-brand"><img src="/ghost-logo.png" alt=""/><strong>GHOST</strong><span className={task.verified ? "verification-tag good" : "verification-tag bad"}>{task.verified ? "VERIFIED" : task.success ? "NOT VERIFIED" : "FAILED"}</span></div>
      </section>}
      {task && task.success && task.result && personalSkills.has(task.skill ?? "") && (
        <section className="data-panel personal-response"><PersonalResult task={task}/></section>
      )}
      {task && !task.success && task.result && !researchResult && !projectResult && (
        <section className="alert-panel"><strong>Execution failed</strong><p>{task.error || "GHOST could not complete this request."}</p></section>
      )}
      {task && task.success && task.result && !researchResult && !projectResult && !personalSkills.has(task.skill ?? "") && (
        <section className="data-panel personal-response"><h2>Task result</h2><pre className="raw-result">{JSON.stringify(task.result, null, 2)}</pre></section>
      )}

      {task && researchResult && (
        <section className="data-panel">
          <div className="data-header">
            <div>
              <span className="micro-label">
                RESEARCH RESULT
              </span>

              <h2>
                {researchResult.title
                  ?? task.query}
              </h2>
            </div>

            <span
              className={
                task.verified
                  ? "verification-tag good"
                  : "verification-tag bad"
              }
            >
              {task.verified
                ? "VERIFIED"
                : "NOT VERIFIED"}
            </span>
          </div>

          <div className="data-meta">
            <span>
              {task.skill}
            </span>

            <span>
              {task.provider}
            </span>

            <span>
              TASK {task.task_id}
            </span>
          </div>

          <p className="result-summary">
            {researchResult.summary}
          </p>

          <div className="term-grid">
            {researchResult.key_terms.map(
              (term) => (
                <span key={term}>
                  {term}
                </span>
              ),
            )}
          </div>

          {researchResult.url && (
            <a
              className="source-link"
              href={researchResult.url}
              target="_blank"
              rel="noreferrer"
            >
              OPEN SOURCE //
              {" "}
              {researchResult.domain}
            </a>
          )}
        </section>
      )}


      {task && projectResult && (
        <section className="data-panel">
          <div className="data-header">
            <div>
              <span className="micro-label">
                PROJECT VERIFICATION
              </span>

              <h2>
                {
                  projectResult
                    .project
                    .project_path
                }
              </h2>
            </div>

            <span
              className={
                task.verified
                  ? "verification-tag good"
                  : "verification-tag bad"
              }
            >
              {task.verified
                ? "VERIFIED"
                : "FAILED"}
            </span>
          </div>

          <div className="verification-grid">
            <div>
              <strong>
                {
                  projectResult
                    .summary
                    .total_checks
                }
              </strong>

              <span>
                CHECKS
              </span>
            </div>

            <div>
              <strong>
                {
                  projectResult
                    .summary
                    .passed
                }
              </strong>

              <span>
                PASSED
              </span>
            </div>

            <div>
              <strong>
                {
                  projectResult
                    .summary
                    .failed
                }
              </strong>

              <span>
                FAILED
              </span>
            </div>
          </div>

          <div className="stack-row">
            {projectResult
              .project
              .project_types
              .map(
                (type) => (
                  <span key={type}>
                    {type}
                  </span>
                ),
              )}
          </div>

          <div className="check-list">
            {projectResult
              .checks
              .map(
                (check) => (
                  <div
                    key={
                      `${check.component}-${check.name}`
                    }
                    className="check-row"
                  >
                    <span
                      className={
                        check.success
                          ? "check-node passed"
                          : "check-node failed"
                      }
                    >
                      {check.success
                        ? "✓"
                        : "×"}
                    </span>

                    <div>
                      <strong>
                        {check.name}
                      </strong>

                      <p>
                        {check.component}
                        {" // "}
                        {
                          check.command
                            .join(" ")
                        }
                      </p>
                    </div>

                    <span
                      className={
                        check.success
                          ? "check-result passed"
                          : "check-result failed"
                      }
                    >
                      {check.success
                        ? "PASS"
                        : "FAIL"}
                    </span>
                  </div>
                ),
              )}
          </div>
        </section>
      )}


      {task && !task.result && (
        <section className="alert-panel">
          <span className="alert-code">
            !
          </span>

          <div>
            <strong>
              {task.success ? "TASK COMPLETED" : "NO RESULT RETURNED"}
            </strong>

            <p>
              {task.error
                ?? (task.success ? "The selected skill completed without additional result details." : "The selected skill did not return a usable result.")}
            </p>
          </div>
        </section>
      )}


      <details className="technical-details">
        <summary>Execution details &amp; memory <span>{verifiedRuns} verified / {taskHistory.length} loaded runs</span></summary>
        <div className="technical-panels">        <aside className="awareness-panel">
          <div className="micro-heading">
            AWARENESS
          </div>

          <div className="awareness-list">
            <div className="awareness-row">
              <span>
                BACKEND
              </span>

              <strong
                className={
                  backendOnline
                    ? "good"
                    : "bad"
                }
              >
                {backendOnline
                  ? "CONNECTED"
                  : "OFFLINE"}
              </strong>
            </div>

            <div className="awareness-row">
              <span>
                MEMORY
              </span>

              <strong>
                {taskHistory.length}
                {" "}
                RUNS
              </strong>
            </div>

            <div className="awareness-row">
              <span>
                VERIFIED
              </span>

              <strong className="good">
                {verifiedRuns}
              </strong>
            </div>

            <div className="awareness-row">
              <span>
                SKILLS
              </span>

              <strong>
                {skills.length}
              </strong>
            </div>

            <div className="awareness-row">
              <span>
                ROUTER
              </span>

              <strong className="good">
                {backendOnline
                  ? "LISTENING"
                  : "DORMANT"}
              </strong>
            </div>
          </div>

          <div className="awareness-footer">
            GHOST observes execution,
            remembers outcomes, and selects
            capabilities from learned behavior.
          </div>
        </aside>        <aside className="capability-panel">
          <div className="micro-heading">
            CAPABILITIES
          </div>

          <div className="capability-list">
            {skills.map(
              (skill) => (
                <button
                  key={skill.name}
                  type="button"
                  className={
                    selectedSkill?.name
                    === skill.name
                      ? "capability-node active"
                      : "capability-node"
                  }
                  onClick={() =>
                    setSelectedSkill(
                      skill,
                    )
                  }
                >
                  <span>
                    <strong>
                      {skill.name}
                    </strong>

                    <small>
                      {skill.steps.length}
                      {" "}
                      steps //
                      {" "}
                      {skill.variables.length}
                      {" "}
                      inputs
                    </small>
                  </span>

                  <span className="capability-dot" />
                </button>
              ),
            )}
          </div>
        </aside></div>
          <div className="entity-readout">
            <div>
              <span>
                ACTIVE SKILL
              </span>

              <strong>
                {route?.skill === "unsupported_request" ||
                route?.skill === "clarification_needed"
                  ? "NONE"
                  : route?.skill ?? selectedSkill?.name ?? "NONE"}
              </strong>
            </div>

            <div>
              <span>
                CONFIDENCE
              </span>

              <strong>
                {route
                  ? `${Math.round(
                    route.confidence
                    * 100,
                  )}%`
                  : "--"}
              </strong>
            </div>

            <div>
              <span>
                EXECUTION
              </span>

              <strong>
                {isRunning
                  ? "ACTIVE"
                  : task
                    ? task.status
                      .toUpperCase()
                    : "IDLE"}
              </strong>
            </div>
          </div>
      {route &&
        route.skill !== "unsupported_request" &&
        route.skill !== "clarification_needed" && (
        <section className="route-strip">
          <div>
            <span>
              ROUTE
            </span>

            <strong>
              {route.skill}
            </strong>
          </div>

          <div>
            <span>
              CONFIDENCE
            </span>

            <strong>
              {Math.round(
                route.confidence
                * 100,
              )}
              %
            </strong>
          </div>

          <div>
            <span>
              INPUTS
            </span>

            <strong>
              {
                Object.keys(
                  route.variables,
                ).length
              }
            </strong>
          </div>

          <p>
            {route.reason}
          </p>
        </section>
      )}


      <section className="lower-grid">
        <section className="data-panel">
          <div className="data-header">
            <div>
              <span className="micro-label">
                SKILL INSPECTOR
              </span>

              <h2>
                {selectedSkill?.name
                  ?? "No skill selected"}
              </h2>
            </div>

            <span className="verification-tag good">
              READY
            </span>
          </div>

          {selectedSkill && (
            <>
              <p className="inspector-description">
                {selectedSkill.description}
              </p>

              <div className="inspector-section">
                <span className="micro-label">
                  VARIABLES
                </span>

                <div className="variable-grid">
                  {selectedSkill
                    .variables
                    .map(
                      (variable) => (
                        <div
                          key={variable.name}
                          className="variable-node"
                        >
                          <strong>
                            {variable.name}
                          </strong>

                          <code>
                            {
                              variable
                                .example_value
                            }
                          </code>

                          <p>
                            {
                              variable
                                .description
                            }
                          </p>
                        </div>
                      ),
                    )}
                </div>
              </div>

              <div className="inspector-section">
                <span className="micro-label">
                  EXECUTION SEQUENCE
                </span>

                <div className="step-list">
                  {selectedSkill
                    .steps
                    .map(
                      (
                        step,
                        index,
                      ) => (
                        <div
                          key={
                            `${step.action_type}-${index}`
                          }
                          className="step-node"
                        >
                          <span>
                            {String(
                              index + 1,
                            ).padStart(
                              2,
                              "0",
                            )}
                          </span>

                          <div>
                            <strong>
                              {step.action_type}
                            </strong>

                            <p>
                              {step.target
                                ?? "system"}

                              {step.value
                                ? ` // ${step.value}`
                                : ""}
                            </p>
                          </div>
                        </div>
                      ),
                    )}
                </div>
              </div>
            </>
          )}
        </section>


        <section className="data-panel">
          <div className="data-header">
            <div>
              <span className="micro-label">
                MEMORY
              </span>

              <h2>
                Recent Executions
              </h2>
            </div>

            <span className="memory-count">
              {taskHistory.length}
            </span>
          </div>

          <div className="memory-list">
            {taskHistory.length === 0 && (
              <div className="empty-memory">
                NO EXECUTIONS RECORDED
              </div>
            )}

            {taskHistory.map(
              (historyTask) => (
                <button
                  key={
                    historyTask.task_id
                  }
                  type="button"
                  className="memory-row"
                  onClick={() =>
                    openHistoryTask(
                      historyTask,
                    )
                  }
                >
                  <span
                    className={
                      historyTask.verified
                        ? "memory-light good"
                        : "memory-light bad"
                    }
                  />

                  <span className="memory-content">
                    <strong>
                      {historyTask.query}
                    </strong>

                    <small>
                      {historyTask.skill
                        ?? "unknown"}
                      {" // "}
                      {historyTask.provider}
                    </small>
                  </span>

                  <span className="memory-right">
                    <b>
                      {historyTask.verified
                        ? "VERIFIED"
                        : historyTask.status
                          .toUpperCase()}
                    </b>

                    <small>
                      {formatTaskDate(
                        historyTask
                          .created_at,
                      )}
                    </small>
                  </span>
                </button>
              ),
            )}
          </div>
        </section>
      </section>


      </details>

      <footer className="system-footer">
        <span>
          GHOST
        </span>

        <span>
          OBSERVE // LEARN // AUTOMATE
        </span>
      </footer>
    </main>
  );
}


export default App;