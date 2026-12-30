import { createClient } from "@supabase/supabase-js";
import { supabaseUrl, supabasePublishableKey } from "./config";
export const supabase = createClient(supabaseUrl, supabasePublishableKey);
export type Row = Record<string, any>;
export async function readTable(name: string): Promise<Row[]> {
  const { data, error } = await supabase.from("ttk_" + name).select("*");
  if (error) throw error;
  return data ?? [];
}
export async function ownerAction(action: string, payload: Row) {
  const { data, error } =
    action === "authorize_executor"
      ? await supabase.rpc("ttk_authorize_executor", {
          p_email: payload.email,
          p_active: payload.active !== "false",
        })
      : await supabase.rpc("ttk_owner_action", { action, payload });
  if (error) throw error;
  return data;
}
