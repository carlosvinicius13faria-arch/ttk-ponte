import { useCallback, useEffect, useState } from "react";
import {
  BookOpen,
  CalendarDays,
  ChevronLeft,
  ChevronRight,
  ChevronDown,
  FileText,
  Plus,
  Search,
  Trash2,
  X,
  AtSign,
  CheckSquare,
  Heading,
  List,
  Quote,
  Code,
  Table,
  Minus,
  Link2,
  Image,
  Lightbulb,
  GripVertical,
  RotateCcw,
} from "lucide-react";
import { supabase, type Row } from "./api";
import "./workspace.css";

const blockTypes = [
  ["paragraph", "Texto", FileText],
  ["heading", "Título", Heading],
  ["todo", "Tarefa", CheckSquare],
  ["bullet", "Lista", List],
  ["quote", "Citação", Quote],
  ["callout", "Destaque", Lightbulb],
  ["code", "Código", Code],
  ["divider", "Separador", Minus],
  ["table", "Base de dados", Table],
  ["calendar", "Calendário", CalendarDays],
  ["link", "Link", Link2],
  ["image", "Imagem", Image],
] as const;
const statuses = {
  backlog: "Backlog",
  active: "Em andamento",
  review: "Revisão",
  completed: "Concluído",
};
type WorkspaceData = {
  pages: Row[];
  blocks: Row[];
  rows: Row[];
  mentions: Row[];
  directory: Row[];
};
const empty: WorkspaceData = {
  pages: [],
  blocks: [],
  rows: [],
  mentions: [],
  directory: [],
};
type Props = { owner: boolean; batches: Row[]; videos: Row[]; missions: Row[] };
type Action = (name: string, payload: Row) => Promise<Row>;
async function getData(): Promise<WorkspaceData> {
  const items = await Promise.all(
    ["pages", "blocks", "rows", "mentions"].map(async (k) => {
      const { data, error } = await supabase
        .from("ttk_workspace_" + k)
        .select("*");
      if (error) throw error;
      return [k, data ?? []] as const;
    }),
  );
  const { data, error } = await supabase.rpc("ttk_workspace_directory");
  if (error) throw error;
  return {
    ...Object.fromEntries(items),
    directory: data ?? [],
  } as WorkspaceData;
}

