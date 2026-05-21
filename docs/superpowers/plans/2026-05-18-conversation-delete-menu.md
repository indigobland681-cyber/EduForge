# 历史会话三点菜单 + 删除功能 实现计划

> **面向 AI 代理的工作者：** 必需子技能：使用 superpowers:subagent-driven-development（推荐）或 superpowers:executing-plans 逐任务实现此计划。步骤使用复选框（`- [ ]`）语法来跟踪进度。

**目标：** 为左侧历史会话列表每项添加三点菜单，支持删除（前后端联动），菜单结构可扩展。

**架构：** 新增两个前端组件（HistoryItemMenu、ConfirmModal），后端新增 DELETE 端点 + 数据库联表删除方法。所有样式通过 global.css 管理，复用现有 CSS 变量体系。

**技术栈：** React 18 + TypeScript + Vitest + FastAPI + SQLite

---

### 任务 1：后端 — SQLiteStore 新增删除方法

**文件：**
- 修改：`.worktrees/mvp/backend/src/app/repositories/sqlite_store.py`

- [ ] **步骤 1：添加 delete_conversation 方法**

在 `SQLiteStore` 类中 `quiz_stats` 方法之后添加（文件末尾附近，约 293 行）：

```python
def delete_conversation(self, conversation_id: str, user_id: str = "demo-user") -> bool:
    """Delete a conversation and its associated messages / short-term memory.

    Returns True if the conversation existed and was deleted, False otherwise.
    """
    with self._connect() as db:
        db.execute("DELETE FROM messages WHERE conversation_id = ?", (conversation_id,))
        db.execute("DELETE FROM short_term_memory WHERE session_id = ?", (conversation_id,))
        cursor = db.execute("DELETE FROM conversations WHERE id = ? AND user_id = ?", (conversation_id, user_id))
        db.commit()
        return cursor.rowcount > 0
```

- [ ] **步骤 2：编写后端测试**

创建测试文件 `.worktrees/mvp/backend/src/tests/test_delete_conversation.py`：

```python
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from app.repositories.sqlite_store import SQLiteStore


@pytest.fixture
def store():
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "test.db"
        s = SQLiteStore(path=path)
        yield s


def test_delete_conversation_removes_rows(store):
    store.upsert_conversation("conv-1", "demo-user", "Test", "数据结构", "course_doc")
    from app.models.schemas import ChatMessage
    store.add_message("conv-1", ChatMessage(role="user", content="hello"))
    store.add_message("conv-1", ChatMessage(role="assistant", content="hi"))

    assert store.delete_conversation("conv-1", "demo-user") is True

    msgs = store.get_messages("conv-1")
    assert len(msgs) == 0
    convs = store.list_conversations("demo-user")
    assert len(convs) == 0


def test_delete_nonexistent_conversation_returns_false(store):
    assert store.delete_conversation("no-such-id", "demo-user") is False
```

- [ ] **步骤 3：运行测试验证**

```bash
cd .worktrees/mvp/backend && python -m pytest src/tests/test_delete_conversation.py -v
```

预期：2 passed

- [ ] **步骤 4：Commit**

```bash
git add .worktrees/mvp/backend/src/app/repositories/sqlite_store.py .worktrees/mvp/backend/src/tests/test_delete_conversation.py
git commit -m "feat(backend): add delete_conversation method to SQLiteStore"
```

---

### 任务 2：后端 — 添加 DELETE API 端点

**文件：**
- 修改：`.worktrees/mvp/backend/src/app/api/routes_chat.py`

- [ ] **步骤 1：添加 DELETE 路由**

在 `routes_chat.py` 文件末尾（`conversation_detail` 函数之后）添加：

```python
@router.delete("/conversations/{conversation_id}")
def delete_conversation(conversation_id: str, user_id: str = "demo-user"):
    deleted = SQLiteStore().delete_conversation(conversation_id, user_id)
    if not deleted:
        return {"ok": False, "detail": "not found"}
    return {"ok": True}
```

注意：`delete_conversation` 路由函数名与 `routes.py` 中无冲突，FastAPI 通过 HTTP 方法区分。

