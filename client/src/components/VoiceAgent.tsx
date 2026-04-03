import { PipecatClientAudio } from "@pipecat-ai/client-react";
import { useVoiceAgent } from "../hooks/useVoiceAgent";

const statusLabels: Record<string, string> = {
  idle: "Idle",
  initializing: "Initializing…",
  initialized: "Initialized",
  authenticating: "Authenticating…",
  connecting: "Connecting…",
  connected: "Connected",
  ready: "Ready",
  disconnecting: "Disconnecting…",
  disconnected: "Disconnected",
  error: "Error",
};

export function VoiceAgent() {
  const { connect, disconnect, isConnected, connectionStatus, error } =
    useVoiceAgent();

  const statusText = statusLabels[connectionStatus] ?? connectionStatus;
  const isTransitioning =
    connectionStatus === "connecting" ||
    connectionStatus === "disconnecting" ||
    connectionStatus === "initializing" ||
    connectionStatus === "authenticating";

  return (
    <div className="flex flex-col items-center gap-4 p-6">
      <div className="flex items-center gap-2 text-sm text-gray-600">
        <span
          className={`inline-block h-2 w-2 rounded-full ${
            isConnected
              ? "bg-green-500"
              : connectionStatus === "error"
                ? "bg-red-500"
                : "bg-gray-400"
          }`}
          aria-hidden="true"
        />
        <span aria-live="polite">Status: {statusText}</span>
      </div>

      <button
        onClick={isConnected ? disconnect : connect}
        disabled={isTransitioning}
        aria-label={isConnected ? "Disconnect from voice agent" : "Connect to voice agent"}
        className={`rounded-lg px-6 py-2 text-sm font-medium text-white transition-colors disabled:cursor-not-allowed disabled:opacity-50 ${
          isConnected
            ? "bg-red-600 hover:bg-red-700"
            : "bg-blue-600 hover:bg-blue-700"
        }`}
      >
        {isTransitioning
          ? statusText
          : isConnected
            ? "Disconnect"
            : "Connect"}
      </button>

      {error && (
        <p role="alert" className="text-sm text-red-600">
          {error}
        </p>
      )}

      <PipecatClientAudio />
    </div>
  );
}
