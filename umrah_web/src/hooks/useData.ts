import { useQuery } from "@tanstack/react-query";
import { api } from "@/api/axios";
export function useData<T>(
  path: string,
  params: Record<string, string> = {},
  enabled = true,
) {
  return useQuery({
    queryKey: [path, params],
    enabled,
    queryFn: async ({ signal }) =>
      (await api.get<T>(path, { params, signal })).data,
  });
}
