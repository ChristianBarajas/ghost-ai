import type {
  AgentContinueRequest,
  AgentRunRequest,
  AgentRunResponse,
  CreateGhostTaskRequest,
  GhostSkill,
  GhostTask,
  ProjectVerificationResponse,
} from "../types/ghost";

const API_BASE_URL =
  "http://127.0.0.1:8000";


export async function checkGhostHealth() {
  const response = await fetch(
    `${API_BASE_URL}/api/health`,
  );

  if (!response.ok) {
    throw new Error(
      "GHOST backend is unavailable.",
    );
  }

  return response.json();
}


export async function runGhostAgent(
  payload: AgentRunRequest,
): Promise<AgentRunResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/agent/run`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    },
  );

  if (!response.ok) {
    const body = await response
      .json()
      .catch(() => null);

    throw new Error(
      body?.detail
        ?? `GHOST agent failed with status ${response.status}`,
    );
  }

  return response.json();
}


export async function continueGhostAgent(
  payload: AgentContinueRequest,
): Promise<AgentRunResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/agent/continue`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    },
  );

  if (!response.ok) {
    const body = await response
      .json()
      .catch(() => null);

    throw new Error(
      body?.detail
        ?? `GHOST continuation failed with status ${response.status}`,
    );
  }

  return response.json();
}


export async function createGhostTask(
  payload: CreateGhostTaskRequest,
): Promise<GhostTask> {
  const response = await fetch(
    `${API_BASE_URL}/api/tasks`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    },
  );

  if (!response.ok) {
    throw new Error(
      `GHOST request failed with status ${response.status}`,
    );
  }

  return response.json();
}


export async function getGhostTasks(): Promise<
  GhostTask[]
> {
  const response = await fetch(
    `${API_BASE_URL}/api/tasks`,
  );

  if (!response.ok) {
    throw new Error(
      `Could not load task history: ${response.status}`,
    );
  }

  return response.json();
}


export async function getGhostSkills(): Promise<
  GhostSkill[]
> {
  const response = await fetch(
    `${API_BASE_URL}/api/skills`,
  );

  if (!response.ok) {
    throw new Error(
      `Could not load GHOST skills: ${response.status}`,
    );
  }

  return response.json();
}


export async function verifyGhostProject(
  projectPath: string,
): Promise<ProjectVerificationResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/skills/verify_project/run`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        variables: {
          project_path: projectPath,
        },
      }),
    },
  );

  if (!response.ok) {
    const body = await response
      .json()
      .catch(() => null);

    throw new Error(
      body?.detail
        ?? `Project verification failed with status ${response.status}`,
    );
  }

  return response.json();
}


export async function importGhostApplication(payload: {
  company: string;
  role: string;
  applied_at: string;
  approved: true;
}): Promise<{ created: boolean }> {
  const response = await fetch(
    API_BASE_URL + "/api/job-applications/import",
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    },
  );

  if (!response.ok) {
    const body = await response.json().catch(() => null);

    throw new Error(
      typeof body?.detail === "string"
        ? body.detail
        : "Application import failed.",
    );
  }

  return response.json();
}


export async function importGhostApplications(applications: {
  company: string;
  role: string;
  applied_at: string;
}[]): Promise<{ created: number; duplicates: number }> {
  const response = await fetch(API_BASE_URL + "/api/job-applications/import-batch", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ applications, approved: true }),
  });

  if (!response.ok) {
    const body = await response.json().catch(() => null);

    throw new Error(typeof body?.detail === "string"
      ? body.detail : "Batch import failed.");
  }

  return response.json();
}
