import { createClient } from "@supabase/supabase-js";
import { readFile, writeFile } from "node:fs/promises";
import { createHash, randomUUID } from "node:crypto";
import { basename } from "node:path";

const config = await readFile(
  new URL("../../web/src/config.ts", import.meta.url),
  "utf8",
);
const url = config.match(/supabaseUrl = "([^"]+)"/)?.[1];
const key = config.match(/supabasePublishableKey\s*=\s*"([^"]+)"/)?.[1];
const token = process.env.TTK_ACCESS_TOKEN;
const db = createClient(url, key, {
  auth: { persistSession: false, autoRefreshToken: false },
  ...(token ? { accessToken: async () => token } : {}),
});
const [command, ...args] = process.argv.slice(2);
const options = Object.fromEntries(
  args
    .filter((a, i) => i % 2 === 0)
    .map((a, i) => [a.replace(/^--/, ""), args[i * 2 + 1]]),
);
const say = (data) => console.log(JSON.stringify(data, null, 2));
async function result(promise) {
  const { data, error } = await promise;
  if (error) throw new Error(error.message);
  return data;
}
const rpc = (name, body) => result(db.rpc("ttk_" + name, body));
function required(name) {
  if (!options[name]) throw new Error("Missing --" + name);
  return options[name];
}
const table = (name) => db.from("ttk_" + name);
async function body() {
  return options.body ? JSON.parse(await readFile(options.body, "utf8")) : {};
}
async function agent(action, payload = {}) {
  return rpc("agent_action", {
    action,
    p_mission: required("mission"),
    p_session: required("session"),
    p_token: Number(required("token")),
    p_revision: Number(required("revision")),
    payload,
  });
}
try {
  if (!command || command === "help") {
    say({
      commands: [
        "whoami",
        "queue",
        "read --mission ID",
        "session --client codex|claude --execution ID",
        "claim --session ID [--mission ID]",
        "renew|release|checkpoint|submit|cost_reserve|cost_settle|learning|propose --mission ID --session ID --token N --revision N [--body FILE]",
        "artifact --mission ID --session ID --token N --revision N --file PATH --kind video",
        "download --artifact ID --file PATH",
        "publication --body FILE",
        "metric --body FILE",
      ],
      auth: "TTK_ACCESS_TOKEN or TTK_EMAIL and TTK_PASSWORD from secure environment",
    });
    process.exit(0);
  }
  if (!token) {
    if (!process.env.TTK_EMAIL || !process.env.TTK_PASSWORD)
      throw new Error("Set TTK_ACCESS_TOKEN or TTK_EMAIL and TTK_PASSWORD.");
    await result(
      db.auth.signInWithPassword({
        email: process.env.TTK_EMAIL,
        password: process.env.TTK_PASSWORD,
      }),
    );
  }
  switch (command) {
    case "whoami":
      say(await result(table("members").select("*")));
      break;
    case "queue":
      say(
        await result(
          table("missions")
            .select("*,ttk_videos(*),ttk_leases(*)")
            .in("status", ["queued", "active"]),
        ),
      );
      break;
    case "read": {
      const id = required("mission");
      const [mission, versions, events, artifacts, leases, costs] =
        await Promise.all([
          result(table("missions").select("*").eq("id", id).single()),
          result(table("mission_versions").select("*").eq("mission_id", id)),
          result(
            table("events").select("*").eq("mission_id", id).order("revision"),
          ),
          result(table("artifacts").select("*").eq("mission_id", id)),
          result(table("leases").select("*").eq("mission_id", id)),
          result(table("costs").select("*").eq("mission_id", id)),
        ]);
      say({
        mission,
        version: versions.find((v) => v.id === mission.current_version),
        events,
        artifacts,
        leases,
        costs,
      });
      break;
    }
    case "session":
      say(
        await rpc("register_session", {
          p_client: required("client"),
          p_execution_id: required("execution"),
          p_native: options.native === "true",
        }),
      );
      break;
    case "claim":
      say(
        await rpc("claim", {
          p_session: required("session"),
          p_mission: options.mission ?? null,
        }),
      );
      break;
    case "artifact": {
      const bytes = await readFile(required("file"));
      const hash = createHash("sha256").update(bytes).digest("hex");
      const objectKey = [
        required("mission"),
        required("session"),
        required("token"),
        randomUUID() + "-" + basename(options.file),
      ].join("/");
      await result(
        db.storage
          .from("ttk-production")
          .upload(objectKey, bytes, { upsert: false }),
      );
      say(
        await agent("artifact", {
          object_key: objectKey,
          sha256: hash,
          kind: required("kind"),
          bytes: bytes.length,
        }),
      );
      break;
    }
    case "download": {
      const artifact = await result(
        table("artifacts").select("*").eq("id", required("artifact")).single(),
      );
      const blob = await result(
        db.storage.from("ttk-production").download(artifact.object_key),
      );
      const bytes = Buffer.from(await blob.arrayBuffer());
      if (createHash("sha256").update(bytes).digest("hex") !== artifact.sha256)
        throw new Error("Artifact checksum mismatch");
      await writeFile(required("file"), bytes, { flag: "wx" });
      say({ bytes: bytes.length, sha256: artifact.sha256 });
      break;
    }
    case "publication":
      say(await rpc("record_publication", await body()));
      break;
    case "metric":
      say(await rpc("record_metric", await body()));
      break;
    case "renew":
    case "release":
    case "checkpoint":
    case "submit":
    case "cost_reserve":
    case "cost_settle":
    case "learning":
    case "propose":
      say(await agent(command, await body()));
      break;
    default:
      throw new Error("Unknown command: " + command);
  }
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
