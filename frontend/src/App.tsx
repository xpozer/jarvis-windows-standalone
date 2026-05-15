import { useChatStream } from "./hooks/useChatStream";
import { IronManShell } from "./components/IronManShell";
import "./orb-legacy.css";
import "./chat-window.css";
import "./styles/tokens.css";
import "./styles/hud-enhancements.css";

export function App() {
  const { orbState, orbSignal, typingActivity, thinking, conversation, onSubmit } = useChatStream();

  return (
    <IronManShell
      orbState={orbState}
      orbSignal={orbSignal}
      typingActivity={typingActivity}
      thinking={thinking}
      conversation={conversation}
      onSubmit={onSubmit}
    />
  );
}
