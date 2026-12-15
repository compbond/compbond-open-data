export declare const COMPBOND_MCP_URL: string;
export declare const COMPBOND_DATA_BASE_URL: string;
export declare const COMPBOND_ZENODO_DOI: string;
export declare const COMPBOND_ZENODO_VERSION_DOI: string;
export declare const COMPBOND_DATA_RELEASE: string;
export declare const OPEN_DATA_TABLES: readonly string[];

export interface McpRequestOptions {
  endpoint?: string;
}

export declare function sendMcpRequest(
  payload: Record<string, unknown>,
  options?: McpRequestOptions,
): Promise<Record<string, unknown> | null>;

export declare function listMcpTools(
  options?: McpRequestOptions,
): Promise<Record<string, unknown> | null>;

export declare function callMcpTool(
  name: string,
  args?: Record<string, unknown>,
  options?: McpRequestOptions,
): Promise<Record<string, unknown> | null>;

export declare function fetchOpenDataTable(
  table: string,
): Promise<Record<string, unknown>>;
