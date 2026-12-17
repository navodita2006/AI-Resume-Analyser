<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI Resume Analyser</title>
  <style>
    :root {
      --bg: #0f1117;
      --card: #171a24;
      --border: #282d3f;
      --text: #eef1f8;
      --muted: #9aa3b8;
      --accent: #7c6cff;
      --accent-hover: #6958f5;
      --ok: #2ecc71;
    }
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--text);
      padding: 24px;
    }
    .container { max-width: 920px; margin: 0 auto; }
    h1 { margin: 0 0 6px; font-size: 1.8rem; }
    h3 { margin: 18px 0 6px; font-size: 1rem; color: var(--text); }
    .sub { color: var(--muted); margin: 0 0 24px; }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 20px;
    }
    label { display: block; font-weight: 600; margin: 12px 0 6px; font-size: 0.92rem; }
    select, textarea, input[type="file"], input[type="text"] {
      width: 100%;
      background: #10131b;
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 12px;
      font-size: 0.95rem;
    }
    textarea { min-height: 120px; resize: vertical; }
    .checkbox-row {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-top: 14px;
      cursor: pointer;
      font-weight: 500;
    }
    .checkbox-row input[type="checkbox"] {
      width: 18px;
      height: 18px;
      accent-color: var(--accent);
      cursor: pointer;
    }
    .hint { color: var(--muted); font-size: 0.85rem; margin-top: 4px; }
    button {
      margin-top: 16px;
      background: var(--accent);
      color: #fff;
      border: none;
      border-radius: 8px;
      padding: 12px 20px;
      font-weight: 600;
      font-size: 0.95rem;
      cursor: pointer;
    }
    button:hover { background: var(--accent-hover); }
    button:disabled { opacity: 0.6; cursor: not-allowed; }
    .score { font-size: 2rem; font-weight: 700; color: var(--ok); }
    ul, ol { margin: 8px 0 0; padding-left: 20px; }
    li { margin-bottom: 6px; color: var(--text); }
    .breakdown-line { margin: 6px 0; color: var(--muted); font-size: 0.92rem; }
    .breakdown-line strong { color: var(--text); }
    .rewrite-card {
      background: #10131b;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px;
      margin-top: 10px;
      font-size: 0.92rem;
    }
    .rewrite-card div { margin-bottom: 6px; }
    .rewrite-card small { color: var(--muted); display: block; }
    details {
      margin-top: 18px;
      background: #10131b;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 14px;
    }
    summary { cursor: pointer; font-weight: 600; }
    pre {
      white-space: pre-wrap;
      word-break: break-word;
      max-height: 240px;
      overflow: auto;
      color: var(--muted);
      font-size: 0.85rem;
      margin-top: 10px;
    }
    .error { color: #ff6b6b; margin-top: 12px; font-weight: 500; }
    .hidden { display: none; }
  </style>
</head>
<body>
  <div class="container">
    <h1>AI Resume Analyser</h1>
    <p class="sub">Recruiter-lens resume review tailored for Fresher, Intermediate, and Professional roles.</p>

    <form id="analyzeForm" class="card">
      <label for="backendUrl">Backend API URL</label>
      <input
        id="backendUrl"
        type="text"
        value="http://127.0.0.1:8000"
        placeholder="https://your-backend.onrender.com"
        required
      />

      <label for="candidateLevel">Candidate Level (Recruiter View)</label>
      <select id="candidateLevel" name="candidate_level">
        <option value="Fresher">Fresher (Entry-Level / Intern / New Grad)</option>
        <option value="Intermediate">Intermediate (1–3+ Years / Feature Ownership)</option>
        <option value="Professional">Professional (Senior / Architecture & Impact)</option>
      </select>

      <label class="checkbox-row" for="humanizeToggle">
        <input id="humanizeToggle" name="humanize_rewrites" type="checkbox" />
        <span>Humanize Rewrites</span>
      </label>
      <div class="hint">Reduces AI-sounding phrasing and keeps tone natural without inventing numbers.</div>

      <label for="resumeFile">Upload Resume PDF (Optional)</label>
      <input id="resumeFile" name="resume_file" type="file" accept=".pdf" />

      <label for="resumeText">Resume Text (Optional if PDF uploaded, or paste directly)</label>
      <textarea id="resumeText" name="resume_text" placeholder="Paste resume summary, projects, experience, and skills..."></textarea>

      <label for="jobDescription">Target Job Description</label>
      <textarea id="jobDescription" name="job_description" placeholder="Paste the job description here..." required></textarea>

      <button id="submitBtn" type="submit">Analyse Resume</button>
      <div id="errorBox" class="error"></div>
    </form>

    <div id="results" class="card hidden">
      <div>ATS Alignment Score: <span id="atsScore" class="score">--</span>/100</div>
      <p id="levelSummary" class="sub" style="margin-top: 10px;"></p>

      <div id="breakdownSection" class="hidden">
        <h3>Why This Score?</h3>
        <p id="scoreReasoning" class="breakdown-line"></p>
        <div id="matchedSkills" class="breakdown-line"></div>
        <div id="adjacentSkills" class="breakdown-line"></div>
        <div id="keyGaps" class="breakdown-line"></div>
      </div>

      <label>Matching Skills</label>
      <ul id="matchingSkills"></ul>

      <label>Missing Keywords &amp; Skills</label>
      <ul id="missingKeywords"></ul>

      <label>Suggested Bullet Rewrites</label>
      <ul id="bulletRewrites"></ul>

      <div id="humanizedSection" class="hidden">
        <h3>Humanized Bullet Versions</h3>
        <div id="humanizedList"></div>
      </div>

      <div id="metricPromptsSection" class="hidden">
        <h3>Real Metrics &amp; Proof to Check</h3>
        <ul id="metricPromptsList"></ul>
      </div>

      <div id="interviewSection" class="hidden">
        <h3>Likely Interview Questions</h3>
        <ol id="interviewQuestionsList"></ol>
      </div>

      <label>Recruiter Tips &amp; Gaps to Address</label>
      <ul id="recruiterTips"></ul>

      <details id="atsPreviewSection" class="hidden">
        <summary>Extracted Resume Text Preview (ATS Check)</summary>
        <pre id="atsPreview"></pre>
      </details>
    </div>
  </div>

  <script>
    const form = document.getElementById("analyzeForm");
    const submitBtn = document.getElementById("submitBtn");
    const errorBox = document.getElementById("errorBox");
    const resultsBox = document.getElementById("results");

    function renderList(elId, items) {
      const ul = document.getElementById(elId);
      ul.innerHTML = "";
      (items || []).forEach((item) => {
        const li = document.createElement("li");
        li.textContent = typeof item === "string" ? item : JSON.stringify(item);
        ul.appendChild(li);
      });
    }

    function toggleSection(id, show) {
      document.getElementById(id).classList.toggle("hidden", !show);
    }

    function renderExtras(data) {
      const bd = data.score_breakdown;
      if (bd && (bd.reasoning || bd.matched_must_haves || bd.adjacent_skills_found || bd.key_gaps)) {
        document.getElementById("scoreReasoning").textContent = bd.reasoning || "";
        document.getElementById("matchedSkills").innerHTML =
          "<strong>Matched must-haves:</strong> " + ((bd.matched_must_haves || []).join(", ") || "—");
        document.getElementById("adjacentSkills").innerHTML =
          "<strong>Adjacent skills:</strong> " + ((bd.adjacent_skills_found || []).join(", ") || "—");
        document.getElementById("keyGaps").innerHTML =
          "<strong>Key gaps:</strong> " + ((bd.key_gaps || []).join(", ") || "—");
        toggleSection("breakdownSection", true);
      } else {
        toggleSection("breakdownSection", false);
      }

      const humanizedItems = data.humanized_bullets || [];
      const humanizedList = document.getElementById("humanizedList");
      humanizedList.innerHTML = "";
      if (humanizedItems.length > 0) {
        humanizedItems.forEach((b) => {
          const card = document.createElement("div");
          card.className = "rewrite-card";

          const orig = document.createElement("div");
          orig.innerHTML = "<strong>Original:</strong> ";
          orig.append(b.original || "");

          const hum = document.createElement("div");
          hum.innerHTML = "<strong>Humanized:</strong> ";
          hum.append(b.humanized || b.rewritten || "");

          const note = document.createElement("small");
          note.textContent = b.note || "";

          card.append(orig, hum);
          if (b.note) card.append(note);
          humanizedList.appendChild(card);
        });
        toggleSection("humanizedSection", true);
      } else {
        toggleSection("humanizedSection", false);
      }

      const prompts = data.metric_prompts || [];
      renderList("metricPromptsList", prompts);
      toggleSection("metricPromptsSection", prompts.length > 0);

      const questions = data.interview_questions || [];
      renderList("interviewQuestionsList", questions);
      toggleSection("interviewSection", questions.length > 0);

      const preview = data.extracted_text_preview || "";
      document.getElementById("atsPreview").textContent = preview;
      toggleSection("atsPreviewSection", preview.trim().length > 0);
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      errorBox.textContent = "";
      submitBtn.disabled = true;
      submitBtn.textContent = "Analysing...";

      try {
        const baseUrl = document.getElementById("backendUrl").value.trim().replace(/\/+$/, "");
        const humanizeChecked = document.getElementById("humanizeToggle").checked;

        const fd = new FormData();
        fd.append("candidate_level", document.getElementById("candidateLevel").value);
        fd.append("humanize_rewrites", String(humanizeChecked));
        fd.append("resume_text", document.getElementById("resumeText").value);
        fd.append("job_description", document.getElementById("jobDescription").value);

        const fileInput = document.getElementById("resumeFile");
        if (fileInput.files.length > 0) {
          fd.append("resume_file", fileInput.files[0]);
        }

        const res = await fetch(`${baseUrl}/analyze`, {
          method: "POST",
          body: fd,
        });

        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.detail || "Request failed");
        }

        document.getElementById("atsScore").textContent = data.ats_score;
        document.getElementById("levelSummary").textContent = data.level_fit_summary;
        renderList("matchingSkills", data.matching_skills);
        renderList("missingKeywords", data.missing_keywords);
        renderList("bulletRewrites", data.bullet_rewrites);
        renderList("recruiterTips", data.recruiter_red_flags_or_tips);
        renderExtras(data);
        resultsBox.classList.remove("hidden");
      } catch (err) {
        errorBox.textContent = err.message;
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Analyse Resume";
      }
    });
  </script>
</body>
</html>
