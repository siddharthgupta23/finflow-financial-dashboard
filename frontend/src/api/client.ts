import type { ApiErrorBody, ApiSuccess } from "../types";

type HttpMethod = "DELETE" | "GET" | "PATCH" | "POST";

interface RequestOptions {
  method?: HttpMethod;
  body?: BodyInit | null;
  headers?: HeadersInit;
}

export class ApiRequestError extends Error {
  code: string;
  status: number;

  constructor(message: string, code = "REQUEST_FAILED", status = 500) {
    super(message);
    this.name = "ApiRequestError";
    this.code = code;
    this.status = status;
  }
}

export async function apiRequest<TData>(
  path: string,
  options: RequestOptions = {},
): Promise<TData> {
  const response = await fetch(path, {
    method: options.method ?? "GET",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers ?? {}),
    },
    body: options.body ?? null,
  });

  const payload = await parseResponse(response);
  if (!response.ok) {
    if (!("error" in payload)) {
      throw new ApiRequestError(
        "The server returned an unexpected error shape.",
        "INVALID_ERROR_SHAPE",
        response.status,
      );
    }

    throw new ApiRequestError(
      payload.error.message,
      payload.error.code,
      response.status,
    );
  }

  return (payload as ApiSuccess<TData>).data;
}

async function parseResponse(
  response: Response,
): Promise<ApiErrorBody | ApiSuccess<unknown>> {
  const text = await response.text();
  if (!text) {
    if (response.ok) {
      return { data: null, meta: {} };
    }

    throw new ApiRequestError(
      "The server returned an empty error response.",
      "EMPTY_ERROR_RESPONSE",
      response.status,
    );
  }

  try {
    return JSON.parse(text) as ApiErrorBody | ApiSuccess<unknown>;
  } catch {
    throw new ApiRequestError(
      "The server returned invalid JSON.",
      "INVALID_JSON_RESPONSE",
      response.status,
    );
  }
}

export function buildQueryString(
  params: object,
): string {
  const query = new URLSearchParams();

  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== null && value !== "") {
      query.set(key, String(value));
    }
  }

  const serialized = query.toString();
  return serialized ? `?${serialized}` : "";
}

export function jsonBody(payload: object): string {
  return JSON.stringify(payload);
}
