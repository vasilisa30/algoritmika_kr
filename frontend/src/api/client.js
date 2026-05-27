const API_BASE = "/api";

export function getAuthHeaders(token) {
  return {
    "Content-Type": "application/json",
    Authorization: `Token ${token}`,
  };
}

async function handleResponse(response) {
  const text = await response.text();
  let data = {};
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = {};
    }
  }
  if (!response.ok) {
    const detail =
      data.detail ||
      data.message ||
      (text && text.length < 200 ? text : null) ||
      `Ошибка ${response.status}`;
    throw new Error(detail);
  }
  return data;
}

export async function login(username, password, role = "student") {
  const response = await fetch(`${API_BASE}/auth/login/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password, role }),
  });
  return handleResponse(response);
}

export async function logout(token) {
  const response = await fetch(`${API_BASE}/auth/logout/`, {
    method: "POST",
    headers: getAuthHeaders(token),
  });
  return handleResponse(response);
}

export async function fetchProfile(token) {
  const response = await fetch(`${API_BASE}/student/me/`, {
    headers: getAuthHeaders(token),
  });
  return handleResponse(response);
}

export async function fetchCourses(token) {
  const response = await fetch(`${API_BASE}/student/courses/`, {
    headers: getAuthHeaders(token),
  });
  return handleResponse(response);
}

export async function fetchSchedule(token) {
  const response = await fetch(`${API_BASE}/student/schedule/`, {
    headers: getAuthHeaders(token),
  });
  return handleResponse(response);
}

export async function fetchCourseDetail(token, courseId) {
  const response = await fetch(`${API_BASE}/student/courses/${courseId}/`, {
    headers: getAuthHeaders(token),
  });
  return handleResponse(response);
}

export async function updateAssignmentSubmission(token, assignmentId, text) {
  const response = await fetch(
    `${API_BASE}/student/assignments/${assignmentId}/submission/`,
    {
      method: "PATCH",
      headers: getAuthHeaders(token),
      body: JSON.stringify({ text }),
    }
  );
  return handleResponse(response);
}

export async function submitAssignmentFile(token, assignmentId, file) {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(
    `${API_BASE}/student/assignments/${assignmentId}/submission/`,
    {
      method: "POST",
      headers: {
        Authorization: `Token ${token}`,
      },
      body: formData,
    }
  );
  return handleResponse(response);
}

export async function fetchTeacherGroups(token) {
  const response = await fetch(`${API_BASE}/teacher/groups/`, {
    headers: getAuthHeaders(token),
  });
  return handleResponse(response);
}

export async function fetchTeacherSchedule(token) {
  const response = await fetch(`${API_BASE}/teacher/schedule/`, {
    headers: getAuthHeaders(token),
  });
  return handleResponse(response);
}

export async function fetchTeacherGroupAnalytics(token, groupName) {
  const encoded = encodeURIComponent(groupName);
  const response = await fetch(`${API_BASE}/teacher/groups/${encoded}/analytics/`, {
    headers: getAuthHeaders(token),
  });
  return handleResponse(response);
}

export async function fetchGroupStudents(token, groupName) {
  const encoded = encodeURIComponent(groupName);
  const response = await fetch(`${API_BASE}/teacher/groups/${encoded}/students/`, {
    headers: getAuthHeaders(token),
  });
  return handleResponse(response);
}

export async function fetchGroupClasses(token, groupName) {
  const encoded = encodeURIComponent(groupName);
  const response = await fetch(`${API_BASE}/teacher/groups/${encoded}/classes/`, {
    headers: getAuthHeaders(token),
  });
  return handleResponse(response);
}

export async function fetchClassAttendance(token, groupName, classId) {
  const encoded = encodeURIComponent(groupName);
  const response = await fetch(
    `${API_BASE}/teacher/groups/${encoded}/classes/${classId}/attendance/`,
    { headers: getAuthHeaders(token) }
  );
  return handleResponse(response);
}

export async function updateStudentAttendance(token, groupName, classId, studentId, statusId) {
  const encoded = encodeURIComponent(groupName);
  const response = await fetch(
    `${API_BASE}/teacher/groups/${encoded}/classes/${classId}/attendance/`,
    {
      method: "PATCH",
      headers: getAuthHeaders(token),
      body: JSON.stringify({ student_id: studentId, status_id: statusId }),
    }
  );
  return handleResponse(response);
}

export async function fetchStudentDetail(token, studentId) {
  const response = await fetch(`${API_BASE}/teacher/students/${studentId}/`, {
    headers: getAuthHeaders(token),
  });
  return handleResponse(response);
}

export async function fetchTeacherCourseDetail(token, courseId) {
  const response = await fetch(`${API_BASE}/teacher/courses/${courseId}/`, {
    headers: getAuthHeaders(token),
  });
  return handleResponse(response);
}

export async function updateAssignmentStatus(
  token,
  studentId,
  assignmentId,
  { statusId, comment } = {}
) {
  const body = {};
  if (statusId !== undefined) {
    body.status_id = statusId === "" || statusId == null ? null : statusId;
  }
  if (comment !== undefined) {
    body.comment = comment;
  }

  const response = await fetch(
    `${API_BASE}/teacher/students/${studentId}/assignments/${assignmentId}/status/`,
    {
      method: "PATCH",
      headers: getAuthHeaders(token),
      body: JSON.stringify(body),
    }
  );
  return handleResponse(response);
}

export async function uploadLessonFile(token, lessonId, file) {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(`${API_BASE}/teacher/lessons/${lessonId}/file/`, {
    method: "POST",
    headers: {
      Authorization: `Token ${token}`,
    },
    body: formData,
  });
  return handleResponse(response);
}

function buildQuery(params) {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      query.set(key, value);
    }
  });
  const str = query.toString();
  return str ? `?${str}` : "";
}

async function adminRequest(token, path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { ...getAuthHeaders(token), ...options.headers },
  });
  if (response.status === 204) return null;
  return handleResponse(response);
}

export async function fetchAdminLookups(token) {
  return adminRequest(token, "/admin/lookups/");
}

export async function fetchAdminList(token, resource, { page = 1, pageSize = 20, search = "" } = {}) {
  return adminRequest(
    token,
    `/admin/${resource}/${buildQuery({ page, page_size: pageSize, search })}`
  );
}

export async function fetchAdminItem(token, resource, id) {
  const path =
    resource === "groups"
      ? `/admin/groups/${encodeURIComponent(id)}/`
      : `/admin/${resource}/${id}/`;
  return adminRequest(token, path);
}

export async function createAdminItem(token, resource, body) {
  return adminRequest(token, `/admin/${resource}/`, {
    method: "POST",
    body: JSON.stringify(body),
  });
}

export async function updateAdminItem(token, resource, id, body) {
  const path =
    resource === "groups"
      ? `/admin/groups/${encodeURIComponent(id)}/`
      : `/admin/${resource}/${id}/`;
  return adminRequest(token, path, { method: "PATCH", body: JSON.stringify(body) });
}

export async function deleteAdminItem(token, resource, id) {
  const path =
    resource === "groups"
      ? `/admin/groups/${encodeURIComponent(id)}/`
      : resource === "enrollments"
        ? `/admin/enrollments/${id}/`
        : `/admin/${resource}/${id}/`;
  return adminRequest(token, path, { method: "DELETE" });
}
