const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8010";

export type User = {
  id: string;
  email: string;
  full_name: string;
  role: string;
  organization_id: string;
  department: string;
  is_active: boolean;
};

export type Agent = {
  id: string;
  name: string;
  description: string;
  icon: string;
  department: string;
  owner_id: string;
  provider: string;
  model: string;
  allowed_tools: string[];
  status: string;
  version: number;
};

export type DashboardStats = {
  agent_count: number;
  execution_count: number;
  success_count: number;
  failure_count: number;
  pending_approvals: number;
  avg_duration_ms: number;
  estimated_consumption_usd: number;
  seeded: boolean;
};

export async function login(email: string, password: string): Promise<string> {
  const response = await fetch(`${API_URL}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!response.ok) {
    throw new Error("Login failed");
  }
  const data = await response.json();
  return data.access_token as string;
}

export async function fetchMe(token: string): Promise<User> {
  const response = await fetch(`${API_URL}/api/v1/auth/me`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!response.ok) throw new Error("Unauthorized");
  return response.json();
}

export async function fetchStats(token: string): Promise<DashboardStats> {
  const response = await fetch(`${API_URL}/api/v1/agents/stats/dashboard`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!response.ok) throw new Error("Failed to load stats");
  return response.json();
}

export async function fetchAgents(token: string): Promise<Agent[]> {
  const response = await fetch(`${API_URL}/api/v1/agents`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!response.ok) throw new Error("Failed to load agents");
  return response.json();
}

export async function createAgent(
  token: string,
  payload: { name: string; description: string; instructions: string },
): Promise<Agent> {
  const response = await fetch(`${API_URL}/api/v1/agents`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      ...payload,
      allowed_tools: ["get_open_incidents", "search_knowledge_base"],
      provider: "mock",
      model: "mock-deterministic",
    }),
  });
  if (!response.ok) throw new Error("Failed to create agent");
  return response.json();
}

export async function runAgent(
  token: string,
  agentId: string,
  prompt: string,
): Promise<Record<string, unknown>> {
  const response = await fetch(`${API_URL}/api/v1/agents/${agentId}/runs`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ prompt }),
  });
  if (!response.ok) throw new Error("Failed to run agent");
  return response.json();
}

export type Approval = {
  id: string;
  run_id: string;
  action_type: string;
  action_payload: Record<string, unknown>;
  status: string;
  requested_by: string;
  decided_by: string | null;
  decision_note: string;
  created_at: string;
};

export type KnowledgeHit = {
  doc_id: string;
  title: string;
  excerpt: string;
  path: string;
  score: number;
  citation: string;
};

export async function fetchApprovals(token: string): Promise<Approval[]> {
  const response = await fetch(`${API_URL}/api/v1/approvals`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!response.ok) throw new Error("Failed to load approvals");
  return response.json();
}

export async function decideApproval(
  token: string,
  approvalId: string,
  approve: boolean,
  note = "",
): Promise<Approval> {
  const response = await fetch(`${API_URL}/api/v1/approvals/${approvalId}/decide`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ approve, note }),
  });
  if (!response.ok) throw new Error("Failed to decide approval");
  return response.json();
}

export async function searchKnowledge(token: string, q: string): Promise<KnowledgeHit[]> {
  const response = await fetch(
    `${API_URL}/api/v1/knowledge/search?q=${encodeURIComponent(q)}`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  if (!response.ok) throw new Error("Knowledge search failed");
  return response.json();
}

export async function runWeeklyItHealth(
  token: string,
  prompt: string,
): Promise<Record<string, unknown>> {
  const response = await fetch(`${API_URL}/api/v1/orchestration/weekly-it-health`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ prompt }),
  });
  if (!response.ok) throw new Error("Orchestration failed");
  return response.json();
}

export type WorkflowDefinition = {
  id: string;
  name: string;
  description: string;
  version: number;
  nodes: unknown[];
  edges: unknown[];
  status: string;
};

export async function saveWorkflow(
  token: string,
  payload: {
    name: string;
    description?: string;
    nodes: unknown[];
    edges: unknown[];
    status?: string;
  },
): Promise<WorkflowDefinition> {
  const response = await fetch(`${API_URL}/api/v1/workflows`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error("Failed to save workflow");
  return response.json();
}

export async function executeWorkflow(
  token: string,
  workflowId: string,
  prompt: string,
): Promise<Record<string, unknown>> {
  const response = await fetch(`${API_URL}/api/v1/workflows/${workflowId}/execute`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ prompt, use_stdio_mcp: true }),
  });
  if (!response.ok) throw new Error("Workflow execution failed");
  return response.json();
}
