import { useEffect, useState, useCallback } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  BarChart3,
  BookOpen,
  CheckCircle2,
  Clapperboard,
  ClipboardList,
  Film,
  Layers3,
  LayoutDashboard,
  LogOut,
  Menu,
  Plus,
  RefreshCw,
  ShieldCheck,
  Wallet,
  X,
  ArrowUpRight,
} from "lucide-react";
import type { Session } from "@supabase/supabase-js";
import { supabase, readTable, ownerAction, type Row } from "./api";
import "./style.css";

const pages = [
  ["Visão geral", LayoutDashboard],
  ["Lotes e fila", Layers3],
  ["Operação IA", Activity],
  ["Prompts e missões", ClipboardList],
  ["Entregas", Film],
  ["Custos", Wallet],
  ["Performance", BarChart3],
  ["Vault", BookOpen],
] as const;
const tables = [
  "members",
  "batches",
  "videos",
  "missions",
  "mission_versions",
  "templates",
  "template_versions",
  "sessions",
  "leases",
  "events",
  "artifacts",
  "approvals",
  "budgets",
  "costs",
  "publications",
  "metrics",
  "proposals",
  "learning_refs",
];
type Data = Record<string, Row[]>;
type Field = {
  name: string;
  label: string;
  kind?: string;
  options?: Row[];
  optional?: boolean;
};
type Form = { title: string; action: string; fields: Field[]; fixed?: Row };
const empty = Object.fromEntries(tables.map((t) => [t, []])) as Data;
const labels: Record<string, string> = {
  draft: "Rascunho",
  approved: "Aprovado",
  queued: "Na fila",
  active: "Em produção",
  review: "Em revisão",
  completed: "Concluído",
  blocked: "Bloqueado",
  pending: "Pendente",
  rejected: "Rejeitado",
  backlog: "Backlog",
  script: "Roteiro",
  production: "Produção",
  editing: "Edição",
  publication: "Publicação",
  analysis: "Análise",
};
const date = (s: string) =>
  s
    ? new Date(s).toLocaleString("pt-BR", {
        dateStyle: "short",
        timeStyle: "short",
      })
    : "—";
const money = (n: number, c = "BRL") =>
  new Intl.NumberFormat("pt-BR", { style: "currency", currency: c }).format(n);