- [ ] **步骤 2：编写 API 测试**

在 `.worktrees/mvp/backend/src/tests/test_delete_conversation.py` 末尾追加：

```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_delete_endpoint_returns_ok():
    store = SQLiteStore()
    store.upsert_conversation("conv-api-test", "demo-user", "API Test", "数据结构", "course_doc")

    resp = client.delete("/api/conversations/conv-api-test?user_id=demo-user")
    assert resp.status_code == 200
    data = resp.json()
    assert data["ok"] is True


def test_delete_endpoint_nonexistent_returns_not_found():
    resp = client.delete("/api/conversations/no-such-id?user_id=demo-user")
    assert resp.status_code == 200
    data = resp.json()
    assert data["ok"] is False
    assert data["detail"] == "not found"
```

- [ ] **步骤 3：运行所有删除相关测试**

```bash
cd .worktrees/mvp/backend && python -m pytest src/tests/test_delete_conversation.py -v
```

预期：4 passed

- [ ] **步骤 4：Commit**

```bash
git add .worktrees/mvp/backend/src/app/api/routes_chat.py .worktrees/mvp/backend/src/tests/test_delete_conversation.py
git commit -m "feat(backend): add DELETE /api/conversations/{id} endpoint"
```

---

### 任务 3：前端 — client.ts 新增 deleteConversation

**文件：**
- 修改：`.worktrees/mvp/frontend/src/api/client.ts`

- [ ] **步骤 1：添加 deleteConversation 函数**

在 `client.ts` 文件末尾（`submitAssessment` 之后）添加：

```typescript
export async function deleteConversation(conversationId: string): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE}/api/conversations/${conversationId}?user_id=${DEMO_USER_ID}`, {
      method: "DELETE",
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = (await response.json()) as { ok: boolean };
    return data.ok;
  } catch {
    return false;
  }
}
```

- [ ] **步骤 2：Commit**

```bash
git add .worktrees/mvp/frontend/src/api/client.ts
git commit -m "feat(frontend): add deleteConversation API client"
```

---

### 任务 4：前端 — 创建 ConfirmModal 组件

**文件：**
- 创建：`.worktrees/mvp/frontend/src/features/chat/ConfirmModal.tsx`

- [ ] **步骤 1：创建 ConfirmModal 组件**

```typescript
import { type KeyboardEvent, type MouseEvent, useEffect, useRef } from "react";
import { createPortal } from "react-dom";

interface ConfirmModalProps {
  open: boolean;
  title: string;
  message: string;
  confirmLabel: string;
  onConfirm: () => void;
  onCancel: () => void;
}

