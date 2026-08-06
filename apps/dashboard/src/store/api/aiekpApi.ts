import {
  createApi,
  fetchBaseQuery,
  BaseQueryFn,
  FetchArgs,
  FetchBaseQueryError,
} from "@reduxjs/toolkit/query/react";

import { ApiNode, ApiEdge } from "@/lib/graph-utils";
import {
  ImpactAnalysisResponse,
  RuleDefinition,
  RuleCheckResponse,
} from "@/lib/api-types";
import { logout } from "../authSlice";

interface NodesResponse {
  nodes: ApiNode[];
}

interface EdgesResponse {
  edges: ApiEdge[];
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  role?: string;
  tenant_id?: string;
}

const baseQuery = fetchBaseQuery({
  baseUrl: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
  prepareHeaders: (headers, { getState }) => {
    // Access auth token from Redux state
    const state = getState() as { auth?: { token: string | null } };
    const token = state.auth?.token;

    if (token) {
      headers.set("Authorization", `Bearer ${token}`);
    }
    return headers;
  },
});

const baseQueryWithReauth: BaseQueryFn<
  string | FetchArgs,
  unknown,
  FetchBaseQueryError
> = async (args, api, extraOptions) => {
  const result = await baseQuery(args, api, extraOptions);

  if (result.error && result.error.status === 401) {
    // If we get a 401 Unauthorized, dispatch logout to clear state
    api.dispatch(logout());

    // Redirect to login page
    if (
      typeof window !== "undefined" &&
      window.location.pathname !== "/login"
    ) {
      // eslint-disable-next-line @next/next/no-location-assign-relative-destination
      window.location.href = "/login";
    }
  }

  return result;
};

export const aiekpApi = createApi({
  reducerPath: "aiekpApi",
  baseQuery: baseQueryWithReauth,
  tagTypes: ["Graph", "Stats"],
  endpoints: (builder) => ({
    login: builder.mutation<LoginResponse, LoginRequest>({
      query: (credentials) => {
        // We use application/x-www-form-urlencoded because OAuth2PasswordRequestForm expects form data
        const formData = new URLSearchParams();
        formData.append("username", credentials.username);
        formData.append("password", credentials.password);
        return {
          url: "/auth/login",
          method: "POST",
          body: formData,
          headers: {
            "Content-Type": "application/x-www-form-urlencoded",
          },
        };
      },
    }),
    getNodes: builder.query<NodesResponse, void>({
      query: () => "/graph/nodes",
      providesTags: ["Graph"],
    }),
    getEdges: builder.query<EdgesResponse, void>({
      query: () => "/graph/edges",
      providesTags: ["Graph"],
    }),
    getNodeById: builder.query<unknown, string>({
      query: (id) => `/graph/nodes/${encodeURIComponent(id)}`,
    }),
    getImpact: builder.query<ImpactAnalysisResponse, string>({
      query: (id) => `/graph/impact/${encodeURIComponent(id)}`,
    }),
    getStats: builder.query<
      {
        nodes_by_label: Record<string, number>;
        hotspots: {
          id: string;
          label: string;
          impact_score: number;
          connections: number;
        }[];
      },
      void
    >({
      query: () => "/stats",
      providesTags: ["Stats"],
    }),
    checkRules: builder.mutation<RuleCheckResponse, RuleDefinition[]>({
      query: (rules) => ({
        url: "/rules/check",
        method: "POST",
        body: rules,
      }),
    }),
  }),
});

export const {
  useLoginMutation,
  useGetNodesQuery,
  useGetEdgesQuery,
  useGetNodeByIdQuery,
  useGetImpactQuery,
  useGetStatsQuery,
  useCheckRulesMutation,
} = aiekpApi;
