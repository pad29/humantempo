"use strict";

const get = id => document.getElementById(id);
const escape = value => String(value).replace(/[&<>"']/g, ch => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
})[ch]);
const policies = {
  batching: { name: "Ready-first batching", note: "Start the task that has been ready longest. When tasks become ready together, use their listed order." },
  planned: { name: "Planned ordering", note: "Choose a task order using the duration estimates and review windows." }
};
const form = get("inputs");
let example;
let tasks;
let stages;
let reviews;
let busy = false;

function message(id, text = "") {
  const element = get(id);
  element.textContent = text;
  element.hidden = !text;
}

function chip(task) {
  return `<span class="chip ${task.color}">${task.label}</span>`;
}

function stageName(stage) {
  const task = tasks.get(stage.task);
  return `${task.label} ${escape(task.name)}${task.stages > 1 ? ` (${escape(stage.id)})` : ""}`;
}

function reviewName(review) {
  return review.tasks.map(id => {
    const task = tasks.get(id);
    return `${task.label} ${escape(task.name)}`;
  }).join(", ");
}

function renderTaskFlow() {
  const ordered = [...tasks.values()];
  const groups = [];
  const notes = [];
  ordered.forEach((task, index) => {
    const previous = ordered[index - 1];
    const prerequisites = [...new Set(example.stages.filter(stage => stage.task === task.id).flatMap(stage => stage.after))];
    const review = prerequisites.length === 1 ? reviews.get(prerequisites[0]) : null;
    const card = `<span class="flow-task">${chip(task)} ${escape(task.name)}</span>`;
    if (previous && review?.accepts.length === 1 && review.accepts[0] === previous.id) {
      const connector = `<span class="flow-connector"><span aria-hidden="true">→</span><span class="flow-gate">Accept ${previous.label}</span><span aria-hidden="true">→</span></span>`;
      groups[groups.length - 1].push(connector, card);
    } else {
      groups.push([card]);
      for (const id of prerequisites) {
        const gate = reviews.get(id);
        if (gate) {
          const labels = gate.tasks.map(key => tasks.get(key).label).join(" and ");
          notes.push(`${task.label} waits for review of ${labels}.`);
        } else {
          const source = tasks.get(stages.get(id).task);
          if (source !== task) notes.push(`${task.label} waits for work on ${source.label}.`);
        }
      }
    }
  });
  get("task-flow").innerHTML = groups.map(group => `<div class="flow-group">${group.join("")}</div>`).join("");
  get("dependencies").textContent = notes.join(" ");
}

function timeline(spans, title, description, sequence) {
  const position = seconds => `${seconds / example.horizon * 100}%`;
  const bounds = (start, end) => `--left:${position(start)};--size:${position(end - start)}`;
  const axis = Array.from({ length: 7 }, (_, index) => {
    const tick = example.horizon * index / 6;
    return `<span style="left:${position(tick)}">${Math.round(tick)}${index === 6 ? " s" : ""}</span>`;
  }).join("");
  const details = [];
  const windows = spans.windows.filter(window => !window.missed).map(({ start, end }, index) => {
    details.push(`<li>Human review window ${index + 1}, ${start}–${end} s</li>`);
    return `<span class="window-shade" style="${bounds(start, end)}"></span>`;
  }).join("");
  const work = Array.from({ length: example.workers }, (_, index) => {
    const label = example.workers === 1 ? "Agent work" : `Agent ${index + 1}`;
    const bars = spans.work.filter(span => span.worker === index + 1).map(({ id, task, start, end }) => {
      const detail = `${label}: ${stageName(stages.get(id))}, ${start}–${end} s`;
      details.push(`<li>${detail}</li>`);
      const { color, label: code } = tasks.get(task);
      return `<span class="segment work ${color}" title="${detail}" style="${bounds(start, end)}">${code}</span>`;
    }).join("");
    return { label, bars, kind: "work" };
  });
  const pendingRows = new Map(spans.pending.map(({ id }, index) => [id, index]));
  const reviewLanes = [["pending", "Pending reviews"], ["review", "Active review"]].map(([kind, label]) => ({
    kind, label,
    bars: spans[kind].map(({ id, start, end }) => {
      const review = reviews.get(id);
      const detail = `${label}: ${reviewName(review)}, ${start}–${end} s`;
      details.push(`<li>${detail}</li>`);
      const color = review.tasks.length === 1 ? tasks.get(review.tasks[0]).color : "";
      const offset = kind === "pending" ? pendingRows.get(id) * 7 + 2 : 0;
      return `<span class="segment ${kind} ${color}" title="${detail}" style="${bounds(start, end)};--offset:${offset}px"></span>`;
    }).join("")
  }));
  const lanes = [...work, ...reviewLanes];
  const labels = lanes.map(({ label, kind }) => `<span class="lane-label ${kind}">${label}</span>`).join("");
  const tracks = lanes.map(({ kind, bars }) => `<div class="track ${kind}">${bars}</div>`).join("");
  return `<article class="schedule">
    <header class="schedule-header"><div><h3>${title}</h3><p>${description}</p></div><span class="sequence">${sequence}</span></header>
    <p class="scroll-hint">Scroll the timeline to see later times.</p>
    <div class="timeline-scroll" tabindex="0" role="region" aria-label="${title} timeline. Exact times are listed in Timeline details.">
      <div class="timeline-chart" aria-hidden="true" style="--pending-height:${Math.max(19, spans.pending.length * 7 + 3)}px">
        <div class="lane-labels">${labels}</div><div class="plot"><div class="axis">${axis}</div><div class="plot-body">${windows}${tracks}</div></div>
      </div>
    </div>
    <details class="timeline-detail"><summary>Timeline details</summary><ul>${details.join("")}</ul></details>
  </article>`;
}