export default function ConfirmModal({
  open,
  title,
  message,
  confirmLabel,
  onConfirm,
  onCancel,
}: ConfirmModalProps) {
  const cardRef = useRef<HTMLDivElement>(null);
  const confirmBtnRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!open) return;
    confirmBtnRef.current?.focus();
    const handleKey = (e: globalThis.KeyboardEvent) => {
      if (e.key === "Escape") onCancel();
    };
    document.addEventListener("keydown", handleKey);
    return () => document.removeEventListener("keydown", handleKey);
  }, [open, onCancel]);

  if (!open) return null;

  function handleOverlayClick(e: MouseEvent) {
    if (e.target === e.currentTarget) onCancel();
  }

  return createPortal(
    <div className="confirm-overlay" onClick={handleOverlayClick}>
      <div className="confirm-card" ref={cardRef} role="dialog" aria-modal="true" aria-label={title}>
        <h2>{title}</h2>
        <p>{message}</p>
        <div className="confirm-actions">
          <button className="confirm-cancel" onClick={onCancel} type="button">
            取消
          </button>
          <button className="confirm-danger" onClick={onConfirm} ref={confirmBtnRef} type="button">
            {confirmLabel}
          </button>
        </div>
      </div>
    </div>,
    document.body,
  );
}
```

- [ ] **步骤 2：Commit**

```bash
git add .worktrees/mvp/frontend/src/features/chat/ConfirmModal.tsx
git commit -m "feat(frontend): add ConfirmModal component"
```

---

### 任务 5：前端 — 创建 HistoryItemMenu 组件

**文件：**
- 创建：`.worktrees/mvp/frontend/src/features/chat/HistoryItemMenu.tsx`

- [ ] **步骤 1：创建 HistoryItemMenu 组件**

```typescript
import { MoreHorizontal, Trash2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";

interface MenuItem {
  id: string;
  label: string;
  icon: typeof Trash2;
  danger?: boolean;
}

const MENU_ITEMS: MenuItem[] = [
  { id: "delete", label: "删除会话", icon: Trash2, danger: true },
  // 未来扩展:
  // { id: "rename", label: "重命名", icon: Pencil },
  // { id: "pin", label: "置顶", icon: Pin },
  // { id: "export", label: "导出", icon: Download },
];

interface HistoryItemMenuProps {
  conversationId: string;
  onDelete: (conversationId: string) => void;
}

export default function HistoryItemMenu({ conversationId, onDelete }: HistoryItemMenuProps) {
  const [isOpen, setIsOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);
  const btnRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!isOpen) return;
    function handleClickOutside(e: MouseEvent) {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setIsOpen(false);
      }
    }
    function handleKey(e: KeyboardEvent) {
      if (e.key === "Escape") setIsOpen(false);
    }
    document.addEventListener("mousedown", handleClickOutside);
    document.addEventListener("keydown", handleKey);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
      document.removeEventListener("keydown", handleKey);
    };
  }, [isOpen]);

  function handleToggle() {
    setIsOpen((v) => !v);
  }

  function handleAction(item: MenuItem) {
    if (item.id === "delete") {
      setIsOpen(false);
      onDelete(conversationId);
    }
  }

  return (
    <div className="history-menu-wrapper" ref={menuRef}>
      <button
        className={`history-menu-trigger${isOpen ? " active" : ""}`}
        onClick={(e) => { e.stopPropagation(); handleToggle(); }}
        ref={btnRef}
        type="button"
        aria-label="会话操作"
        aria-haspopup="menu"
        aria-expanded={isOpen}
      >
        <MoreHorizontal size={16} />
      </button>
      {isOpen && (
        <ul className="history-dropdown" role="menu">
          {MENU_ITEMS.map((item) => (
            <li key={item.id}>
              <button
                className={`history-dropdown-item${item.danger ? " danger" : ""}`}
                onClick={(e) => { e.stopPropagation(); handleAction(item); }}
                role="menuitem"
                type="button"
              >
                <item.icon size={16} />
                {item.label}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
```

- [ ] **步骤 2：Commit**

```bash
git add .worktrees/mvp/frontend/src/features/chat/HistoryItemMenu.tsx
git commit -m "feat(frontend): add HistoryItemMenu component with extensible dropdown"
```

---

### 任务 6：前端 — App.tsx 集成菜单和删除流程

**文件：**
- 修改：`.worktrees/mvp/frontend/src/App.tsx`

- [ ] **步骤 1：添加 import**

在文件顶部 import 区域，在 `import { demoChatResponse }` 之后添加：

```typescript
import { deleteConversation } from "./api/client";
import ConfirmModal from "./features/chat/ConfirmModal";
import HistoryItemMenu from "./features/chat/HistoryItemMenu";
```

- [ ] **步骤 2：添加状态和删除处理函数**

在 `const [showBottomButton, setShowBottomButton] = useState(false);` 之后添加：

```typescript
const [deleteTargetId, setDeleteTargetId] = useState<string | null>(null);
const [deletingIds, setDeletingIds] = useState<Set<string>>(new Set());
```

在 `handleLoadConversation` 函数之后添加：

```typescript
async function handleDeleteConversation(conversationId: string) {
  setDeleteTargetId(conversationId);
}

async function confirmDelete() {
  if (!deleteTargetId) return;
  const id = deleteTargetId;
  setDeleteTargetId(null);
  setDeletingIds((prev) => new Set(prev).add(id));

  await deleteConversation(id);

  setConversations((items) => items.filter((c) => c.id !== id));
  if (activeConversationId === id) {
    setActiveConversationId(undefined);
    setMessages([]);
  }
  setDeletingIds((prev) => {
    const next = new Set(prev);
    next.delete(id);
    return next;
  });
}
```

- [ ] **步骤 3：修改历史会话列表渲染**

将现有的 history-item 按钮（约 296-306 行）：

```tsx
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
```

替换为：

```tsx
{visibleConversations.map((conversation) => {
  const isDeleting = deletingIds.has(conversation.id);
  return (
    <div
      className={`history-item-row${isDeleting ? " deleting" : ""}`}
      key={conversation.id}
    >
      <button
        aria-current={activeConversationId === conversation.id ? "true" : undefined}
        className="history-item"
        onClick={() => void handleLoadConversation(conversation)}
        type="button"
      >
        <span>{conversation.title}</span>
        <small>{conversation.subject} · {modeLabelById.get(conversation.mode) ?? conversation.mode}</small>
      </button>
      <HistoryItemMenu
        conversationId={conversation.id}
        onDelete={handleDeleteConversation}
      />
    </div>
  );
})}
```

- [ ] **步骤 4：添加确认弹窗**

在 `</main>` 闭合标签之前添加：

```tsx
<ConfirmModal
  open={deleteTargetId !== null}
  title="删除会话"
  message="将同步删除后端数据，不可恢复。"
  confirmLabel="确认删除"
  onConfirm={() => void confirmDelete()}
  onCancel={() => setDeleteTargetId(null)}
/>
```

- [ ] **步骤 5：Commit**

```bash
git add .worktrees/mvp/frontend/src/App.tsx
git commit -m "feat(frontend): integrate HistoryItemMenu and delete flow into App"
```

---

### 任务 7：前端 — 添加 CSS 样式

**文件：**
- 修改：`.worktrees/mvp/frontend/src/styles/global.css`

- [ ] **步骤 1：添加历史会话行布局样式**

在 `.history-list` 相关样式之后（约 246 行附近）添加：

```css
/* ---- 历史会话行（含菜单） ---- */

.history-item-row {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: start;
  gap: 0;
  border-radius: var(--chat-radius);
  transition: max-height 250ms ease, opacity 250ms ease, margin 250ms ease, padding 250ms ease;
  overflow: hidden;
}

.history-item-row.deleting {
  max-height: 0 !important;
  opacity: 0;
  margin-top: 0;
  margin-bottom: 0;
  padding: 0;
}

.history-item-row .history-item {
  min-height: 54px;
  padding-right: 4px;
}

/* ---- 三点按钮 ---- */

.history-menu-wrapper {
  position: relative;
  display: flex;
  align-items: flex-start;
  padding-top: 12px;
}

.history-menu-trigger {
  width: 28px;
  height: 28px;
  min-height: 28px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: #999;
  cursor: pointer;
  opacity: 0;
  transform: scale(0.85);
  transition: opacity 150ms ease, transform 150ms ease, background 150ms ease, color 150ms ease;
  flex-shrink: 0;
}

.history-item-row:hover .history-menu-trigger {
  opacity: 1;
  transform: scale(1);
}

.history-menu-trigger:hover {
  background: #f0f0f0;
  color: #333;
  transform: scale(1.1) !important;
}

.history-menu-trigger:active {
  transform: scale(0.9) !important;
}

.history-menu-trigger.active {
  opacity: 1;
  background: #ebebeb;
  color: #111;
  transform: scale(1);
}

/* ---- 下拉菜单 ---- */

.history-dropdown {
  position: absolute;
  right: 0;
  top: calc(100% - 4px);
  z-index: 100;
  min-width: 140px;
  margin: 0;
  padding: 4px;
  list-style: none;
  background: #ffffff;
  border: 1px solid #e5e5e5;
  border-radius: 12px;
  box-shadow: 0 12px 36px rgba(0, 0, 0, 0.08);
  animation: dropdown-in 160ms cubic-bezier(0.34, 1.56, 0.64, 1);
  transform-origin: top right;
}

@keyframes dropdown-in {
  from {
    opacity: 0;
    transform: translateY(-4px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.history-dropdown-item {
  width: 100%;
  height: 36px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 10px;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: var(--chat-text);
  font-size: 13px;
  cursor: pointer;
  transition: background 120ms ease, color 120ms ease, transform 80ms ease;
  position: relative;
  overflow: hidden;
}

.history-dropdown-item::before {
  content: "";
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%) scaleY(0);
  width: 3px;
  height: 18px;
  border-radius: 999px;
  background: #333;
  transition: transform 120ms ease;
}

.history-dropdown-item:hover::before {
  transform: translateY(-50%) scaleY(1);
}

.history-dropdown-item:hover {
  background: #f4f4f4;
}

.history-dropdown-item:active {
  transform: scale(0.97);
}

.history-dropdown-item.danger {
  color: #d32f2f;
}

.history-dropdown-item.danger::before {
  background: #d32f2f;
}

.history-dropdown-item.danger:hover {
  background: #fef2f2;
}

/* ---- 确认弹窗 ---- */

.confirm-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.3);
  animation: overlay-in 150ms ease;
}

@keyframes overlay-in {
  from { opacity: 0; }
  to { opacity: 1; }
}

.confirm-card {
  width: 320px;
  max-width: calc(100vw - 32px);
  background: #ffffff;
  border: 1px solid #e5e5e5;
  border-radius: 16px;
  box-shadow: 0 20px 54px rgba(0, 0, 0, 0.14);
  padding: 20px;
  animation: card-in 180ms cubic-bezier(0.34, 1.56, 0.64, 1);
}

@keyframes card-in {
  from {
    opacity: 0;
    transform: translateY(8px) scale(0.92);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.confirm-card h2 {
  margin: 0 0 8px;
  font-size: 16px;
  font-weight: 650;
}

.confirm-card > p {
  margin: 0 0 20px;
  color: #676767;
  font-size: 14px;
  line-height: 1.55;
}

.confirm-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.confirm-actions button {
  min-height: 36px;
  padding: 8px 16px;
  border-radius: 10px;
  border: 0;
  font-size: 14px;
  cursor: pointer;
  transition: transform 120ms ease, background 120ms ease, box-shadow 120ms ease;
}

.confirm-cancel {
  background: transparent;
  border: 1px solid #d9d9d9 !important;
  color: #333;
}

.confirm-cancel:hover {
  background: #f4f4f4;
}

.confirm-danger {
  background: #d32f2f;
  color: #ffffff;
}

.confirm-danger:hover {
  background: #b71c1c;
  transform: scale(1.02);
  box-shadow: 0 4px 12px rgba(211, 47, 47, 0.3);
}

.confirm-danger:active,
.confirm-cancel:active {
  transform: scale(0.97);
}
```

- [ ] **步骤 2：Commit**

```bash
git add .worktrees/mvp/frontend/src/styles/global.css
git commit -m "style(frontend): add menu, dropdown, and confirm modal styles"
```

---

### 任务 8：运行全部测试并验证

**文件：** 无新建

- [ ] **步骤 1：运行后端测试**

```bash
cd .worktrees/mvp/backend && python -m pytest src/tests/test_delete_conversation.py -v
```

预期：4 passed

- [ ] **步骤 2：运行后端全部测试**

```bash
cd .worktrees/mvp/backend && python -m pytest src/tests/ -v
```

预期：全部通过（无回归）

- [ ] **步骤 3：运行前端测试**

```bash
cd .worktrees/mvp/frontend && npx vitest run
```

预期：全部通过

- [ ] **步骤 4：手动验证清单**
  - 左侧历史列表每项 hover 时三点按钮出现
  - 点击三点按钮 → 下拉菜单弹出（带弹性动画）
  - 点击"删除会话" → 菜单关闭 → 确认弹窗出现
  - 取消 → 弹窗关闭
  - 确认删除 → 弹窗关闭 → 会话项收缩消失
  - 刷新页面 → 被删会话不再出现
  - 删除当前活跃会话 → 聊天区重置为空白
  - 点击菜单外部 → 菜单关闭
  - 按 ESC → 菜单关闭 / 弹窗关闭

- [ ] **步骤 5：Commit（如有残留修改）**

```bash
git status
# 如有残余改动:
git add <files>
git commit -m "chore: final cleanup after verification"
```