function Status({ value }: { value: string }) {
  return (
    <span className={"status " + value}>
      <i />
      {labels[value] || value}
    </span>
  );
}
function Empty({ text = "Nenhum registro encontrado" }: { text?: string }) {
  return (
    <div className="empty">
      <span>
        <Clapperboard size={23} />
      </span>
      <strong>{text}</strong>
      <small>Os registros da operação aparecerão aqui.</small>
    </div>
  );
}
function Table({
  columns,
  rows,
}: {
  columns: string[];
  rows: React.ReactNode[][];
}) {
  return rows.length ? (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c}>{c}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {r.map((v, j) => (
                <td key={j}>{v}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  ) : (
    <Empty />
  );
}
function Panel({
  title,
  children,
  action,
}: {
  title: string;
  children: React.ReactNode;
  action?: React.ReactNode;
}) {
  return (
    <section className="panel">
      <div className="panel-head">
        <h2>{title}</h2>
        {action}
      </div>
      {children}
    </section>
  );
}
function App() {
  const [session, setSession] = useState<Session | null>(null),
    [ready, setReady] = useState(false),
    [data, setData] = useState<Data>(empty),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [page, setPage] = useState<string>("Visão geral"),
    [menu, setMenu] = useState(false),
    [email, setEmail] = useState(""),
    [password, setPassword] = useState(""),
    [form, setForm] = useState<Form | null>(null),
    [detail, setDetail] = useState<Row | null>(null),
    [preview, setPreview] = useState<string | null>(null);
  const member = data.members.find(
    (m) => m.user_id === session?.user.id && m.active,
  );
  const owner = member?.role === "owner";
  const refresh = useCallback(async () => {
    if (!session) return;
    try {
      const values = await Promise.all(
        tables.map(async (t) => [t, await readTable(t)]),
      );
      setData(Object.fromEntries(values));
    } catch (e) {
      setError((e as Error).message ?? String(e));
    }
  }, [session]);
  useEffect(() => {
    supabase.auth.getSession().then(({ data }) => {
      setSession(data.session);
      setReady(true);
    });
    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((_e, s) => {
      setSession(s);
      setReady(true);
      if (!s) setData(empty);
    });
    return () => subscription.unsubscribe();
  }, []);
  useEffect(() => {
    if (!session) return;
    void refresh();
    const channel = supabase.channel("operation");
    for (const table of [
      "batches",
      "videos",
      "missions",
      "leases",
      "events",
      "sessions",
      "approvals",
      "costs",
      "budgets",
      "artifacts",
      "proposals",
    ])
      channel.on(
        "postgres_changes",
        { event: "*", schema: "public", table: "ttk_" + table },
        () => void refresh(),
      );
    channel.subscribe();
    const timer = setInterval(() => void refresh(), 30000);
    return () => {
      clearInterval(timer);
      void supabase.removeChannel(channel);
    };
  }, [session, refresh]);
  const run = async (action: string, payload: Row) => {
    try {
      await ownerAction(action, payload);
      setForm(null);
      setError("");
      setNotice("Registro salvo.");
      await refresh();
    } catch (e) {
      setError((e as Error).message ?? String(e));
    }
  };
  const approve = (kind: string, target_id: string, decision = "approved") =>
    setForm({
      title:
        decision === "approved"
          ? "Confirmar homologação"
          : "Retornar para revisão",
      action: "approve",
      fixed: { kind, target_id, decision },
      fields: [
        {
          name: "reason",
          label: "Observação",
          kind: "textarea",
          optional: true,
        },
      ],
    });
  const add = (title: string, action: string, fields: Field[]) =>
    owner ? (
      <button
        className="primary"
        onClick={() => setForm({ title, action, fields })}
      >
        <Plus size={15} />
        {title}
      </button>
    ) : null;
  const batchName = (id: string) =>
    data.batches.find((x) => x.id === id)?.title ?? "—";
  const videoName = (id: string) =>
    data.videos.find((x) => x.id === id)?.title ?? "—";
  const missionName = (id: string) =>
    videoName(data.missions.find((x) => x.id === id)?.video_id);
  const templateName = (id: string) => {
    const v = data.template_versions.find((x) => x.id === id);
    return (
      (data.templates.find((x) => x.id === v?.template_id)?.title ?? "Modelo") +
      " · v" +
      (v?.version ?? "?")
    );
  };
  const monthly = data.budgets.find(
    (b) =>
      b.month === new Date().toISOString().slice(0, 7) + "-01" && !b.batch_id,
  );
  const spent = data.costs
    .filter((c) => c.month === monthly?.month)
    .reduce((s, c) => s + Number(c.actual ?? 0), 0);
  const reserved = data.costs
    .filter((c) => c.month === monthly?.month && c.actual === null)
    .reduce((s, c) => s + Number(c.estimate), 0);
  const active = data.leases.filter((l) => new Date(l.expires_at) > new Date());
  const waiting = data.missions.filter(
    (m) =>
      m.status === "review" &&
      !data.approvals.some(
        (a) =>
          a.kind === "publication" &&
          a.target_id === m.final_artifact &&
          a.decision === "approved",
      ),
  );
  const card = (
    title: string,
    value: React.ReactNode,
    description: string,
    Icon: typeof Film,
    tone: string,
  ) => (
    <article className="metric">
      <div>
        {title}
        <span className={"metric-icon " + tone}>
          <Icon size={17} />
        </span>
      </div>
      <strong>{value}</strong>
      <small>{description}</small>
    </article>
  );
  const openFile = async (a: Row) => {
    const { data, error } = await supabase.storage
      .from("ttk-production")
      .createSignedUrl(a.object_key, 300);
    if (error) setError(error.message);
    else setPreview(data.signedUrl);
  };
  return (
    <div className="shell">
      <aside className={menu ? "sidebar visible" : "sidebar"}>
        <div className="brand">
          <div className="brand-mark">
            <Clapperboard size={23} />
          </div>
          <div>
            <b>
              TTK<span> PONTE</span>
            </b>
            <small>ESTÚDIO DE IA</small>
          </div>
          <button className="mobile-close icon" onClick={() => setMenu(false)}>
            <X />
          </button>
        </div>
        <div className="workspace">
          <span>T</span>
          <div>
            <strong>Workspace</strong>
            <small>Produção audiovisual</small>
          </div>
        </div>
        <p className="nav-label">OPERAÇÃO</p>
        <nav>
          {pages.slice(0, 5).map(([name, Icon]) => (
            <button
              key={name}
              className={page === name ? "selected" : ""}
              onClick={() => {
                setPage(name);
                setMenu(false);
              }}
            >
              <Icon size={18} />
              {name}
              {name === "Entregas" && waiting.length > 0 && (
                <em>{waiting.length}</em>
              )}
            </button>
          ))}
        </nav>
        <p className="nav-label">INTELIGÊNCIA</p>
        <nav>
          {pages.slice(5).map(([name, Icon]) => (
            <button
              key={name}
              className={page === name ? "selected" : ""}
              onClick={() => {
                setPage(name);
                setMenu(false);
              }}
            >
              <Icon size={18} />
              {name}
            </button>
          ))}
        </nav>
        <div className="side-bottom">
          <div className="connection">
            <i className={member ? "online" : "offline"} />
            <div>
              <strong>
                {member ? "Supabase conectado" : "Aguardando acesso"}
              </strong>
              <small>TTK Ponte · Produção</small>
            </div>
          </div>
          {session && (
            <button className="logout" onClick={() => supabase.auth.signOut()}>
              <LogOut size={16} /> Sair da conta
            </button>
          )}
        </div>
      </aside>
      <main>
        <header>
          <div className="breadcrumb">
            <button className="hamburger icon" onClick={() => setMenu(true)}>
              <Menu />
            </button>
            <span>Workspace</span>
            <span>/</span>
            <b>{page}</b>
          </div>
          <div className="top-actions">
            <button
              aria-label="Atualizar"
              className="icon"
              onClick={() => void refresh()}
            >
              <RefreshCw size={18} />
            </button>
            <span className="profile">
              {session?.user.email?.slice(0, 2).toUpperCase() ?? "TT"}
            </span>
          </div>
        </header>
        <div className="content">
          <div className="section-title">
            <div>
              <div className="eyebrow">● &nbsp; OPERAÇÃO IA</div>
              <h1>{page}</h1>
              <p>
                {page === "Visão geral"
                  ? "Acompanhe a produção, os agentes e as entregas."
                  : page === "Prompts e missões"
                    ? "Homologue versões e copie o briefing para seu agente."
                    : "Acompanhe os registros da operação."}
              </p>
            </div>
            <span className="live">
              <i className={member ? "online" : "offline"} />
              {member ? "Dados operacionais" : "Acesso restrito"}
            </span>
          </div>
          {error && (
            <div className="alert error">
              {error}
              <button className="icon" onClick={() => setError("")}>
                <X size={16} />
              </button>
            </div>
          )}
          {notice && (
            <div className="alert">
              {notice}
              <button className="icon" onClick={() => setNotice("")}>
                <X size={16} />
              </button>
            </div>
          )}
          {!ready ? (
            <Empty text="Carregando sessão..." />
          ) : !session ? (
            <section className="login panel">
              <div>
                <span className="login-icon">
                  <ShieldCheck size={28} />
                </span>
                <h2>Entre no seu workspace</h2>
                <p>
                  Use sua conta autorizada para acessar os registros e as
                  missões.
                </p>
              </div>
              <form
                onSubmit={async (e) => {
                  e.preventDefault();
                  const { error } = password
                    ? await supabase.auth.signInWithPassword({
                        email,
                        password,
                      })
                    : await supabase.auth.signInWithOtp({
                        email,
                        options: {
                          emailRedirectTo: location.origin + location.pathname,
                        },
                      });
                  if (error) setError(error.message);
                  else
                    setNotice(
                      password
                        ? "Sessão iniciada."
                        : "Confira seu e-mail para confirmar o acesso.",
                    );
                }}
              >
                <label>
                  E-mail
                  <input
                    type="email"
                    value={email}
                    required
                    onChange={(e) => setEmail(e.target.value)}
                  />
                </label>
                <label>
                  Senha (se cadastrada)
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Opcional para acesso por link"
                  />
                </label>
                <button className="primary">
                  {password ? "Entrar" : "Enviar link de acesso"}
                  <ArrowUpRight size={15} />
                </button>
              </form>
            </section>
          ) : !member ? (
            <Panel title="Acesso pendente">
              <Empty text="O administrador precisa autorizar sua conta." />
            </Panel>
          ) : (
            <>
              {page === "Visão geral" && (
                <>
                  <div className="metrics">
                    {card(
                      "Vídeos cadastrados",
                      data.videos.length,
                      data.batches.length + " lotes",
                      Film,
                      "purple",
                    )}
                    {card(
                      "Reservas ativas",
                      active.length,
                      "Agentes em execução",
                      Activity,
                      "green",
                    )}
                    {card(
                      "Aguardando aprovação",
                      waiting.length,
                      "Entregas para revisão",
                      CheckCircle2,
                      "orange",
                    )}
                    {card(
                      "Gasto mensal",
                      monthly ? money(spent, monthly.currency) : "—",
                      monthly
                        ? "Limite " +
                            money(Number(monthly.amount), monthly.currency)
                        : "Orçamento não definido",
                      Wallet,
                      "blue",
                    )}
                  </div>
                  <div className="dashboard-grid">
                    <Panel title="Fluxo de produção">
                      <div className="flow">
                        {[
                          "backlog",
                          "script",
                          "production",
                          "editing",
                          "review",
                          "publication",
                          "analysis",
                        ].map((s) => {
                          const n = data.videos.filter(
                            (v) => v.phase === s,
                          ).length;
                          return (
                            <div className="flow-row" key={s}>
                              <span>{labels[s]}</span>
                              <div className="bar">
                                <i
                                  style={{
                                    width:
                                      (data.videos.length
                                        ? (n / data.videos.length) * 100
                                        : 0) + "%",
                                  }}
                                />
                              </div>
                              <b>{n}</b>
                            </div>
                          );
                        })}
                      </div>
                    </Panel>
                    <Panel title="Orçamento mensal">
                      <div className="budget">
                        <div
                          className="ring"
                          style={{
                            background:
                              "conic-gradient(#a393ff " +
                              (monthly?.amount
                                ? Math.min(
                                    ((spent + reserved) /
                                      Number(monthly.amount)) *
                                      100,
                                    100,
                                  )
                                : 0) +
                              "%, #2a3442 0)",
                          }}
                        >
                          <div>
                            <strong>
                              {monthly?.amount
                                ? Math.round(
                                    ((spent + reserved) /
                                      Number(monthly.amount)) *
                                      100,
                                  ) + "%"
                                : "—"}
                            </strong>
                            <small>comprometido</small>
                          </div>
                        </div>
                        <div className="budget-details">
                          <span>
                            Realizado{" "}
                            <b>
                              {monthly ? money(spent, monthly.currency) : "—"}
                            </b>
                          </span>
                          <span>
                            Reservado{" "}
                            <b>
                              {monthly
                                ? money(reserved, monthly.currency)
                                : "—"}
                            </b>
                          </span>
                        </div>
                      </div>
                    </Panel>
                  </div>
                  <Panel title="Atividade recente">
                    <Table
                      columns={["Vídeo", "Evento", "Resumo", "Data"]}
                      rows={[...data.events]
                        .sort((a, b) =>
                          b.created_at.localeCompare(a.created_at),
                        )
                        .slice(0, 8)
                        .map((e) => [
                          missionName(e.mission_id),
                          e.kind,
                          e.summary,
                          date(e.created_at),
                        ])}
                    />
                  </Panel>
                </>
              )}
              {page === "Lotes e fila" && (
                <>
                  <Panel
                    title="Lotes"
                    action={add("Novo lote", "batch", [
                      { name: "title", label: "Nome" },
                      {
                        name: "objective",
                        label: "Objetivo",
                        kind: "textarea",
                      },
                    ])}
                  >
                    <Table
                      columns={["Lote", "Objetivo", "Vídeos", "Estado", "Ação"]}
                      rows={data.batches.map((b) => [
                        b.title,
                        b.objective,
                        data.videos.filter((v) => v.batch_id === b.id).length,
                        <Status value={b.status} />,
                        owner && b.status === "draft" ? (
                          <button
                            className="secondary"
                            onClick={() => approve("batch", b.id)}
                          >
                            Homologar
                          </button>
                        ) : null,
                      ])}
                    />
                  </Panel>
                  <Panel
                    title="Fila de vídeos"
                    action={add("Novo vídeo", "video", [
                      {
                        name: "batch_id",
                        label: "Lote",
                        options: data.batches,
                      },
                      { name: "title", label: "Tema" },
                      {
                        name: "priority",
                        label: "Prioridade",
                        kind: "number",
                        optional: true,
                      },
                      {
                        name: "assignee",
                        label: "Executor (opcional)",
                        options: data.members
                          .filter((m) => m.role === "executor")
                          .map((m) => ({
                            id: m.user_id,
                            title: m.user_id.slice(0, 8),
                          })),
                        optional: true,
                      },
                    ])}
                  >
                    <Table
                      columns={["Vídeo", "Lote", "Etapa", "Missão", "Reserva"]}
                      rows={data.videos.map((v) => [
                        v.title,
                        batchName(v.batch_id),
                        <Status value={v.phase} />,
                        <Status
                          value={
                            data.missions.find((m) => m.video_id === v.id)
                              ?.status ?? "draft"
                          }
                        />,
                        active.find((l) => l.video_id === v.id)
                          ? date(
                              active.find((l) => l.video_id === v.id)!
                                .expires_at,
                            )
                          : "Disponível",
                      ])}
                    />
                  </Panel>
                </>
              )}
              {page === "Operação IA" && (
                <>
                  <Panel
                    title="Sessões de agentes"
                    action={add("Autorizar executor", "authorize_executor", [
                      {
                        name: "email",
                        label: "E-mail da conta",
                        kind: "email",
                      },
                      {
                        name: "active",
                        label: "Acesso",
                        options: [
                          { id: "true", title: "Autorizar" },
                          { id: "false", title: "Revogar" },
                        ],
                      },
                    ])}
                  >
                    <Table
                      columns={["Cliente", "Execução", "Heartbeat", "Reserva"]}
                      rows={data.sessions.map((s) => [
                        s.client,
                        s.execution_id,
                        date(s.heartbeat),
                        active.some((l) => l.session_id === s.id) ? (
                          <Status value="active" />
                        ) : (
                          "Sem reserva"
                        ),
                      ])}
                    />
                  </Panel>
                  <Panel title="Histórico de missões">
                    <Table
                      columns={[
                        "Vídeo",
                        "Tipo",
                        "Resumo",
                        "Próxima ação",
                        "Data",
                      ]}
                      rows={[...data.events]
                        .sort((a, b) =>
                          b.created_at.localeCompare(a.created_at),
                        )
                        .map((e) => [
                          missionName(e.mission_id),
                          e.kind,
                          e.summary,
                          e.next_action,
                          date(e.created_at),
                        ])}
                    />
                  </Panel>
                </>
              )}
              {page === "Prompts e missões" && (
                <>
                  <Panel
                    title="Modelos de prompt"
                    action={add("Novo modelo", "template", [
                      { name: "title", label: "Nome" },
                      {
                        name: "instructions",
                        label: "Instruções",
                        kind: "textarea",
                      },
                      {
                        name: "criteria",
                        label: "Critérios de conclusão",
                        kind: "textarea",
                      },
                    ])}
                  >
                    <Table
                      columns={[
                        "Modelo",
                        "Versão",
                        "Instruções",
                        "Homologação",
                      ]}
                      rows={data.template_versions.map((t) => [
                        templateName(t.id),
                        "v" + t.version,
                        <button
                          className="text-button"
                          onClick={() => setDetail(t)}
                        >
                          Ver modelo
                        </button>,
                        t.approved ? (
                          <Status value="approved" />
                        ) : owner ? (
                          <button
                            className="secondary"
                            onClick={() => approve("template", t.id)}
                          >
                            Homologar
                          </button>
                        ) : (
                          <Status value="draft" />
                        ),
                      ])}
                    />
                  </Panel>
                  <Panel
                    title="Missões"
                    action={add("Preparar missão", "mission", [
                      {
                        name: "video_id",
                        label: "Vídeo",
                        options: data.videos,
                      },
                      {
                        name: "template_version_id",
                        label: "Modelo homologado",
                        options: data.template_versions
                          .filter((t) => t.approved)
                          .map((t) => ({
                            id: t.id,
                            title: templateName(t.id),
                          })),
                      },
                      {
                        name: "prompt",
                        label: "Prompt preenchido",
                        kind: "textarea",
                      },
                      {
                        name: "scope",
                        label: "Escopo autorizado",
                        kind: "textarea",
                      },
                    ])}
                  >
                    <Table
                      columns={[
                        "Vídeo",
                        "Revisão",
                        "Estado",
                        "Briefing",
                        "Ação",
                      ]}
                      rows={data.missions.map((m) => {
                        const v = data.mission_versions.find(
                          (x) => x.id === m.current_version,
                        );
                        return [
                          videoName(m.video_id),
                          m.revision,
                          <Status value={m.status} />,
                          v ? (
                            <button
                              className="text-button"
                              onClick={() => setDetail({ ...v, mission: m })}
                            >
                              Ver briefing
                            </button>
                          ) : (
                            "—"
                          ),
                          owner && v && !v.approved ? (
                            <button
                              className="secondary"
                              onClick={() => approve("mission", v.id)}
                            >
                              Homologar
                            </button>
                          ) : null,
                        ];
                      })}
                    />
                  </Panel>
                </>
              )}
              {page === "Entregas" && (
                <Panel title="Revisão de vídeos">
                  <Table
                    columns={["Vídeo", "Artefato", "Estado", "Aprovação"]}
                    rows={data.missions
                      .filter((m) => m.final_artifact)
                      .map((m) => {
                        const a = data.artifacts.find(
                          (x) => x.id === m.final_artifact,
                        );
                        const approved = data.approvals.some(
                          (x) =>
                            x.kind === "publication" &&
                            x.target_id === m.final_artifact &&
                            x.decision === "approved",
                        );
                        return [
                          videoName(m.video_id),
                          a ? (
                            <button
                              className="text-button"
                              onClick={() => void openFile(a)}
                            >
                              Abrir vídeo
                            </button>
                          ) : (
                            "Indisponível"
                          ),
                          <Status value={m.status} />,
                          approved ? (
                            <Status value="approved" />
                          ) : owner && m.status === "review" ? (
                            <div className="row-actions">
                              <button
                                className="secondary"
                                onClick={() =>
                                  approve("publication", m.final_artifact)
                                }
                              >
                                Aprovar
                              </button>
                              <button
                                className="secondary"
                                onClick={() =>
                                  approve(
                                    "publication",
                                    m.final_artifact,
                                    "rejected",
                                  )
                                }
                              >
                                Revisar
                              </button>
                            </div>
                          ) : null,
                        ];
                      })}
                  />
                </Panel>
              )}
              {page === "Custos" && (
                <>
                  <Panel
                    title="Orçamentos"
                    action={add("Definir limite", "budget", [
                      {
                        name: "month",
                        label: "Mês (primeiro dia)",
                        kind: "date",
                      },
                      {
                        name: "batch_id",
                        label: "Lote (vazio = mensal)",
                        options: data.batches,
                        optional: true,
                      },
                      { name: "currency", label: "Moeda (BRL, USD)" },
                      { name: "amount", label: "Limite", kind: "number" },
                    ])}
                  >
                    <Table
                      columns={["Mês", "Lote", "Limite", "Comprometido"]}
                      rows={data.budgets.map((b) => [
                        b.month,
                        b.batch_id ? batchName(b.batch_id) : "Todos os lotes",
                        money(Number(b.amount), b.currency),
                        money(
                          data.costs
                            .filter(
                              (c) =>
                                c.month === b.month &&
                                (!b.batch_id || c.batch_id === b.batch_id),
                            )
                            .reduce(
                              (s, c) => s + Number(c.actual ?? c.estimate),
                              0,
                            ),
                          b.currency,
                        ),
                      ])}
                    />
                  </Panel>
                  <Panel title="Consumo">
                    <Table
                      columns={["Vídeo", "Ferramenta", "Estimado", "Realizado"]}
                      rows={data.costs.map((c) => [
                        missionName(c.mission_id),
                        c.tool,
                        money(Number(c.estimate), c.currency),
                        c.actual === null
                          ? "Pendente"
                          : money(Number(c.actual), c.currency),
                      ])}
                    />
                  </Panel>
                </>
              )}
              {page === "Performance" && (
                <>
                  <Panel title="Vídeos publicados">
                    <Table
                      columns={["Vídeo", "Canal", "Publicação", "Data"]}
                      rows={data.publications.map((p) => [
                        missionName(p.mission_id),
                        p.channel,
                        <a href={p.url} target="_blank" rel="noreferrer">
                          Abrir
                        </a>,
                        date(p.published_at),
                      ])}
                    />
                  </Panel>
                  <Panel title="Métricas">
                    <Table
                      columns={["Publicação", "Fonte", "Dados", "Data"]}
                      rows={data.metrics.map((m) => [
                        m.publication_id.slice(0, 8),
                        m.source,
                        JSON.stringify(m.values),
                        date(m.observed_at),
                      ])}
                    />
                  </Panel>
                </>
              )}
              {page === "Vault" && (
                <>
                  <Panel
                    title="Base de conhecimento"
                    action={
                      <a
                        className="secondary"
                        href="https://github.com/carlosvinicius13faria-arch/ttk-ponte/tree/main/vault"
                        target="_blank"
                        rel="noreferrer"
                      >
                        Abrir Vault <ArrowUpRight size={14} />
                      </a>
                    }
                  >
                    <Table
                      columns={["Missão", "Nota", "Commit"]}
                      rows={data.learning_refs.map((l) => [
                        missionName(l.mission_id),
                        l.path,
                        l.commit_sha.slice(0, 10),
                      ])}
                    />
                  </Panel>
                  <Panel title="Propostas para homologação">
                    <Table
                      columns={[
                        "Título",
                        "Tipo",
                        "Evidência",
                        "Status",
                        "Ação",
                      ]}
                      rows={data.proposals.map((p) => [
                        p.title,
                        p.kind,
                        p.evidence,
                        <Status value={p.status} />,
                        owner && p.status === "pending" ? (
                          <div className="row-actions">
                            <button
                              className="secondary"
                              onClick={() => approve("proposal", p.id)}
                            >
                              Homologar
                            </button>
                            <button
                              className="secondary"
                              onClick={() =>
                                approve("proposal", p.id, "rejected")
                              }
                            >
                              Rejeitar
                            </button>
                          </div>
                        ) : null,
                      ])}
                    />
                  </Panel>
                </>
              )}
            </>
          )}
          <footer>TTK Ponte · Operação audiovisual</footer>
        </div>
      </main>
      {form && (
        <div className="overlay" onClick={() => setForm(null)}>
          <div className="dialog" onClick={(e) => e.stopPropagation()}>
            <div className="dialog-head">
              <h2>{form.title}</h2>
              <button className="icon" onClick={() => setForm(null)}>
                <X />
              </button>
            </div>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const body = Object.fromEntries(new FormData(e.currentTarget));
                if (!body.priority) delete body.priority;
                void run(form.action, { ...form.fixed, ...body });
              }}
            >
              {form.fields.map((f) => (
                <label key={f.name}>
                  {f.label}
                  {f.options ? (
                    <select name={f.name} required={!f.optional}>
                      <option value="">Selecione</option>
                      {f.options.map((o) => (
                        <option key={o.id} value={o.id}>
                          {o.title}
                        </option>
                      ))}
                    </select>
                  ) : f.kind === "textarea" ? (
                    <textarea name={f.name} rows={5} required={!f.optional} />
                  ) : (
                    <input
                      name={f.name}
                      type={f.kind ?? "text"}
                      step={f.kind === "number" ? "any" : undefined}
                      required={!f.optional}
                    />
                  )}
                </label>
              ))}
              <button className="primary">Salvar</button>
            </form>
            {error && <p className="error">{error}</p>}
          </div>
        </div>
      )}
      {detail && (
        <div className="overlay" onClick={() => setDetail(null)}>
          <div className="dialog" onClick={(e) => e.stopPropagation()}>
            <div className="dialog-head">
              <h2>
                {detail.mission ? "Briefing da missão" : "Modelo de prompt"}
              </h2>
              <button className="icon" onClick={() => setDetail(null)}>
                <X />
              </button>
            </div>
            <pre>
              {detail.mission
                ? "Missão: " +
                  detail.mission.id +
                  "\nRevisão: " +
                  detail.mission.revision +
                  "\nVersão: " +
                  detail.id +
                  "\nEscopo: " +
                  detail.scope +
                  "\n\n" +
                  detail.prompt
                : detail.instructions + "\n\nCritérios: " + detail.criteria}
            </pre>
            {detail.mission && detail.approved && (
              <button
                className="primary"
                onClick={async () => {
                  await navigator.clipboard.writeText(
                    "TTK Ponte\nProjeto: uegxfbrnkvphloedyszw\nMissão: " +
                      detail.mission.id +
                      "\nRevisão: " +
                      detail.mission.revision +
                      "\nVersão: " +
                      detail.id +
                      "\nLeia AGENTS.md e consulte a missão pela CLI antes de claim.\nEscopo: " +
                      detail.scope +
                      "\n\n" +
                      detail.prompt,
                  );
                  setNotice("Briefing copiado.");
                  setDetail(null);
                }}
              >
                Copiar briefing
              </button>
            )}
          </div>
        </div>
      )}
      {preview && (
        <div className="overlay" onClick={() => setPreview(null)}>
          <div className="dialog" onClick={(e) => e.stopPropagation()}>
            <button className="icon" onClick={() => setPreview(null)}>
              <X />
            </button>
            <video controls src={preview} />
          </div>
        </div>
      )}
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