function deltaCell(batching, planned, direction, unit) {
  if (batching === null || planned === null) {
    return '<td class="delta" aria-label="Delta unavailable">—</td>';
  }
  const delta = planned - batching;
  if (delta === 0) return `<td class="delta">0${unit}</td>`;
  const number = `${delta > 0 ? "+" : "−"}${Math.abs(delta)}${unit}`;
  const outcome = delta * direction > 0 ? "better" : "worse";
  return `<td class="delta delta-${outcome}" aria-label="${number}, ${outcome} for Planned">${number}</td>`;
}

function renderComparison(comparison) {
  const { batching, planned } = comparison;
  get("schedules").innerHTML = Object.entries(comparison).map(([policy, schedule]) => {
    const order = schedule.order.map(id => tasks.get(stages.get(id).task).label).join(" → ");
    return timeline(schedule.timeline, policies[policy].name, policies[policy].note, order ? `Launch order ${order}` : "No tasks launched");
  }).join("");
  get("schedules").setAttribute("aria-busy", "false");

  const rows = [["Switch Count", "switches", -1, ""], ["Longest review-free gap", "gap", 1, " s"],
    ["Tasks accepted", "accepted", 1, "", ` / ${tasks.size}`], ["All tasks accepted by", "all_accepted_at", -1, " s"],
    ["Total review time", "review_time", -1, " s"]];
  const value = (result, unit) => result === null ? "Not reached" : `${result}${unit}`;
  get("metric-rows").innerHTML = rows.map(([name, key, direction, unit, displayUnit = unit]) =>
    `<tr><th scope="row">${name}</th><td>${value(batching[key], displayUnit)}</td><td>${value(planned[key], displayUnit)}</td>${deltaCell(batching[key], planned[key], direction, unit)}</tr>`).join("");

  const count = batching.switches - planned.switches;
  const comparable = batching.accepted === planned.accepted && batching.review_time === planned.review_time;
  let summary = "Compare switches alongside tasks accepted and total review time.";
  if (count && comparable) {
    const difference = Math.abs(count);
    const policy = policies[count > 0 ? "planned" : "batching"].name;
    summary = `${policy} has ${difference} fewer ${difference === 1 ? "switch" : "switches"} with the same accepted work and review time.`;
  }
  get("metric-summary").textContent = summary;
}

function renderInputs(inputs) {
  const number = (id, value, min, label) => `<input id="${id}" type="number" min="${min}" max="${example.horizon}" step="1" value="${value}" aria-label="${label}" required>`;
  get("window-fields").innerHTML = '<span></span><span class="column-label">Start</span><span class="column-label">End</span>'
    + inputs.windows.map(([start, end], index) => {
      const window = index + 1;
      return `<span class="window-label">Window ${window}</span>${number(`window-${window}-start`, start, 0, `Window ${window} start`)}${number(`window-${window}-end`, end, 1, `Window ${window} end`)}`;
    }).join("");
  get("task-durations").innerHTML = example.stages.map((stage, index) => {
    const task = tasks.get(stage.task);
    const name = stageName(stage);
    return `<label for="duration-${index}">${chip(task)} ${name.slice(task.label.length + 1)}</label>${number(`duration-${index}`, inputs.durations[stage.id], 1, name)}`;
  }).join("");
  get("review-duration").max = example.horizon;
  get("review-duration").value = inputs.review_duration;
  for (const id of ["inputs-fields", "duration-fields", "review-duration", "apply"]) get(id).disabled = false;
}

function readInputs() {
  const number = id => get(id).valueAsNumber;
  return {
    windows: example.inputs.windows.map((_, index) => [number(`window-${index + 1}-start`), number(`window-${index + 1}-end`)]),
    durations: Object.fromEntries(example.stages.map((stage, index) => [stage.id, number(`duration-${index}`)])),
    review_duration: number("review-duration")
  };
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  if (busy) return;
  busy = true;
  message("input-status");
  message("input-error");
  try {
    const response = await fetch("/api/compare", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(readInputs()) });
    const data = await response.json();
    if (!response.ok) {
      message("input-error", data.error);
      return;
    }
    renderComparison(data.comparison);
    message("input-status", "Comparison updated.");
  } catch {
    message("input-error", "The comparison service is unavailable. Check that the local server is running and try again.");
  } finally {
    busy = false;
  }
});

async function initialize() {
  try {
    const response = await fetch("/api/compare");
    if (!response.ok) throw new Error("Could not load the default scenario");
    example = await response.json();
    const palette = 5;
    tasks = new Map(example.tasks.map((task, index) => [task.id, {
      ...task, label: index < 26 ? String.fromCharCode(65 + index) : String(index + 1),
      color: `tone-${index % palette}`, stages: example.stages.filter(stage => stage.task === task.id).length
    }]));
    stages = new Map(example.stages.map(stage => [stage.id, stage]));
    reviews = new Map(example.reviews.map(review => [review.id, review]));
    get("title").textContent = example.title;
    document.title = `HumanTempo · ${example.title}`;
    get("scenario-scale").textContent = `${example.workers} ${example.workers === 1 ? "agent" : "agents"} · ${example.horizon} simulated seconds`;
    renderTaskFlow();
    renderInputs(example.inputs);
    renderComparison(example.comparison);
  } catch {
    get("schedules").textContent = "";
    get("schedules").setAttribute("aria-busy", "false");
    message("page-error", "The example could not load. Check the local server and refresh the page.");
  }
}

initialize();
