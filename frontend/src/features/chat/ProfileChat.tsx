import { Send } from "lucide-react";
import { useState } from "react";

interface ProfileChatProps {
  onGenerate: (message: string) => Promise<void>;
  loading: boolean;
}

export function ProfileChat({ onGenerate, loading }: ProfileChatProps) {
  const [message, setMessage] = useState(
    "我学过一点 Python，但概率论不好，想两周内复习机器学习，每周 6 小时。"
  );

  return (
    <form
      className="chat-box"
      onSubmit={(event) => {
        event.preventDefault();
        void onGenerate(message);
      }}
    >
      <label htmlFor="profile-message">画像对话</label>
      <textarea
        id="profile-message"
        onChange={(event) => setMessage(event.target.value)}
        rows={4}
        value={message}
      />
      <button disabled={loading} type="submit">
        <Send size={18} aria-hidden="true" />
        {loading ? "生成中" : "发送"}
      </button>
    </form>
  );
}
