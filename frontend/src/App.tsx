import "./styles/global.css";
import { BookOpen, Code2, FolderKanban, GitBranch, Map as MapIcon, MoreHorizontal, PanelLeft, Search, Send, Sparkles } from "lucide-react";
import ReactMarkdown from "react-markdown";
import rehypeHighlight from "rehype-highlight";
import { KeyboardEvent, useEffect, useMemo, useRef, useState } from "react";
import { getConversation, listConversations, streamChat } from "./api/client";
import { demoChatResponse } from "./data/learningDemo";
import type { ChatMessage, ChatResponse, ConversationSummary, StudyMode } from "./types";

const MODES: Array<{ id: StudyMode; label: string; icon: typeof BookOpen }> = [
  { id: "course_doc", label: "课程讲解", icon: BookOpen },
  { id: "mindmap", label: "思维导图", icon: MapIcon },
  { id: "quiz", label: "题库", icon: GitBranch },
  { id: "code", label: "编写代码", icon: Code2 },
  { id: "project", label: "项目实操", icon: FolderKanban }
];

export default function App() {
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const chatEndRef = useRef<HTMLDivElement>(null);
  const [mode, setMode] = useState<StudyMode>("course_doc");
  const [input, setInput] = useState("我想复习链表，指针和边界条件总是出错，最好用例子讲。");
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<ChatResponse>(demoChatResponse);
  const [messages, setMessages] = useState<ChatMessage[]>([demoChatResponse.message]);
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [streamingText, setStreamingText] = useState("");
  const [activeConversationId, setActiveConversationId] = useState<string | undefined>(undefined);
  const [isSearching, setIsSearching] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");

  useEffect(() => {
    void listConversations().then(setConversations);
  }, []);

  const currentMode = useMemo(() => MODES.find((item) => item.id === mode) ?? MODES[0], [mode]);
  const visibleConversations = useMemo(() => {
    const keyword = searchTerm.trim().toLowerCase();
    const cleanConversations = conversations.filter((conversation) => !/�|\?{3,}/.test(conversation.title));
    if (!keyword) return cleanConversations;
    return cleanConversations.filter((conversation) =>
      `${conversation.title} ${conversation.subject} ${conversation.mode}`.toLowerCase().includes(keyword)
    );
  }, [conversations, searchTerm]);
  const modeLabelById = useMemo(
    () => new Map(MODES.map((item) => [item.id, item.label])),
    []
  );

  useEffect(() => {
    const textarea = textareaRef.current;
    if (!textarea) return;
    textarea.style.height = "auto";
    textarea.style.height = `${Math.min(textarea.scrollHeight, 132)}px`;
  }, [input]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView?.({ block: "end", behavior: "smooth" });
  }, [messages, streamingText, loading]);

  async function handleSend(nextMessage = input) {
    const trimmed = nextMessage.trim();
    if (!trimmed || loading) return;
    setLoading(true);
    setStreamingText("");
    setMessages((items) => [...items, { role: "user", content: trimmed }]);
    setInput("");
    const next = await streamChat(
      trimmed,
      mode,
      (chunk) => setStreamingText((value) => value + chunk),
      activeConversationId
    );
    setResponse(next);
    setActiveConversationId(next.conversation_id);
    setMessages((items) => [...items, next.message]);
    setLoading(false);
    setStreamingText("");
    void listConversations().then(setConversations);
  }

  function handleComposerKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key !== "Enter" || event.shiftKey) return;
    event.preventDefault();
    void handleSend();
  }

  function handleNewChat() {
    setActiveConversationId(undefined);
    setMessages([]);
    setStreamingText("");
    setInput("");
    setSearchTerm("");
    setIsSearching(false);
  }

  async function handleLoadConversation(conversation: ConversationSummary) {
    try {
      const detail = await getConversation(conversation.id);
      setActiveConversationId(conversation.id);
      setMode(conversation.mode);
      setMessages(detail.messages);
      setStreamingText("");
      setSearchTerm("");
      setIsSearching(false);
    } catch {
      setActiveConversationId(conversation.id);
    }
  }

  return (
    <main className="learning-shell">
      <aside className="left-rail" aria-label="历史会话和模式切换">
        <div className="brand-lockup">
          <div className="brand-title">
            <strong>EduForge</strong>
            <span>数据结构学习系统</span>
          </div>
          <div>
            <button className="icon-button" type="button" aria-label="折叠侧边栏">
              <PanelLeft size={17} />
            </button>
          </div>
        </div>
        <section className="rail-section quick-actions">
          <button className="mode-button" onClick={handleNewChat} type="button"><Sparkles size={17} />新聊天</button>
          <button className="mode-button" onClick={() => setIsSearching((value) => !value)} type="button"><Search size={17} />搜索聊天</button>
        </section>
        {isSearching ? (
          <label className="history-search">
            <Search size={15} />
            <input
              aria-label="搜索历史会话"
              onChange={(event) => setSearchTerm(event.target.value)}
              placeholder="搜索历史会话"
              type="search"
              value={searchTerm}
            />
          </label>
        ) : null}
        <section className="rail-section">
          <h2>学科</h2>
          <button className="subject-button" type="button">数据结构</button>
        </section>
        <section className="rail-section">
          <h2>学习模式</h2>
          <div className="mode-list">
            {MODES.map((item) => {
              const Icon = item.icon;
              return (
                <button
                  aria-pressed={mode === item.id}
                  className="mode-button"
                  key={item.id}
                  onClick={() => setMode(item.id)}
                  type="button"
                >
                  <Icon size={17} />
                  {item.label}
                </button>
              );
            })}
          </div>
        </section>
        <section aria-label="历史会话列表" className="rail-section history-list">
          <h2>历史会话</h2>
          {visibleConversations.map((conversation) => (
            <button
              aria-current={activeConversationId === conversation.id ? "true" : undefined}
              className="history-item"
              key={conversation.id}
              onClick={() => void handleLoadConversation(conversation)}
              type="button"
            >
              <span>{conversation.title}</span>
              <small>{conversation.subject} · {modeLabelById.get(conversation.mode) ?? conversation.mode}</small>
            </button>
          ))}
        </section>
      </aside>

      <section className="chat-workspace">
        <header className="top-bar">
          <div>
            <p className="eyebrow">当前学科 / {response.profile.current_subject}</p>
            <h1>{currentMode.label}</h1>
          </div>
          <div className="top-actions">
            <button className="share-button" type="button">分享</button>
            <button className="icon-button" type="button" aria-label="更多操作"><MoreHorizontal size={18} /></button>
          </div>
        </header>

        <section className="chat-thread" aria-live="polite">
          {messages.map((message, index) => (
            <article className={`message ${message.role}`} key={`${message.role}-${index}`}>
              <div className="message-role">{message.role === "user" ? "你" : "AI 导学助手"}</div>
              <div className="message-body"><ReactMarkdown rehypePlugins={[rehypeHighlight]}>{message.content}</ReactMarkdown></div>
            </article>
          ))}
          {loading ? (
            <article className="message assistant streaming">
              <div className="message-role">AI 导学助手</div>
              <div className="message-body">
                {streamingText ? <ReactMarkdown rehypePlugins={[rehypeHighlight]}>{streamingText}</ReactMarkdown> : <p>思考中，正在结合学习画像生成内容...</p>}
              </div>
            </article>
          ) : null}
          <div ref={chatEndRef} className="chat-end-anchor" aria-hidden="true" />
        </section>

        <form
          className="composer"
          onSubmit={(event) => {
            event.preventDefault();
            void handleSend();
          }}
        >
          <textarea
            aria-label="输入学习问题"
            onKeyDown={handleComposerKeyDown}
            onChange={(event) => setInput(event.target.value)}
            placeholder="输入你正在学习的数据结构问题"
            ref={textareaRef}
            rows={1}
            value={input}
          />
          <button disabled={loading} type="submit" aria-label="发送">
            <Send size={18} />
          </button>
        </form>
      </section>
    </main>
  );
}
