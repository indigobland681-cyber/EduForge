# 历史会话三点菜单 + 删除功能 设计规格

日期：2026-05-18

## 概述

在左侧历史会话列表中，每个会话项右侧增加三点菜单按钮，支持删除（含确认弹窗），菜单结构可扩展以支持后续的「重命名」「置顶/收藏」「导出」等功能。

删除操作同步清除前端状态和后端数据库数据。

## 组件树

```
App.tsx (左侧 sidebar)
  section.history-list
    history-item (每个会话)
      [会话信息] + HistoryItemMenu
                     ├── MoreHorizontal 按钮 (lucide)
                     └── Dropdown (绝对定位)
                           ├── MenuItem: 删除 (danger)
                           └── (未来: 重命名 / 置顶 / 导出)

ConfirmModal (Portal, 全局层级)
  └── 遮罩层 + 卡片，删除确认
```

## 新增文件

### `frontend/src/features/chat/HistoryItemMenu.tsx`

- Props: `conversationId: string`, `onDelete: (id: string) => void`
- 内部状态: `isOpen` (boolean)
- 三点按钮: `MoreHorizontal` 图标，默认隐藏，历史项 hover 时出现
- 下拉菜单数组驱动:

```ts
const MENU_ITEMS = [
  { id: "delete", label: "删除会话", icon: Trash2, danger: true },
  // 未来: { id: "rename", label: "重命名", icon: Pencil },
  // 未来: { id: "pin", label: "置顶", icon: Pin },
  // 未来: { id: "export", label: "导出", icon: Download },
];
```

- 点击外部关闭: `useEffect` + `document.addEventListener("mousedown")`
- ESC 关闭

### `frontend/src/features/chat/ConfirmModal.tsx`

- 通用确认弹窗组件
- Props: `open`, `title`, `message`, `confirmLabel`, `onConfirm`, `onCancel`
- Portal 渲染到 `document.body`
- 动画: 入场弹性缓动，退场快速缩小

### `frontend/src/api/client.ts` 新增

- `deleteConversation(id: string): Promise<void>` — `DELETE /api/conversations/{id}`

### `backend/src/app/repositories/sqlite_store.py` 新增

- `delete_conversation(conversation_id: str) -> bool` — 联表删除
- `delete_conversation_messages(conversation_id: str)` — 删除关联消息
- `delete_short_term_memory_by_conv(user_id: str, session_id: str)` — 删除关联短期记忆

### `backend/src/app/api/routes_chat.py` 新增

- `DELETE /api/conversations/{conversation_id}` — 删除端点

## 数据库操作

```sql
DELETE FROM messages WHERE conversation_id = ?;
DELETE FROM short_term_memory WHERE session_id = ?;
DELETE FROM conversations WHERE id = ?;
```

同一事务内执行，部分失败时回滚。

## 交互规格

### 三点按钮

| 状态 | 表现 |
|------|------|
| 默认 | opacity: 0, 隐藏在历史项右侧 |
| 历史项 hover | opacity: 1, transition 150ms ease, scale(1) |
| 按钮 hover | scale(1.1), background: #f0f0f0, color: #333 |
| 按钮 active | scale(0.9), 拍下感 |
| 菜单打开 | 保持可见 + 高亮态 |

### 下拉菜单

| 属性 | 值 |
|------|-----|
| 定位 | absolute, 右下弹出，z-index: 100 |
| 尺寸 | min-width: 140px, padding: 4px |
| 外观 | 白底, 1px solid #e5e5e5, border-radius: 12px, box-shadow 沿用 --chat-shadow |
| 入场 | opacity: 0; transform: translateY(-4px) scale(0.95) → 全显, 160ms cubic-bezier(0.34,1.56,0.64,1) |
| 退场 | reverse, 100ms ease |
| 菜单项 | height: 36px, 图标(16px) + 文字, gap: 8px, padding: 0 10px |
| 菜单项 hover | background: #f4f4f4, 左侧 3px 高亮条(普通项 #333, 删除项 #d32f2f) |
| 菜单项 active | scale(0.97) 短暂闪烁 |
| 删除项 | color: #d32f2f, hover 背景 #fef2f2 |

### 确认弹窗

| 属性 | 值 |
|------|-----|
| 遮罩 | rgba(0,0,0,0.3), fade-in 150ms ease |
| 卡片 | width: 320px, 白底, border-radius: 16px, padding: 20px, box-shadow |
| 入场 | scale(0.9) + translateY(8px) → scale(1) + translateY(0), 180ms cubic-bezier(0.34,1.56,0.64,1) |
| 退场 | scale(1) → scale(0.9) + opacity 0, 100ms ease |
| 确认按钮 | 红色背景 #d32f2f, hover: #b71c1c + scale(1.02) |
| 取消按钮 | 灰色边框, hover: 背景 #f4f4f4 |
| 关闭方式 | ESC / 点击遮罩 / 点击取消 |

### 删除后列表过渡

- 被删会话项: `max-height: 80px → 0, opacity: 1 → 0, margin-bottom → 0, padding → 0`, 250ms ease
- 后续项自动上移补位

### 删除当前活跃会话

- 如果被删会话是当前活跃会话 (`activeConversationId`)，清空 `messages`、`activeConversationId`、重置为"新聊天"状态

## 数据流

```
用户点击三点 → 点击"删除" → 弹出 ConfirmModal
  ├── 取消: 关闭弹窗
  └── 确认:
        → API: DELETE /api/conversations/{id}  (后端联表删除)
        → 前端: conversations 数组中移除该条
        → 动画过渡消失
        → 如果是当前活跃会话则重置
```

## 错误处理

- 后端删除失败: 弹窗不关闭，显示错误提示 "删除失败，请重试"
- 网络异常: 同上，降级为本地移除（后端下次同步清理）
- 数据库部分失败: SQLiteStore 内事务回滚

## 测试要点

- 三点按钮 hover 出现/消失
- 菜单打开/关闭/点击外部关闭/ESC 关闭
- 删除确认弹窗动画
- 删除当前活跃会话后状态正确
- 删除非活跃会话后列表正确
- 后端不可用时的降级处理
- 菜单动画流畅性 (60fps)
