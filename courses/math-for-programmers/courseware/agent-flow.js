"use strict";
// The browser reveals authored instructional steps and precomputed synthetic
// observations; it does NOT execute LangGraph, HTTP or Python.
document.querySelectorAll("[data-agent-flow]").forEach(root => {
  const data = JSON.parse(root.dataset.agentFlow);
  const stage = root.querySelector("[data-agent-stage]");
  const prediction = root.querySelector("[data-agent-prediction]");
  const steps = root.querySelector("[data-agent-steps]");
  const condition = root.querySelector("[data-agent-condition]");
  const previous = root.querySelector("[data-agent-prev]");
  const next = root.querySelector("[data-agent-next]");
  const reset = root.querySelector("[data-agent-reset]");
  const status = root.querySelector("[data-agent-status]");
  const evidence = root.querySelector("[data-agent-evidence]");
  let index = -1;
  function render() {
    const flow = data.flow[stage.value];
    const finished = index === flow.steps.length - 1;
    condition.textContent = flow.condition;
    steps.replaceChildren();
    for (const [i, label] of flow.steps.entries()) {
      const node = document.createElement("li");
      node.className = i < index ? "agent-visited" : i === index ? "agent-current" : "agent-pending";
      if (i === index) node.setAttribute("aria-current", "step");
      node.textContent = i <= index ? label : "步骤 " + (i + 1) + " · 待观察";
      steps.append(node);
    }
    previous.disabled = index < 0;
    next.disabled = !prediction.value || finished;
    prediction.disabled = index >= 0;
    evidence.hidden = !finished;
    evidence.textContent = finished ? JSON.stringify(data.observations[stage.value], null, 2) : "";
    const comparison = prediction.value === stage.value ? "预测一致。" : "预测不一致，请根据证据解释差异。";
    status.textContent = finished ? comparison + " " + flow.outcome + "（合成回放）" :
      index < 0 ? "选择预测后，按步骤观察。" : "已展示 " + (index + 1) + " / " + flow.steps.length + " 步；尚未公布结果。";
  }
  function clear() {
    index = -1;
    prediction.value = "";
    render();
  }
  next.addEventListener("click", () => {
    if (!prediction.value || index >= data.flow[stage.value].steps.length - 1) return;
    index += 1;
    render();
  });
  previous.addEventListener("click", () => { index = Math.max(-1, index - 1); render(); });
  stage.addEventListener("change", clear);
  prediction.addEventListener("change", render);
  reset.addEventListener("click", clear);
  clear();
});