function SaveInput({
  value,
  onSave,
  kind = "text",
  placeholder,
  className,
}: {
  value: string;
  onSave: (value: string) => Promise<unknown>;
  kind?: string;
  placeholder?: string;
  className?: string;
}) {
  const [draft, setDraft] = useState(value);
  const [editing, setEditing] = useState(false);
  useEffect(() => {
    if (!editing) setDraft(value);
  }, [value, editing]);
  const save = async () => {
    if (draft !== value) {
      try {
        await onSave(draft);
      } catch {
        return;
      }
    }
    setEditing(false);
  };
  if (kind === "textarea")
    return (
      <textarea
        className={className}
        value={draft}
        placeholder={placeholder}
        rows={Math.max(1, draft.split("\n").length)}
        onFocus={() => setEditing(true)}
        onChange={(e) => setDraft(e.target.value)}
        onBlur={() => void save()}
      />
    );
  return (
    <input
      className={className}
      type={kind}
      value={draft}
      placeholder={placeholder}
      onFocus={() => setEditing(true)}
      onChange={(e) => setDraft(e.target.value)}
      onBlur={() => void save()}
      onKeyDown={(e) => {
        if (e.key === "Enter") {
          e.preventDefault();
          e.currentTarget.blur();
        }
      }}
    />
  );
}
function UserSelect({
  directory,
  value,
  onChange,
}: {
  directory: Row[];
  value: string;
  onChange: (id: string) => void;
}) {
  return (
    <select value={value} onChange={(e) => onChange(e.target.value)}>
      <option value="">Sem responsável</option>
      {directory.map((u) => (
        <option value={u.user_id} key={u.user_id}>
          {u.label}
        </option>
      ))}
    </select>
  );
}
function DatabaseBlock({
  block,
  rows,
  directory,
  pages,
  action,
  onOpen,
}: {
  block: Row;
  rows: Row[];
  directory: Row[];
  pages: Row[];
  action: Action;
  onOpen: (id: string) => void;
}) {
  const [view, setView] = useState(
    block.type === "calendar" ? "calendar" : "table",
  );
  const [month, setMonth] = useState(
    new Date(new Date().getFullYear(), new Date().getMonth(), 1),
  );
  const [newColumn, setNewColumn] = useState("");
  const [filter, setFilter] = useState("");
  const cols: string[] = block.content.columns ?? [];
  const patch = (row: Row, fields: Row) =>
    action("update_row", { id: row.id, revision: row.revision, ...fields });
  const add = () =>
    action("add_row", { block_id: block.id, title: "Novo item" });
  const data = rows.filter((r) =>
    String(r.title).toLowerCase().includes(filter.toLowerCase()),
  );
  const monthStart = month.getDay(),
    days = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate();
  const slots = Array.from(
    { length: Math.ceil((days + monthStart) / 7) * 7 },
    (_, i) => i - monthStart + 1,
  );
  const dateKey = (day: number) =>
    month.getFullYear() +
    "-" +
    String(month.getMonth() + 1).padStart(2, "0") +
    "-" +
    String(day).padStart(2, "0");
  return (
    <section className="ws-db">
      <SaveInput
        className="ws-db-title"
        value={block.content.title ?? "Base de dados"}
        onSave={(title) =>
          action("update_block", {
            id: block.id,
            revision: block.revision,
            content: { ...block.content, title },
          })
        }
      />
      <div className="ws-db-toolbar">
        <div className="ws-tabs">
          {["table", "calendar", "board"].map((v) => (
            <button
              key={v}
              className={view === v ? "active" : ""}
              onClick={() => setView(v)}
            >
              {v === "table" ? (
                <Table size={15} />
              ) : v === "calendar" ? (
                <CalendarDays size={15} />
              ) : (
                <List size={15} />
              )}{" "}
              {v === "table"
                ? "Tabela"
                : v === "calendar"
                  ? "Calendário"
                  : "Quadro"}
            </button>
          ))}
        </div>
        <button className="secondary" onClick={() => void add()}>
          <Plus size={15} /> Novo item
        </button>
      </div>
      <input
        className="ws-filter"
        value={filter}
        onChange={(e) => setFilter(e.target.value)}
        placeholder="Filtrar itens"
      />
      {view === "table" && (
        <>
          <div className="table-wrap">
            <table className="ws-table">
              <thead>
                <tr>
                  <th>Nome</th>
                  <th>Status</th>
                  <th>Data</th>
                  <th>Responsável</th>
                  <th>Página</th>
                  {cols.map((c) => (
                    <th key={c}>{c}</th>
                  ))}
                  <th />
                </tr>
              </thead>
              <tbody>
                {data.map((r) => (
                  <tr key={r.id}>
                    <td>
                      <SaveInput
                        value={r.title}
                        onSave={(title) => patch(r, { title })}
                      />
                    </td>
                    <td>
                      <select
                        value={r.status}
                        onChange={(e) =>
                          void patch(r, { status: e.target.value })
                        }
                      >
                        {Object.entries(statuses).map(([k, l]) => (
                          <option key={k} value={k}>
                            {l}
                          </option>
                        ))}
                      </select>
                    </td>
                    <td>
                      <SaveInput
                        kind="date"
                        value={r.due_date ?? ""}
                        onSave={(due_date) => patch(r, { due_date })}
                      />
                    </td>
                    <td>
                      <UserSelect
                        directory={directory}
                        value={r.assignee ?? ""}
                        onChange={(assignee) => void patch(r, { assignee })}
                      />
                    </td>
                    <td>
                      <select
                        value={r.page_id ?? ""}
                        onChange={(e) =>
                          void patch(r, { page_id: e.target.value })
                        }
                      >
                        <option value="">Nenhuma</option>
                        {pages
                          .filter((p) => !p.archived)
                          .map((p) => (
                            <option value={p.id} key={p.id}>
                              {p.title}
                            </option>
                          ))}
                      </select>
                      {r.page_id && (
                        <button
                          className="ws-inline"
                          onClick={() => onOpen(r.page_id)}
                        >
                          Abrir
                        </button>
                      )}
                    </td>
                    {cols.map((c) => (
                      <td key={c}>
                        <SaveInput
                          value={r.properties?.[c] ?? ""}
                          onSave={(value) =>
                            patch(r, {
                              properties: { ...r.properties, [c]: value },
                            })
                          }
                        />
                      </td>
                    ))}
                    <td>
                      <button
                        className="icon"
                        title="Excluir item"
                        onClick={() => {
                          if (confirm("Excluir este item?"))
                            void action("delete_row", {
                              id: r.id,
                              revision: r.revision,
                            });
                        }}
                      >
                        <Trash2 size={15} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <form
            className="ws-add-column"
            onSubmit={(e) => {
              e.preventDefault();
              const column = newColumn.trim();
              if (column && !cols.includes(column)) {
                void action("update_block", {
                  id: block.id,
                  revision: block.revision,
                  content: { ...block.content, columns: [...cols, column] },
                });
                setNewColumn("");
              }
            }}
          >
            <input
              placeholder="Nome da propriedade"
              value={newColumn}
              onChange={(e) => setNewColumn(e.target.value)}
            />
            <button className="secondary">+ Propriedade</button>
          </form>
        </>
      )}
      {view === "calendar" && (
        <div className="ws-calendar">
          <div className="ws-cal-head">
            <button
              className="icon"
              onClick={() =>
                setMonth(new Date(month.getFullYear(), month.getMonth() - 1, 1))
              }
            >
              <ChevronLeft size={19} />
            </button>
            <strong>
              {month.toLocaleDateString("pt-BR", {
                month: "long",
                year: "numeric",
              })}
            </strong>
            <button
              className="icon"
              onClick={() =>
                setMonth(new Date(month.getFullYear(), month.getMonth() + 1, 1))
              }
            >
              <ChevronRight size={19} />
            </button>
          </div>
          <div className="ws-week">
            {["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"].map((d) => (
              <span key={d}>{d}</span>
            ))}
          </div>
          <div className="ws-days">
            {slots.map((day, i) => (
              <div key={i} className={day < 1 || day > days ? "muted" : ""}>
                {day >= 1 && day <= days && (
                  <>
                    <b>{day}</b>
                    {data
                      .filter((r) => r.due_date === dateKey(day))
                      .map((r) => (
                        <button
                          key={r.id}
                          className="ws-calendar-event"
                          onClick={() =>
                            r.page_id ? onOpen(r.page_id) : setView("table")
                          }
                        >
                          {r.title}
                        </button>
                      ))}
                  </>
                )}
              </div>
            ))}
          </div>
          <small>
            Defina datas na tabela para exibir os itens no calendário.
          </small>
        </div>
      )}
      {view === "board" && (
        <div className="ws-board">
          {Object.entries(statuses).map(([status, label]) => (
            <div key={status}>
              <h4>{label}</h4>
              {data
                .filter((r) => r.status === status)
                .map((r) => (
                  <article key={r.id}>
                    <SaveInput
                      value={r.title}
                      onSave={(title) => patch(r, { title })}
                    />
                    <select
                      value={r.status}
                      onChange={(e) =>
                        void patch(r, { status: e.target.value })
                      }
                    >
                      {Object.entries(statuses).map(([k, l]) => (
                        <option key={k} value={k}>
                          {l}
                        </option>
                      ))}
                    </select>
                  </article>
                ))}
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
function WorkspaceBlock({
  block,
  data,
  action,
  onOpen,
}: {
  block: Row;
  data: WorkspaceData;
  action: Action;
  onOpen: (id: string) => void;
}) {
  const c = block.content ?? {};
  const mentioned = data.mentions
    .filter((m) => m.block_id === block.id)
    .map((m) => m.user_id);
  const save = (fields: Row, mentions?: string[]) =>
    action("update_block", {
      id: block.id,
      revision: block.revision,
      content: { ...c, ...fields },
      ...(mentions ? { mentions } : {}),
    });
  const [showMention, setShowMention] = useState(false);
  return (
    <div className={"ws-block ws-" + block.type}>
      <div className="ws-block-controls">
        <GripVertical size={16} />
        <button
          className="icon"
          title="Inserir menção de usuário"
          onClick={() => setShowMention((v) => !v)}
        >
          <AtSign size={15} />
        </button>
        <button
          className="icon"
          title="Excluir bloco"
          onClick={() => {
            if (confirm("Excluir este bloco e seus itens?"))
              void action("delete_block", {
                id: block.id,
                revision: block.revision,
              });
          }}
        >
          <Trash2 size={15} />
        </button>
      </div>
      <div className="ws-block-content">
        {block.type === "divider" ? (
          <hr />
        ) : block.type === "table" || block.type === "calendar" ? (
          <DatabaseBlock
            block={block}
            rows={data.rows.filter((r) => r.block_id === block.id)}
            directory={data.directory}
            pages={data.pages}
            action={action}
            onOpen={onOpen}
          />
        ) : (
          <div className="ws-edit-line">
            {block.type === "todo" && (
              <input
                type="checkbox"
                checked={!!c.checked}
                onChange={(e) => void save({ checked: e.target.checked })}
              />
            )}{" "}
            {block.type === "bullet" && <b>•</b>}
            {block.type === "callout" && <Lightbulb size={19} />}
            <SaveInput
              kind={
                block.type === "link" || block.type === "image"
                  ? "url"
                  : "textarea"
              }
              value={c.text ?? ""}
              onSave={(text) => save({ text })}
              placeholder={
                block.type === "heading"
                  ? "Título"
                  : block.type === "link" || block.type === "image"
                    ? "https://..."
                    : "Escreva aqui..."
              }
            />
          </div>
        )}
        {block.type === "link" && /^https?:\/\//i.test(c.text ?? "") && (
          <a href={c.text} target="_blank" rel="noreferrer">
            Abrir link
          </a>
        )}
        {block.type === "image" && /^https?:\/\//i.test(c.text ?? "") && (
          <img
            src={c.text}
            alt="Imagem vinculada à página"
            className="ws-image"
          />
        )}
        <div className="ws-mentions">
          {mentioned.map((id) => (
            <button
              key={id}
              title="Remover menção"
              onClick={() =>
                void save(
                  {},
                  mentioned.filter((m) => m !== id),
                )
              }
            >
              @
              {data.directory.find((u) => u.user_id === id)?.label ?? "usuário"}{" "}
              <X size={12} />
            </button>
          ))}
          {showMention && (
            <select
              value=""
              onChange={(e) => {
                if (e.target.value && !mentioned.includes(e.target.value))
                  void save({}, [...mentioned, e.target.value]);
                setShowMention(false);
              }}
            >
              <option value="">Mencionar usuário...</option>
              {data.directory
                .filter((u) => !mentioned.includes(u.user_id))
                .map((u) => (
                  <option key={u.user_id} value={u.user_id}>
                    {u.label}
                  </option>
                ))}
            </select>
          )}
        </div>
      </div>
    </div>
  );
}
export default function Workspace({ owner, batches, videos, missions }: Props) {
  const [data, setData] = useState<WorkspaceData>(empty),
    [selected, setSelected] = useState(""),
    [query, setQuery] = useState(""),
    [error, setError] = useState(""),
    [loading, setLoading] = useState(true),
    [menu, setMenu] = useState(false),
    [showArchived, setShowArchived] = useState(false);
  const refresh = useCallback(async () => {
    try {
      setData(await getData());
      setError("");
    } catch (e) {
      setError((e as Error).message ?? String(e));
    } finally {
      setLoading(false);
    }
  }, []);
  useEffect(() => {
    void refresh();
    const channel = supabase.channel("workspace");
    for (const table of ["pages", "blocks", "mentions", "rows"])
      channel.on(
        "postgres_changes",
        { event: "*", schema: "public", table: "ttk_workspace_" + table },
        () => void refresh(),
      );
    channel.subscribe();
    return () => {
      void supabase.removeChannel(channel);
    };
  }, [refresh]);
  const action: Action = async (name, payload) => {
    const { data, error } = await supabase.rpc("ttk_workspace_action", {
      p_action: name,
      p_payload: payload,
    });
    if (error) {
      setError(error.message);
      throw error;
    }
    await refresh();
    return data;
  };
  const current = data.pages.find((p) => p.id === selected);
  const pages = data.pages.filter(
    (p) =>
      p.archived === showArchived &&
      p.title.toLowerCase().includes(query.toLowerCase()),
  );
  const create = async (parent_id?: string) => {
    const result = await action("create_page", {
      title: "Nova página",
      parent_id,
    });
    setSelected(result.id);
    setShowArchived(false);
  };
  const tree = (parent: string | null, depth = 0): React.ReactNode =>
    pages
      .filter((p) =>
        query || showArchived ? true : (p.parent_id ?? null) === parent,
      )
      .map((p) => (
        <div key={p.id}>
          <button
            className={"ws-page-item " + (p.id === selected ? "active" : "")}
            style={{ paddingLeft: 10 + Math.min(depth, 5) * 14 }}
            onClick={() => setSelected(p.id)}
          >
            <span>{p.icon}</span>
            {p.title}
          </button>
          {!query && !showArchived && depth < 8 && tree(p.id, depth + 1)}
        </div>
      ));
  const editPage = (fields: Row) =>
    action("update_page", {
      id: current?.id,
      revision: current?.revision,
      ...fields,
    });
  const addBlock = (type: string) => {
    if (!current) return;
    void action("add_block", {
      page_id: current.id,
      type,
      content:
        type === "table" || type === "calendar"
          ? {
              title: type === "calendar" ? "Calendário" : "Base de dados",
              columns: [],
            }
          : { text: "" },
    });
    setMenu(false);
  };
  return (
    <div className="workspace-module">
      <aside className="ws-sidebar">
        <div className="ws-side-head">
          <strong>
            <BookOpen size={18} /> Páginas
          </strong>
          <button
            className="icon"
            title="Nova página"
            onClick={() => void create()}
          >
            <Plus size={19} />
          </button>
        </div>
        <label className="ws-search">
          <Search size={16} />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Buscar páginas"
          />
        </label>
        <button
          className="ws-page-item"
          onClick={() => {
            setShowArchived((v) => !v);
            setSelected("");
          }}
        >
          <Trash2 size={16} />
          {showArchived ? "Páginas ativas" : "Arquivadas"}
        </button>
        <div className="ws-tree">{tree(null)}</div>
        <button className="secondary" onClick={() => void create()}>
          <Plus size={15} /> Nova página
        </button>
      </aside>
      <div className="ws-main">
        {error && (
          <div className="alert error">
            {error}
            <button className="icon" onClick={() => void refresh()}>
              <RotateCcw size={16} />
            </button>
          </div>
        )}
        {loading ? (
          <p>Carregando workspace...</p>
        ) : !current ? (
          <div className="ws-welcome">
            <BookOpen size={42} />
            <h2>Seu espaço de produção</h2>
            <p>Crie páginas, documentos e bases para acompanhar a operação.</p>
            <button className="primary" onClick={() => void create()}>
              <Plus size={17} /> Criar página
            </button>
          </div>
        ) : (
          <>
            <div className="ws-page-toolbar">
              <span>
                {current.parent_id
                  ? data.pages.find((p) => p.id === current.parent_id)?.title +
                    " / "
                  : "Workspace / "}
                {current.title}
              </span>
              <button
                className="secondary"
                onClick={() => void create(current.id)}
              >
                <Plus size={15} /> Subpágina
              </button>
              {owner && (
                <button
                  className="icon"
                  title={current.archived ? "Restaurar" : "Arquivar"}
                  onClick={() =>
                    void action("archive_page", {
                      id: current.id,
                      revision: current.revision,
                      archived: !current.archived,
                    })
                  }
                >
                  {current.archived ? (
                    <RotateCcw size={16} />
                  ) : (
                    <Trash2 size={16} />
                  )}
                </button>
              )}
            </div>
            <div className="ws-document">
              <SaveInput
                className="ws-page-icon"
                value={current.icon}
                onSave={(icon) => editPage({ icon })}
              />
              <SaveInput
                className="ws-page-title"
                value={current.title}
                onSave={(title) => editPage({ title })}
              />
              {owner && (
                <details className="ws-relations">
                  <summary>
                    <Link2 size={15} /> Vínculos com a operação
                  </summary>
                  {[
                    ["batch_id", "Lote", batches],
                    ["video_id", "Vídeo", videos],
                    ["mission_id", "Missão", missions],
                  ].map(([key, label, items]) => (
                    <label key={String(key)}>
                      {String(label)}
                      <select
                        value={current[String(key)] ?? ""}
                        onChange={(e) =>
                          void editPage({ [String(key)]: e.target.value })
                        }
                      >
                        <option value="">Nenhum</option>
                        {(items as Row[]).map((x) => (
                          <option key={x.id} value={x.id}>
                            {x.title ?? x.id.slice(0, 8)}
                          </option>
                        ))}
                      </select>
                    </label>
                  ))}
                </details>
              )}
              {data.blocks
                .filter((b) => b.page_id === current.id)
                .sort((a, b) => a.position - b.position)
                .map((b) => (
                  <WorkspaceBlock
                    key={b.id}
                    block={b}
                    data={data}
                    action={action}
                    onOpen={setSelected}
                  />
                ))}
              <div className="ws-insert">
                <button
                  className="secondary"
                  onClick={() => setMenu((v) => !v)}
                >
                  <Plus size={17} /> Adicionar bloco <ChevronDown size={14} />
                </button>
                {menu && (
                  <div className="ws-menu">
                    {blockTypes.map(([type, title, Icon]) => (
                      <button key={type} onClick={() => addBlock(type)}>
                        <Icon size={16} />
                        {title}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
